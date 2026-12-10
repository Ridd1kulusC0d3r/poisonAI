# poisonAI

Pesquisa aberta sobre a confiabilidade da IA em OSINT e inteligência de ameaças. Quanto uma defesa consegue filtrar antes de descartar a única evidência legítima de que o analista precisa?

**[Explorar o site](https://ridd1kulusc0d3r.github.io/poisonAI/)** · [Comece aqui](COMECE-AQUI.md) · [Guia da documentação](docs/README.md) · [Reproduzir a medição](#reproduzir-a-medição)

## Percursos de leitura

| Quero… | Por onde começar |
|---|---|
| Conferir um caso real e suas fontes | [Ficha do caso SQLite](docs/CASO-SQLITE.md) → [Revisão das hipóteses](docs/VIRADA.md) |
| Avaliar o custo de uma defesa | [Medição do portão de admissão](docs/MEDICAO-PORTAO.md) → [Laboratório interativo](https://ridd1kulusc0d3r.github.io/poisonAI/#laboratorio) |
| Selecionar referências para pesquisa | [Ordem de leitura](docs/LEITURA.md) → [Bibliografia do Dossiê 7](docs/DOSSIE7.md) |
| Investigar o recorte brasileiro | [Brasil e lusofonia](docs/BRASIL.md) → [Julgamentos e evidências](docs/HIPOTESES.md) |
| Ler a proposta de detecção pela ausência na admissão | [Nota de pesquisa nº 1](docs/NOTA-01-AUSENCIA.md) → [versão no site](https://ridd1kulusc0d3r.github.io/poisonAI/notas/nota-01-ausencia.html) |

## O custo de exigir corroboração

Em uma medição com dados sintéticos, exigir corroboração na base ou no lote rejeitou **10 de 140 documentos legítimos (7,1%)**. Cada um dos dez era a única fonte de um fato novo. O lote ficou sem cobertura para **10 de 30 fatos novos (33,3%)**.

| O que a regra perdeu | Contagem | Percentual |
|---|---:|---:|
| Documentos legítimos | 10 de 140 | 7,1% |
| Fatos novos | 10 de 30 | 33,3% |

Veja os [resultados por regra](docs/MEDICAO-PORTAO.md) e a [demonstração guiada](docs/DEMOS.md#demonstração-do-custo-da-corroboração).

## Caso documentado e piloto de retratações

A [ficha canônica](docs/CASO-SQLITE.md) acompanha **32 registros CVE fabricados** publicados de 27 a 30 de julho de 2026 e rejeitados em 31 de julho. O lote abrange SQLite, ESP32-audioI2S e LibRaw. A CISA atribuiu nota CVSS a 28 registros. A JFrog tentou reproduzir seis relatos de SQLite, sem êxito. A geração por IA permanece uma suspeita e a motivação é desconhecida.

Para esses seis registros, o piloto de retratações reuniu 44 observações de registro × fonte. Em 24 observações coletadas via índice de busca, o registro ainda aparecia como válido. A [ficha](docs/CASO-SQLITE.md#piloto-de-retratações-versão-0-2026-11-26) explica o critério de correção propagada e os limites da coleta. O [Dossiê 6](docs/VIRADA.md) registra o impacto sobre as hipóteses de pesquisa. O [guia do piloto](docs/RETRATACOES.md) explica a coleta direta e a linha do tempo.

## Visita ao site

[![Visita ao site com a página inicial, o catálogo de trabalhos e a linha do tempo](docs/media/visita.gif)](https://ridd1kulusc0d3r.github.io/poisonAI/)

O site reúne catálogo, linha do tempo, [mapa de temas](https://ridd1kulusc0d3r.github.io/poisonAI/#linhas) e [laboratório](https://ridd1kulusc0d3r.github.io/poisonAI/#laboratorio). O [guia visual](docs/DEMOS.md) traz os percursos, o GIF do mapa e o roteiro para uma demonstração da medição.

## Em números

| Trabalhos | Atores | Perguntas de pesquisa | Eventos na linha do tempo | Pautas | Evidências na análise de hipóteses |
|:---:|:---:|:---:|:---:|:---:|:---:|
| **266** | **39** | **40** | **63** | **41** | **17** |

Cada trabalho traz **score de leitura (0 a 100)**, **nota da fonte (A a E)**, **tipo de estudo**, **peso da evidência (1 a 5)**, **lado** (capacidade, ataque, defesa, medição, uso adversarial, fundamento), **revisão por pares** e **status de verificação**. Dos 266, 138 foram conferidos nesta linha (81 na fonte, 48 preprints conferidos e 9 via cobertura); o resto está marcado como vindo de dossiê, alegação ou memória.

## Defesa na admissão

Quase toda defesa de RAG publicada age na recuperação ou na geração, e precisa conhecer a pergunta. Esta linha estuda também o portão **antes da indexação**: decidir se um lote de CTI entra na base que alimenta o assistente de SOC (RQ27). Leitura central no site (filtro “Admissão e ingestão de CTI”) e em [docs/LEITURA.md](docs/LEITURA.md). A [nota de pesquisa nº 1](docs/NOTA-01-AUSENCIA.md) propõe um terceiro tipo de sinal para esse portão, o rastro que o mundo deveria mostrar se a afirmação fosse verdadeira. A nota é uma proposta e ainda não traz resultados.

## Hipótese de pesquisa e julgamento sobre implantação

**Hipótese de pesquisa (o que o projeto pretende medir):** o ecossistema de inteligência de segurança opera no sistema de honra, e a IA generativa tornou quase gratuito produzir uma afirmação plausível enquanto verificá-la custa o mesmo de sempre. Assistentes de CTI herdam essa assimetria porque consomem automaticamente registros que ninguém reproduziu. A pergunta operacional é quanto uma defesa consegue filtrar sem descartar a evidência legítima de que o analista precisa.

**Julgamento sobre implantação (recomendação provisória):** o copiloto humano–IA é a forma mais prudente de usar IA em OSINT e CTI, mas a eficácia dele contra conteúdo adversarial é desconhecida, e a melhor evidência disponível (estudos com n=10) sugere que é baixa.

## Reproduzir a medição

Use Python 3.10 ou mais recente. Os scripts usam a biblioteca padrão.

```bash
make checar
make medir
```

O segundo comando gera [os resultados em JSON](data/medicao-portao.json) e [o relatório em Markdown](docs/MEDICAO-PORTAO.md). Para montar a documentação e o site, use `make all`. O [guia de contribuição](CONTRIBUTING.md) indica quais fontes editar, como conferir os arquivos gerados e como funciona o GitHub Pages.

## Princípios

Veja também a [metodologia](METODOLOGIA.md) e os [limites éticos da pesquisa](ETICA.md).

1. **Tipo de estudo antes de número.** Um experimento de laboratório prova que o ataque é possível, não que alguém o usa.
2. **Fonte e julgamento separados.** A nota da fonte não é a confiança analítica.
3. **Reporte circular conta uma vez.** Blogs que repetem o mesmo relatório não são corroboração.
4. **Rótulos de fornecedores não se fundem.** Sobreposição não é sinônimo.
5. **Checkpoint humano nesta própria pesquisa.** Ela foi feita com assistência de IA; confira no original antes de citar.

## Relação com o LLmInjection

O [LLmInjection](https://github.com/Ridd1kulusC0d3r/LLmInjection) é o rastreador de ameaças a IA, LLMs e agentes. Este repositório é a linha de pesquisa sobre um recorte dele: o envenenamento e a validação de IA usada **em inteligência**. As técnicas, casos de teste e detecções relevantes do LLmInjection estão ligados na aba Inteligência do site.

## Citar

Veja [`CITATION.cff`](CITATION.cff).

## Licença

Código sob Apache-2.0 ([`LICENSE`](LICENSE)). Dados e textos sob CC BY 4.0 ([`LICENSE-DADOS.md`](LICENSE-DADOS.md)).
