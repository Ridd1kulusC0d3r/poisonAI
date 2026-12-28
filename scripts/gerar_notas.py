#!/usr/bin/env python3
"""Gera as páginas das notas de pesquisa (site/notas/) a partir de docs/NOTA-*.md.

Só biblioteca padrão. Converte o subconjunto de Markdown que as notas usam:
títulos, parágrafos, listas (inclusive de tarefas), tabelas, citações, linha
horizontal, imagens, bloco de fórmula ($$ … $$), negrito, itálico, código e links.

    python3 scripts/gerar_notas.py
"""
import html
import re
import shutil
import unicodedata
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
DOCS, SAIDA = RAIZ / "docs", RAIZ / "site" / "notas"
REPO = "https://github.com/Ridd1kulusC0d3r/poisonAI/blob/main/"


def slug(texto):
    t = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def destino(url, imagens):
    """Reescreve links relativos de docs/ para o GitHub; imagens vão junto com a página."""
    if re.match(r"^(https?:|mailto:|#)", url):
        return url
    caminho, _, ancora = url.partition("#")
    alvo = (DOCS / caminho).resolve()
    if imagens is not None and alvo.suffix.lower() in {".svg", ".png", ".gif", ".jpg", ".jpeg"}:
        imagens.append(alvo)
        return alvo.name
    rel = alvo.relative_to(RAIZ).as_posix()
    return REPO + rel + ("#" + ancora if ancora else "")


def inline(texto, imagens=None):
    partes = re.split(r"(`[^`]+`)", texto)
    out = []
    for p in partes:
        if p.startswith("`") and p.endswith("`") and len(p) > 1:
            out.append("<code>" + html.escape(p[1:-1]) + "</code>")
            continue
        s = html.escape(p, quote=False)
        s = re.sub(r"!\[([^\]]*)\]\(([^)]+)\)",
                   lambda m: f'<img src="{html.escape(destino(m.group(2), imagens))}" alt="{m.group(1)}">', s)
        s = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)",
                   lambda m: f'<a href="{html.escape(destino(m.group(2), None))}">{m.group(1)}</a>', s)
        s = re.sub(r"(?<![\w/])(https?://[^\s<)]+[^\s<).,;])", r'<a href="\1">\1</a>', s) if "<a " not in s else s
        s = re.sub(r"\*\*(?!\s)(.+?)(?<!\s)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", s)
        s = re.sub(r"<em>([A-Za-z])_([A-Za-z])</em>", r"<em>\1<sub>\2</sub></em>", s)
        out.append(s)
    return "".join(out)


def grupo(s, i):
    """Devolve (conteúdo entre chaves a partir de s[i] == '{', índice depois do fecho)."""
    nivel, j = 0, i
    while j < len(s):
        nivel += {"{": 1, "}": -1}.get(s[j], 0)
        if nivel == 0:
            return s[i + 1:j], j + 1
        j += 1
    raise ValueError("chave sem fecho na fórmula: " + s)


def formula(tex):
    """Converte o pequeno subconjunto de LaTeX das notas em HTML, sem biblioteca externa."""
    tex = tex.strip()
    out, i = [], 0
    while i < len(tex):
        if tex.startswith("\\frac", i):
            a, i = grupo(tex, i + 5)
            b, i = grupo(tex, i)
            out.append(f'<span class="frac"><span>{formula(a)}</span><span>{formula(b)}</span></span>')
        elif tex.startswith("\\sum_", i):
            sub, i = grupo(tex, i + 5)
            out.append(f'<span class="op">∑<sub>{formula(sub)}</sub></span>')
        elif tex.startswith("\\in", i):
            out.append(" ∈ "); i += 3
        elif tex.startswith("\\,", i):
            out.append("\u2009"); i += 2
        elif tex[i] == "_" and i + 1 < len(tex):
            if tex[i + 1] == "{":
                sub, i = grupo(tex, i + 1)
            else:
                sub, i = tex[i + 1], i + 2
            out.append(f"<sub>{formula(sub)}</sub>")
        elif tex[i].isalpha():
            out.append(f"<i>{tex[i]}</i>"); i += 1
        elif tex[i] == "-":
            out.append(" − "); i += 1
        else:
            out.append(html.escape(tex[i])); i += 1
    return "".join(out)


