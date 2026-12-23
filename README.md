# F1

Dashboard [Streamlit](https://streamlit.io/) com as **voltas mais rápidas por circuito** e o piloto
que fez cada uma, usando dados da [OpenF1 API](https://openf1.org/docs/).

## Início rápido

```bash
poetry config virtualenvs.in-project true --local
poetry install --with dev,docs
poetry run pre-commit install   # hooks: Ruff no commit, pytest no push
cp .env.example .env            # PowerShell: Copy-Item .env.example .env
poetry run streamlit run src/f1/dashboard.py
```

Abra <http://localhost:8501>, escolha o ano e o circuito.

## Desenvolvimento

Atalhos com [taskipy](https://github.com/taskipy/taskipy) (`poetry run task --list` mostra todos):

| Comando | O que faz |
|---|---|
| `poetry run task test` | Testes com cobertura (`pytest`; falha abaixo de 50%) |
| `poetry run task lint` | `ruff check .` + `ruff format --check .` (não altera arquivos) |
| `poetry run task format` | `ruff check . --fix` + `ruff format .` |
| `poetry run task docs` | `mkdocs serve`: documentação com recarga automática em <http://127.0.0.1:8000> |
| `poetry run task docs-build` | `mkdocs build --strict` (gera `site/`, falha com avisos) |

A CI do GitHub Actions ([`.github/workflows/ci.yml`](.github/workflows/ci.yml)) roda lint,
formatação e testes a cada push e pull request em `main` e `dev`. Em push na `main`, se tudo
passar, publica a documentação no GitHub Pages (`mkdocs gh-deploy --strict`).

As regras do projeto estão em [`.project/SKILL.md`](.project/SKILL.md) e a documentação
completa, em `docs/`.
