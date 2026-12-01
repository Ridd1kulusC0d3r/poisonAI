# Demonstrações do poisonAI

## Visita ao site e mapa de temas

- [Visita ao site](media/visita.gif) — apresentação, catálogo e linha do tempo.
- [Mapa de temas](media/temas.gif) — a espessura da ligação representa quantos trabalhos abordam o par de temas. No [mapa interativo](https://ridd1kulusc0d3r.github.io/poisonAI/#linhas), selecione um nó e abra os trabalhos associados. A ligação representa coocorrência temática.

## Demonstração do custo da corroboração

Abra a [medição do portão](MEDICAO-PORTAO.md) e compare as colunas de documentos legítimos rejeitados e fatos novos perdidos na linha **Só corroboração na base ou no lote**. A segunda métrica depende de quantas fontes de um mesmo fato sobrevivem à regra.

```mermaid
flowchart LR
    A["30 fatos novos no lote sintético"] --> B["10 com uma única fonte"]
    A --> C["20 com três ou oito fontes"]
    B --> D["10 ficaram sem cobertura"]
    C --> E["20 mantiveram cobertura"]
```

O grafo descreve uma regra específica e um conjunto sintético. Veja a [tabela completa](MEDICAO-PORTAO.md) para comparar regras e cenários.

[![Demonstração em três quadros. A regra de corroboração rejeitou 10 de 140 documentos legítimos e deixou 10 de 30 fatos novos sem cobertura.](media/corroboracao.gif)](MEDICAO-PORTAO.md)

### Roteiro da demonstração de 15 segundos

| Tempo | Quadro e legenda |
|---|---|
| 0–4 s | Apresente a regra “Só corroboração na base ou no lote”. |
| 4–9 s | Mostre a proporção de documentos legítimos rejeitados. Legenda “10 de 140 documentos legítimos”. |
| 9–15 s | Mostre a proporção de fatos novos perdidos e a razão da perda. Legenda “10 de 30 fatos perderam toda a cobertura”. |

A animação usa os resultados da medição publicada na revisão `edd9af1`.