def tabela(linhas):
    def cel(l):
        return [c.strip() for c in l.strip().strip("|").split("|")]
    cab, corpo = cel(linhas[0]), [cel(l) for l in linhas[2:]]
    t = ["<div class=\"tbl\"><table><thead><tr>"]
    t += [f"<th>{inline(c)}</th>" for c in cab]
    t.append("</tr></thead><tbody>")
    for linha in corpo:
        t.append("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in linha) + "</tr>")
    t.append("</tbody></table></div>")
    return "".join(t)


def converter(md, imagens):
    linhas = md.splitlines()
    blocos, toc = [], []
    titulo = subtitulo = None
    i = 0
    while i < len(linhas):
        l = linhas[i]
        if not l.strip():
            i += 1
            continue
        m = re.match(r"^(#{1,4})\s+(.*)$", l)
        if m:
            n, txt = len(m.group(1)), m.group(2).strip()
            if n == 1 and titulo is None:
                titulo = txt
            elif n == 2 and titulo is not None and subtitulo is None and not blocos:
                subtitulo = txt
            else:
                ident = slug(txt)
                if n == 2:
                    toc.append((ident, txt))
                blocos.append(f'<h{n} id="{ident}">{inline(txt)}</h{n}>')
            i += 1
            continue
        if l.strip() == "---":
            blocos.append("<hr>")
            i += 1
            continue
        if l.strip() == "$$":
            j = i + 1
            corpo = []
            while j < len(linhas) and linhas[j].strip() != "$$":
                corpo.append(linhas[j])
                j += 1
            blocos.append('<div class="math" role="math" aria-label="' + html.escape(" ".join(corpo).strip()) + '">' + formula(" ".join(corpo)) + "</div>")
            i = j + 1
            continue
        if l.startswith(">"):
            corpo = []
            while i < len(linhas) and linhas[i].startswith(">"):
                corpo.append(linhas[i].lstrip(">").strip())
                i += 1
            blocos.append('<aside class="callout"><p>' + inline(" ".join(corpo)) + "</p></aside>")
            continue
        if l.startswith("|"):
            corpo = []
            while i < len(linhas) and linhas[i].startswith("|"):
                corpo.append(linhas[i])
                i += 1
            blocos.append(tabela(corpo))
            continue
        if re.match(r"^!\[[^\]]*\]\([^)]+\)\s*$", l):
            m = re.match(r"^!\[([^\]]*)\]\(([^)]+)\)", l)
            src = destino(m.group(2), imagens)
            blocos.append(f'<figure><img src="{html.escape(src)}" alt="{html.escape(m.group(1))}"></figure>')
            i += 1
            continue
        if re.match(r"^(\s*)([-*]|\d+\.)\s+", l):
            ordenada = bool(re.match(r"^\s*\d+\.", l))
            itens = []
            while i < len(linhas) and linhas[i].strip():
                atual = linhas[i]
                m = re.match(r"^([-*]|\d+\.)\s+(.*)$", atual)
                if m:
                    txt = m.group(2)
                    t = re.match(r"^\[( |x)\]\s+(.*)$", txt)
                    if t:
                        marca = "checked " if t.group(1) == "x" else ""
                        itens.append(f'<li class="task"><input type="checkbox" disabled {marca}aria-hidden="true"> {inline(t.group(2))}')
                    else:
                        itens.append("<li>" + inline(txt))
                elif atual.startswith(" ") and itens:
                    itens[-1] += "<br>" + inline(atual.strip())
                else:
                    break
                i += 1
            tag = "ol" if ordenada else "ul"
            blocos.append(f"<{tag}>" + "".join(x + "</li>" for x in itens) + f"</{tag}>")
            continue
        corpo = []
        while i < len(linhas) and linhas[i].strip() and not re.match(r"^(#{1,4}\s|>|\||---$|\$\$$|([-*]|\d+\.)\s)", linhas[i]):
            corpo.append(linhas[i].strip())
            i += 1
        blocos.append("<p>" + inline(" ".join(corpo), imagens) + "</p>")
    return titulo, subtitulo, toc, "\n".join(blocos)


PAGINA = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{titulo_txt} · poisonAI</title>
<meta name="description" content="{descricao}">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 512 512'%3E%3Crect width='512' height='512' rx='96' fill='%2315140f'/%3E%3Cpath d='M96 120h320a40 40 0 0 1 40 40v170a40 40 0 0 1-40 40H246l-78 64v-64H96a40 40 0 0 1-40-40V160a40 40 0 0 1 40-40z' fill='%23B43C0E'/%3E%3C/svg%3E">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;600;700&display=swap" rel="stylesheet">
<style>
:root{{--bg:#f6f5f1;--bg-2:#ecebe4;--surface:#fff;--ink:#15140f;--ink-2:#45423a;--muted:#625e55;--line:#d6d2c6;--accent:#b43c0e;--accent-soft:#f7e6dc;--warn:#8a5a00;--warn-bg:#f8edd2;
--body:"Inter",system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif;--mono:"JetBrains Mono",ui-monospace,Menlo,Consolas,monospace;color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#100f0d;--bg-2:#1a1916;--surface:#1c1b17;--ink:#eeebe2;--ink-2:#bdb8aa;--muted:#a29c8e;--line:#36332b;--accent:#f0885a;--accent-soft:#3a2418;--warn:#f1c66a;--warn-bg:#3a2e12;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#100f0d;--bg-2:#1a1916;--surface:#1c1b17;--ink:#eeebe2;--ink-2:#bdb8aa;--muted:#a29c8e;--line:#36332b;--accent:#f0885a;--accent-soft:#3a2418;--warn:#f1c66a;--warn-bg:#3a2e12;color-scheme:dark}}
*{{box-sizing:border-box}}
html{{scroll-behavior:smooth}}
body{{margin:0;background:var(--bg);color:var(--ink);font:400 17px/1.7 var(--body);-webkit-font-smoothing:antialiased}}
a{{color:var(--accent);text-underline-offset:3px}}
.bar{{position:sticky;top:0;z-index:5;background:color-mix(in srgb,var(--bg) 86%,transparent);backdrop-filter:blur(10px);border-bottom:1px solid var(--line)}}
.bar .in{{max-width:1120px;margin:0 auto;padding:10px 24px;display:flex;justify-content:space-between;align-items:center;gap:12px;font:600 12px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--muted)}}
.bar a{{color:var(--ink);text-decoration:none}}
.bar button{{font:inherit;color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:999px;padding:5px 12px;cursor:pointer}}
.layout{{max-width:1120px;margin:0 auto;padding:40px 24px 80px;display:grid;grid-template-columns:230px minmax(0,1fr);gap:48px}}
nav.toc{{position:sticky;top:72px;align-self:start;font-size:13.5px;line-height:1.45}}
nav.toc b{{display:block;font:700 11px var(--mono);letter-spacing:.12em;text-transform:uppercase;color:var(--muted);margin-bottom:10px}}
nav.toc ol{{list-style:none;margin:0;padding:0;border-left:2px solid var(--line)}}
nav.toc li a{{display:block;padding:5px 0 5px 14px;margin-left:-2px;border-left:2px solid transparent;color:var(--ink-2);text-decoration:none}}
nav.toc li a:hover,nav.toc li a.on{{color:var(--accent);border-left-color:var(--accent)}}
article{{max-width:760px}}
.eyebrow{{font:700 12px var(--mono);letter-spacing:.14em;text-transform:uppercase;color:var(--accent)}}
h1{{font-size:clamp(34px,5vw,50px);line-height:1.08;letter-spacing:-.025em;margin:10px 0 8px;font-weight:800}}
.sub{{font-size:21px;line-height:1.35;color:var(--ink-2);margin:0 0 28px;font-weight:500}}
h2{{font-size:26px;line-height:1.2;letter-spacing:-.015em;margin:52px 0 14px;font-weight:750;scroll-margin-top:72px}}
h3{{font-size:19px;margin:32px 0 8px;font-weight:700;scroll-margin-top:72px}}
p{{margin:0 0 16px;overflow-wrap:anywhere}}
li{{overflow-wrap:anywhere}}
hr{{border:0;border-top:1px solid var(--line);margin:36px 0}}
code{{font:500 .86em var(--mono);background:var(--bg-2);padding:1px 6px;border-radius:5px}}
.callout{{background:var(--warn-bg);border-left:4px solid var(--warn);border-radius:10px;padding:14px 18px;margin:0 0 24px}}
.callout p{{margin:0}}
figure{{margin:28px 0;background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:12px}}
figure img{{display:block;width:100%;height:auto;border-radius:8px}}
.tbl{{overflow-x:auto;margin:16px 0 24px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}}
table{{border-collapse:collapse;width:100%;font-size:14.5px;line-height:1.5}}
th,td{{text-align:left;vertical-align:top;padding:10px 14px;border-bottom:1px solid var(--line)}}
th{{font:700 11.5px var(--mono);letter-spacing:.06em;text-transform:uppercase;color:var(--muted);background:var(--bg-2)}}
tr:last-child td{{border-bottom:0}}
ul,ol{{padding-left:24px;margin:0 0 18px}}
li{{margin:6px 0}}
li.task{{list-style:none;margin-left:-22px}}
li.task input{{margin-right:8px;accent-color:var(--accent)}}
.math{{overflow-x:auto;background:var(--surface);border:1px solid var(--line);border-radius:12px;padding:18px 16px;margin:16px 0 20px;text-align:center;font:400 19px/1.3 "Iowan Old Style",Georgia,"Times New Roman",serif;white-space:nowrap}}
.math sub{{font-size:.7em}}
.math .frac{{display:inline-flex;flex-direction:column;vertical-align:middle;text-align:center;margin:0 .3em}}
.math .frac>span{{padding:2px 6px}}
.math .frac>span:first-child{{border-bottom:1.5px solid var(--ink)}}
.math .op{{font-size:1.15em;margin-right:.1em}}
.fonte{{margin-top:48px;font:500 13px/1.6 var(--mono);color:var(--muted)}}
@media (max-width:900px){{.bar .in span{{display:none}} table{{min-width:580px}} .layout{{grid-template-columns:minmax(0,1fr);gap:16px;padding-top:24px}} nav.toc{{position:static;border:1px solid var(--line);border-radius:12px;padding:14px 16px;background:var(--surface)}}}}
@media print{{.bar,nav.toc{{display:none}}.layout{{display:block;padding:0}}body{{font-size:11.5pt;background:#fff}}a{{color:inherit}}}}
</style>
</head>
<body>
<div class="bar"><div class="in"><a href="../">← poisonAI</a><span>Nota de pesquisa · proposta</span><button type="button" id="tema" aria-label="Alternar tema claro e escuro">Tema</button></div></div>
<div class="layout">
<nav class="toc" aria-label="Seções da nota"><b>Nesta nota</b><ol>{toc}</ol></nav>
<article>
<div class="eyebrow">poisonAI · nota de pesquisa</div>
<h1>{titulo}</h1>
<p class="sub">{subtitulo}</p>
{corpo}
<p class="fonte">Página gerada de <a href="{fonte_url}">{fonte_nome}</a> por scripts/gerar_notas.py. Edite o Markdown, não esta página.</p>
</article>
</div>
<script>
(function(){{
  var raiz=document.documentElement,b=document.getElementById('tema');
  try{{var t=localStorage.getItem('poisonai-tema');if(t)raiz.setAttribute('data-theme',t);}}catch(e){{}}
  b.addEventListener('click',function(){{
    var escuro=raiz.getAttribute('data-theme')==='dark'||(!raiz.getAttribute('data-theme')&&matchMedia('(prefers-color-scheme: dark)').matches);
    var novo=escuro?'light':'dark';raiz.setAttribute('data-theme',novo);
    try{{localStorage.setItem('poisonai-tema',novo);}}catch(e){{}}
  }});
  var links=[].slice.call(document.querySelectorAll('nav.toc a'));
  if('IntersectionObserver' in window){{
    var obs=new IntersectionObserver(function(es){{es.forEach(function(e){{if(e.isIntersecting){{links.forEach(function(a){{a.classList.toggle('on',a.getAttribute('href')==='#'+e.target.id);}});}}}});}},{{rootMargin:'-20% 0px -70% 0px'}});
    document.querySelectorAll('article h2[id]').forEach(function(h){{obs.observe(h);}});
  }}
}})();
</script>
</body>
</html>
"""


def main():
    SAIDA.mkdir(parents=True, exist_ok=True)
    notas = sorted(DOCS.glob("NOTA-*.md"))
    for md in notas:
        imagens = []
        titulo, subtitulo, toc, corpo = converter(md.read_text(encoding="utf-8"), imagens)
        resumo = re.search(r"## Resumo\s+(.+?)\n\n", md.read_text(encoding="utf-8"), re.S)
        descricao = re.sub(r"[*`\[\]]", "", resumo.group(1))[:220] if resumo else titulo
        pagina = PAGINA.format(
            titulo=inline(titulo), titulo_txt=html.escape(titulo), subtitulo=inline(subtitulo or ""),
            descricao=html.escape(descricao.strip()),
            toc="".join(f'<li><a href="#{i}">{inline(t)}</a></li>' for i, t in toc),
            corpo=corpo, fonte_url=REPO + "docs/" + md.name, fonte_nome="docs/" + md.name)
        destino_html = SAIDA / (md.stem.lower() + ".html")
        destino_html.write_text(pagina, encoding="utf-8")
        for img in dict.fromkeys(imagens):
            shutil.copyfile(img, SAIDA / img.name)
        print(f"site/notas/{destino_html.name}")


if __name__ == "__main__":
    main()
