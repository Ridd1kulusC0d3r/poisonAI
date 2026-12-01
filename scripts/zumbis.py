#!/usr/bin/env python3
"""Captura fontes públicas e resume correções validadas no piloto SQLite."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
import sys
import time
import urllib.error
import urllib.request

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "data" / "retratações-capturas"
CAMPOS = ("capturado_em_utc", "cve", "fonte", "url", "url_final", "http",
          "sinal_automatico", "sha256", "evidencia", "erro",
          "estado_confirmado", "nota_revisao")
PADRAO = ["CVE-2026-51296", "CVE-2026-51297", "CVE-2026-51300", "CVE-2026-51302", "CVE-2026-51303", "CVE-2026-51304"]
FONTES = {
    "CVE Program (API)": "https://cveawg.mitre.org/api/cve/{id}",
    "NVD (API 2.0)": "https://services.nvd.nist.gov/rest/json/cves/2.0?cveId={id}",
    "OSV (API)": "https://api.osv.dev/v1/vulns/{id}",
    "GitHub Advisories": "https://github.com/advisories?query={id}",
    "Red Hat (API)": "https://access.redhat.com/hydra/rest/securitydata/cve/{id}.json",
    "Debian": "https://security-tracker.debian.org/tracker/{id}",
    "Ubuntu": "https://ubuntu.com/security/{id}",
    "SUSE": "https://www.suse.com/security/cve/{id}.html",
    "INCIBE-CERT": "https://www.incibe.es/en/incibe-cert/early-warning/vulnerabilities/{idl}",
    "OpenCVE": "https://app.opencve.io/cve/{id}",
    "Feedly": "https://feedly.com/cve/{id}",
    "SentinelOne": "https://www.sentinelone.com/vulnerability-database/{idl}/",
    "cvefeed.io": "https://cvefeed.io/vuln/detail/{id}",
}
REJ = re.compile(r'REJECTED|DO NOT USE THIS CVE RECORD|"withdrawn"\s*:|\bwithdrawn\b|fictitious|Rejected reason|"vulnStatus"\s*:\s*"Rejected"', re.I)
VAL = re.compile(r"CVSS|use-after-free|baseScore|severity|Critical|High\b", re.I)
NAO = re.compile(r"not affected|não afetado", re.I)


def baixar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "poisonAI-piloto-retratacoes/0.2"})
    try:
        with urllib.request.urlopen(req, timeout=6) as resposta:
            return resposta.status, resposta.geturl(), resposta.read(4_000_001), ""
    except urllib.error.HTTPError as erro:
        return erro.code, erro.geturl(), b"", str(erro)
    except (OSError, ValueError) as erro:
        return None, "", b"", str(erro)


def classificar(status, corpo, cve):
    if status in (404, 410):
        return "registro não encontrado"
    if status is None or status >= 400:
        return "indisponível para consulta"
    if cve not in corpo:
        return "inconclusivo"
    rej, val = bool(REJ.search(corpo)), bool(VAL.search(corpo))
    if rej and re.search(r"Critical|9\.\d|10\.0", corpo):
        return "misto"
    if rej:
        return "rejeição visível"
    if NAO.search(corpo):
        return "não afetado (sem citar a rejeição)"
    return "ainda apresentado como válido" if val else "inconclusivo"


def capturar_fonte(fonte, modelo, ids, pasta):
    linhas = []
    for posicao, cve in enumerate(ids):
        if posicao:
            time.sleep(1.5)
        url = modelo.format(id=cve, idl=cve.lower())
        status, final, corpo, erro = baixar(url)
        agora = datetime.now(timezone.utc).isoformat(timespec="seconds")
        digest = evidencia = ""
        if len(corpo) > 4_000_000:
            corpo = b""
            erro = "resposta acima do limite de 4 MB"
        if corpo:
            digest = hashlib.sha256(corpo).hexdigest()
            evidencia = f"evidencias/{digest}.bin"
            (pasta / evidencia).write_bytes(corpo)
        linhas.append(dict(zip(CAMPOS, (
            agora, cve, fonte, url, final, status, classificar(
                status, corpo.decode("utf-8", "replace"), cve),
            digest, evidencia, erro, "", "",
        ))))
    return linhas


def capturar(ids, destino, fontes):
    rodada = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    pasta = destino / rodada
    (pasta / "evidencias").mkdir(parents=True)
    with ThreadPoolExecutor(max_workers=8) as pool:
        tarefas = [pool.submit(capturar_fonte, nome, FONTES[nome], ids, pasta)
                   for nome in fontes]
        with (pasta / "capturas.csv").open("w", newline="", encoding="utf-8") as arquivo:
            writer = csv.DictWriter(arquivo, fieldnames=CAMPOS)
            writer.writeheader()
            for tarefa in tarefas:
                writer.writerows(tarefa.result())
                arquivo.flush()
    print(pasta / "capturas.csv")


def linha_do_tempo(arquivos):
    ficha = json.loads((RAIZ / "data/caso-sqlite-registros.json").read_text(encoding="utf-8"))
    rejeicoes = {r["cve"]: datetime.fromisoformat(r["rejeitado"])
                 for r in ficha["registros"] if r["examinado_jfrog"] and r["rejeitado"]}
    primeiras = {}
    observadas = set()
    for caminho in arquivos:
        with caminho.open(newline="", encoding="utf-8") as arquivo:
            for linha in csv.DictReader(arquivo):
                chave = (linha["cve"], linha["fonte"])
                if chave[0] not in rejeicoes:
                    continue
                observadas.add(chave)
                if linha["estado_confirmado"] != "rejeição visível" or not linha["nota_revisao"].strip():
                    continue
                digest = linha["sha256"]
                evidencia = caminho.parent / "evidencias" / f"{digest}.bin"
                if not re.fullmatch(r"[a-f0-9]{64}", digest) or not evidencia.is_file():
                    raise ValueError(f"Evidência ausente para {chave}")
                if hashlib.sha256(evidencia.read_bytes()).hexdigest() != digest:
                    raise ValueError(f"Hash divergente para {chave}")
                quando = datetime.fromisoformat(linha["capturado_em_utc"])
                rejeitado = rejeicoes[chave[0]]
                if quando < rejeitado:
                    raise ValueError(f"Captura anterior à rejeição para {chave}")
                anterior = primeiras.get(chave)
                if anterior is None or quando < anterior[0]:
                    primeiras[chave] = (quando, digest)
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("cve", "fonte", "rejeitado_em_utc", "primeira_correcao_observada_utc",
                     "horas_ate_observacao", "sha256"))
    for cve, fonte in sorted(observadas):
        rejeitado = rejeicoes[cve]
        quando, digest = primeiras.get((cve, fonte), (None, ""))
        horas = round((quando - rejeitado).total_seconds() / 3600, 2) if quando else ""
        writer.writerow((cve, fonte, rejeitado.isoformat(), quando.isoformat() if quando else "", horas, digest))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cves", nargs="*", help="IDs a coletar. Por padrão, coleta os seis do piloto.")
    parser.add_argument("--saida", type=Path, default=SAIDA)
    parser.add_argument("--fonte", action="append", choices=FONTES, help="Limita a coleta. Pode ser repetido.")
    parser.add_argument("--linha-do-tempo", type=Path, nargs="+", metavar="CAPTURAS")
    args = parser.parse_args()
    if args.linha_do_tempo:
        linha_do_tempo(args.linha_do_tempo)
        return
    ids = list(dict.fromkeys(cve.upper() for cve in args.cves)) or PADRAO
    if any(not re.fullmatch(r"CVE-\d{4}-\d{4,}", cve) for cve in ids):
        parser.error("Use identificadores CVE válidos.")
    fontes = list(dict.fromkeys(args.fonte or FONTES))
    capturar(ids, args.saida, fontes)


if __name__ == "__main__":
    main()
