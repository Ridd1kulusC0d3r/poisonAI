# Contribuir com o poisonAI

Para sugerir uma correção, inclua o arquivo ou identificador do item, a afirmação a corrigir, o link para a fonte primária e a data de consulta. Em casos de atribuição, cite quem fez a atribuição e a confiança que a fonte declara. Consulte a [metodologia](METODOLOGIA.md) e a [política de ética](ETICA.md).

## Onde editar

| Mudança | Fonte | Como gerar |
|---|---|---|
| Catálogo, agenda, atores, hipóteses e dados do caso | JSON correspondente em [data/](data/) | `make checar site docs` |
| Interface do site | [site/template.html](site/template.html) | `make site` |
| Medição do portão | [scripts/medir_portao.py](scripts/medir_portao.py) | `make medir site` |
| Notas de pesquisa | `docs/NOTA-*.md` | `make notas` (gera `site/notas/`) |
| Navegação e instruções editoriais | [README.md](README.md), [COMECE-AQUI.md](COMECE-AQUI.md), [docs/README.md](docs/README.md) e [docs/DEMOS.md](docs/DEMOS.md) | Edição direta |

O site e o BibTeX são gerados por `make site`. Os documentos com cabeçalho de geração indicam o script responsável. Os GIFs em [docs/media/](docs/media/) são capturas editoriais.

## Conferir antes de propor

```bash
make all
git diff --check
git status --short
```

O comando `make all` valida os dados, roda a medição sintética e gera site, BibTeX e documentação. Confira se o diff inclui as fontes e suas saídas correspondentes. Para revisar a interface localmente, execute `python3 -m http.server 8000 --directory site` e abra `http://localhost:8000/`.

O workflow [Site](.github/workflows/pages.yml) gera e publica o GitHub Pages em pushes na `main` ou quando acionado manualmente. O workflow [Checar dados](.github/workflows/checar.yml) executa `make all` e confere os diffs dos documentos, do site, do BibTeX e da medição em pull requests.

Código sob [Apache-2.0](LICENSE). Dados e textos sob [CC BY 4.0](LICENSE-DADOS.md).
