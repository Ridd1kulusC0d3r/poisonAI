# Piloto de retratações

A [ficha canônica](CASO-SQLITE.md#piloto-de-retratações-versão-0-2026-11-26) apresenta a versão 0, baseada em cópias indexadas. A coleta direta acompanha os seis registros SQLite examinados pela JFrog e usa a data de rejeição do [histórico da lista oficial](../data/caso-sqlite-registros.json).

## Capturar e revisar

```bash
make zumbis
```

O script cria uma pasta UTC para cada rodada em `data/retratações-capturas/`. O CSV registra o horário da resposta, a URL pedida e a final, o status HTTP, o sinal automático e o SHA-256 do corpo preservado em `evidencias/`. A pasta de capturas fica fora do Git. Leia os corpos como dados e cite apenas o trecho necessário ao documentar uma revisão.

O sinal automático serve para triagem. Para confirmar uma correção, confira se a resposta identifica o próprio CVE e comunica explicitamente sua rejeição. Registre `rejeição visível` em `estado_confirmado` e descreva em `nota_revisao` o campo ou trecho que sustenta a conclusão. Uma resposta 404 indica que o registro não foi encontrado naquele endpoint. Páginas indisponíveis, respostas genéricas e resultados ambíguos deixam a correção sem confirmação.

## Gerar a linha do tempo

```bash
python3 scripts/zumbis.py --linha-do-tempo data/retratações-capturas/*/capturas.csv > linha-do-tempo.csv
```

O script verifica o hash da evidência e usa a captura confirmada mais antiga de cada par CVE × fonte. As linhas sem correção confirmada permanecem no relatório com os campos de correção vazios. As horas vão da rejeição oficial até a **primeira observação confirmada**. Se a primeira visita já mostra a rejeição, o intervalo indica até quando a correção foi observada, com a hora efetiva da atualização ainda desconhecida.

## Primeira rodada direta · 1 de dezembro de 2026

Foram feitas 82 consultas para 78 pares de CVE × fonte, incluindo quatro novas tentativas nos endpoints oficiais. Houve 51 respostas HTTP 200, três 403, uma 404 e 27 tentativas sem resposta HTTP registrada.

A revisão confirmou rejeição visível em **19 pares**. Os demais pares ficaram sem confirmação nesta rodada.

| Fonte | Rejeições confirmadas nesta rodada |
|---|---:|
| CVE Program | 6 de 6 |
| NVD | 5 de 6 |
| Ubuntu | 4 de 6 |
| SUSE | 4 de 6 |

A prioridade de revisão foram os campos estruturados do CVE Program e da NVD e as páginas do Ubuntu e da SUSE com identificação do CVE e aviso explícito de rejeição. Os números representam o que foi confirmado nessas fontes na rodada, com cobertura parcial nas demais.

[Observações confirmadas, URLs e hashes](../data/retratacoes-observacoes.csv) · [Linha do tempo dos 78 pares](../data/retratacoes-linha-do-tempo.csv)
