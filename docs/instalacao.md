# Instalação

## Pré-requisitos

- **Python 3.13** (versão fixada em `.python-version`). Recomenda-se o
  [pyenv](https://github.com/pyenv/pyenv) (no Windows, o
  [pyenv-win](https://github.com/pyenv-win/pyenv-win)).
- **Poetry 2.x**, instalado isolado com `pipx install poetry`.

## Configuração do projeto

```bash
# 1. Python da versão fixada
pyenv install 3.13.14
pyenv local 3.13.14

# 2. Ambiente virtual dentro do projeto (.venv/)
poetry config virtualenvs.in-project true --local
poetry env use "$(pyenv which python)"
#   PowerShell: poetry env use (pyenv which python)

# 3. Dependências de produção + dev + docs
poetry install --with dev,docs

# 4. Hooks do Git (Ruff no commit, pytest no push)
poetry run pre-commit install

# 5. Conferência
poetry run python --version
```

!!! note "Sem pyenv"
    Se o pyenv não estiver disponível, aponte o Poetry para qualquer interpretador
    3.13 instalado: `poetry env use C:/caminho/para/python.exe`.

## Variáveis de ambiente

Copie o `.env.example` para `.env` e ajuste os valores. O `.env` não é versionado.

| Variável | Obrigatória | Padrão | Descrição |
|---|---|---|---|
| `OPENF1_BASE_URL` | sim | — | URL base da API (`https://api.openf1.org/v1`) |
| `REQUEST_TIMEOUT_SECONDS` | não | `30` | Timeout de cada requisição, em segundos (> 0) |
| `DEFAULT_YEAR` | não | `2023` | Ano selecionado ao abrir o dashboard (≥ 2023) |
| `TOP_N_LAPS` | não | `5` | Quantidade padrão de voltas no ranking (> 0) |
| `LOG_LEVEL` | não | `INFO` | `DEBUG`, `INFO`, `WARNING`, `ERROR` ou `CRITICAL` |

Valores inválidos geram uma mensagem clara na tela do dashboard.

## Verificações de qualidade

```bash
poetry run task format   # ruff check . --fix + ruff format .
poetry run task lint     # ruff check . + ruff format --check .
poetry run task test     # pytest; falha se a cobertura de f1 ficar abaixo de 50%
poetry run task docs-build  # mkdocs build --strict
```

Para navegar pela documentação localmente, com recarga automática a cada alteração:

```bash
poetry run task docs     # mkdocs serve → http://127.0.0.1:8000
```

As tarefas são definidas com o [taskipy](https://github.com/taskipy/taskipy) em
`[tool.taskipy.tasks]` no `pyproject.toml`. Use `poetry run task --list` para ver todas.
Os comandos originais (`poetry run pytest`, `poetry run ruff check .` etc.) continuam
funcionando.
