---
name: padroes-projeto-f1
description: Diretrizes obrigatórias de desenvolvimento do projeto F1 (Python). Define ambiente (pyenv + Poetry), qualidade de código (Ruff), testes (pytest + pytest-cov, cobertura mínima de 50%), documentação (MkDocs Material) e regras para agentes de IA. Consulte antes de criar, alterar ou revisar qualquer código do projeto.
---

# SKILL.md — Padrão de Engenharia do Projeto F1

Este documento é o **guia operacional obrigatório** do projeto. Ele vale para pessoas desenvolvedoras e para agentes de IA. Tudo marcado como **DEVE** ou **PROIBIDO** é regra. Não é sugestão.

> **Escopo do projeto:** consumo e análise de dados da [OpenF1 API](https://openf1.org/docs/) (veja o resumo em `doc_api.md`).
> **Pacote Python:** `f1`, localizado em `src/f1/`.

---

## Sumário

1. [Visão geral das ferramentas](#1-visão-geral-das-ferramentas)
2. [Ambiente e dependências](#2-ambiente-e-dependências)
3. [Qualidade e padronização de código](#3-qualidade-e-padronização-de-código)
4. [Testes automatizados](#4-testes-automatizados)
5. [Documentação técnica](#5-documentação-técnica)
6. [Estrutura do projeto](#6-estrutura-do-projeto)
7. [Diretrizes para agentes de IA](#7-diretrizes-para-agentes-de-ia)
8. [Checklist de conclusão de tarefa](#8-checklist-de-conclusão-de-tarefa)
9. [Estado atual do repositório e pendências de configuração](#9-estado-atual-do-repositório-e-pendências-de-configuração)

---

## 1. Visão geral das ferramentas

| Ferramenta | Papel no projeto | Onde fica a configuração |
|---|---|---|
| **pyenv** (no Windows: **pyenv-win**) | Fixa a versão do Python usada localmente | `.python-version` |
| **Poetry** (2.x) | Gerencia dependências, ambiente virtual e build | `pyproject.toml` + `poetry.lock` |
| **Ruff** | Lint (`ruff check`) e formatação (`ruff format`) | `pyproject.toml` → `[tool.ruff]` |
| **pytest** | Framework de testes unitários | `pyproject.toml` → `[tool.pytest.ini_options]` |
| **pytest-cov** | Mede a cobertura de testes | `pyproject.toml` → `[tool.coverage.*]` |
| **pytest-mock** | Fixture `mocker` para simular dependências | sem configuração |
| **MkDocs Material** | Site de documentação técnica | `mkdocs.yml` + `docs/` |
| **mkdocstrings[python]** | Gera a referência da API a partir das docstrings | `mkdocs.yml` |

Regras gerais:

- O `pyproject.toml` é o **arquivo central de configuração**. É **PROIBIDO** criar `setup.py`, `setup.cfg`, `requirements.txt`, `ruff.toml`, `.ruff.toml`, `pytest.ini`, `tox.ini` ou `.coveragerc` para configurar o que já é configurado no `pyproject.toml`. A única exceção é o `mkdocs.yml`, que é exigido pelo MkDocs.
- Todo comando de ferramenta do projeto **DEVE** rodar dentro do ambiente do Poetry, com `poetry run <comando>` ou com o ambiente ativado.

---

## 2. Ambiente e dependências

### 2.1 Regras obrigatórias

- A versão do Python **DEVE** estar fixada no arquivo `.python-version`, na raiz, e versionada no Git.
- A versão fixada **DEVE** atender ao `requires-python` do `pyproject.toml`, que hoje é `>=3.13`.
- Toda dependência **DEVE** ser instalada com `poetry add`. É **PROIBIDO** usar `pip install` no Python global, `pip install --user` ou instalar pacotes do projeto no sistema operacional.
- Dependências de produção ficam em `[project].dependencies`. Dependências de desenvolvimento (lint, testes, docs) **DEVEM** ficar em grupos do Poetry (`dev`, `docs`) e **NUNCA** em `[project].dependencies`.
- O `poetry.lock` **DEVE** ser versionado. Ele garante instalações reproduzíveis. Nunca edite esse arquivo à mão.
- Alterou o `pyproject.toml` à mão? Rode `poetry lock` e versione os dois arquivos juntos.

### 2.2 Configuração do ambiente do zero

**Pré-requisitos (uma vez por máquina):**

```powershell
# Windows (PowerShell): instalar o pyenv-win
Invoke-WebRequest -UseBasicParsing -Uri "https://raw.githubusercontent.com/pyenv-win/pyenv-win/master/pyenv-win/install-pyenv-win.ps1" -OutFile "./install-pyenv-win.ps1"; & "./install-pyenv-win.ps1"
# Reabra o terminal e confirme:
pyenv --version
```

```bash
# Linux/macOS: instalar o pyenv
curl https://pyenv.run | bash
# Siga as instruções exibidas para configurar o shell e reabra o terminal.
```

```bash
# Poetry (qualquer sistema): instalar com pipx, isolado do Python global
pipx install poetry
poetry --version   # deve ser 2.x
```

**Configuração do projeto (a cada clone):**

```bash
# 1. Instale a versão do Python fixada no projeto
pyenv install --list           # veja as versões 3.13.x disponíveis
pyenv install 3.13.5           # use a versão do .python-version
pyenv local 3.13.5             # cria/atualiza o .python-version (só na primeira configuração)

# 2. Crie o ambiente virtual dentro do projeto (.venv/)
poetry config virtualenvs.in-project true --local
poetry env use "$(pyenv which python)"
#   PowerShell: poetry env use (pyenv which python)

# 3. Instale tudo: produção + dev + docs
poetry install --with dev,docs

# 4. Confirme que o ambiente está correto
poetry run python --version
poetry env info
```

> `poetry config ... --local` grava o arquivo `poetry.toml`. Esse arquivo é configuração local da máquina e não deve ser versionado (veja a seção 9).

### 2.3 Comandos do dia a dia

| Objetivo | Comando |
|---|---|
| Adicionar dependência de produção | `poetry add httpx` |
| Adicionar dependência de desenvolvimento | `poetry add --group dev pytest` |
| Adicionar dependência de documentação | `poetry add --group docs mkdocs-material` |
| Remover dependência | `poetry remove <pacote>` (use `--group dev` se ela for desse grupo) |
| Atualizar o lock após editar o `pyproject.toml` | `poetry lock` |
| Sincronizar o ambiente com o lock | `poetry sync --with dev,docs` |
| Rodar um comando no ambiente | `poetry run <comando>` |
| Ativar o ambiente no terminal | `poetry env activate` (rode o comando que ele imprimir) |
| Ver dependências instaladas | `poetry show --tree` |

> No Poetry 2.x, o `poetry shell` foi removido. Use `poetry env activate` ou `poetry run`.

### 2.4 Instalação das ferramentas de desenvolvimento

```bash
poetry add --group dev ruff pytest pytest-cov pytest-mock
poetry add --group docs mkdocs-material "mkdocstrings[python]"
```

---

## 3. Qualidade e padronização de código

### 3.1 Propósito

O **Ruff** substitui flake8, isort, pyupgrade, black e similares numa ferramenta só. `ruff check` faz o lint. `ruff format` faz a formatação. **Nenhum** outro linter ou formatador pode ser adicionado ao projeto.

### 3.2 Regras obrigatórias

- Todo código em `src/` e `tests/` **DEVE** passar em `ruff check` e `ruff format --check` sem erros.
- Imports não utilizados (`F401`) **DEVEM** ser removidos. Não silencie esse aviso.
- Imports **DEVEM** seguir a ordem do isort, aplicada pela regra `I`: biblioteca padrão → terceiros → primeira parte (`f1`), com uma linha em branco entre os grupos.
- Use imports absolutos (`from f1.client import ...`). Imports relativos entre pacotes são proibidos (`TID252`).
- Ignorar uma regra **SÓ** é permitido com justificativa técnica, no próprio local, e com o código específico da regra:

  ```python
  resultado = eval(expr)  # noqa: S307 — expressão vem de constante interna validada em parse_config()
  ```

  É **PROIBIDO** usar `# noqa` sem código, `# ruff: noqa` no arquivo inteiro ou acrescentar regras ao `ignore` global sem explicar o motivo num comentário no `pyproject.toml`.

### 3.3 Configuração padrão (`pyproject.toml`)

```toml
[tool.ruff]
target-version = "py313"
line-length = 88
src = ["src", "tests"]

[tool.ruff.lint]
select = [
    "E", "W",   # pycodestyle
    "F",        # pyflakes (inclui F401: import não utilizado)
    "I",        # isort (ordem dos imports)
    "N",        # pep8-naming
    "UP",       # pyupgrade (sintaxe moderna)
    "B",        # flake8-bugbear (bugs prováveis)
    "C4",       # flake8-comprehensions
    "SIM",      # flake8-simplify
    "PTH",      # usar pathlib em vez de os.path
    "S",        # flake8-bandit (segurança)
    "PT",       # flake8-pytest-style
    "TID",      # flake8-tidy-imports
    "RUF",      # regras específicas do Ruff
]

[tool.ruff.lint.per-file-ignores]
# assert é a forma idiomática de verificar resultados no pytest
"tests/**/*.py" = ["S101"]

[tool.ruff.lint.flake8-tidy-imports]
ban-relative-imports = "all"

[tool.ruff.lint.isort]
known-first-party = ["f1"]

[tool.ruff.format]
quote-style = "double"
docstring-code-format = true
```

> Não existe outra configuração de formatação: o `ruff format` usa o `line-length` definido em `[tool.ruff]`. Não duplique esse valor em outro lugar.

### 3.4 Comandos padronizados

| Objetivo | Comando |
|---|---|
| Executar o lint | `poetry run ruff check .` |
| Corrigir o que for corrigível automaticamente | `poetry run ruff check . --fix` |
| Formatar o código | `poetry run ruff format .` |
| Verificar se o código está formatado (sem alterar nada) | `poetry run ruff format --check .` |
| Entender uma regra | `poetry run ruff rule F401` |

Sequência recomendada antes de finalizar qualquer alteração:

```bash
poetry run ruff check . --fix
poetry run ruff format .
poetry run ruff check .
poetry run ruff format --check .
```

### 3.5 Convenções de código

- Nomes: `snake_case` para funções, variáveis e módulos; `PascalCase` para classes; `UPPER_SNAKE_CASE` para constantes.
- Funções e métodos públicos **DEVEM** ter type hints completos e docstring no estilo **Google**. As docstrings alimentam a referência da API no MkDocs:

  ```python
  def buscar_sessoes(ano: int, *, cliente: OpenF1Client) -> list[Sessao]:
      """Retorna as sessões de uma temporada.

      Args:
          ano: Temporada desejada (a partir de 2023).
          cliente: Cliente HTTP da OpenF1.

      Returns:
          Lista de sessões ordenadas por data.

      Raises:
          ValueError: Se `ano` for anterior a 2023.
      """
  ```

- Use a sintaxe moderna de tipos: `list[str]`, `dict[str, int]`, `X | None`. Não use `typing.List` nem `Optional`.
- Use `pathlib.Path` para lidar com caminhos.
- URLs, tokens e credenciais (por exemplo, o login OAuth2 da OpenF1) **NUNCA** podem ficar fixos no código. Leia de variáveis de ambiente.

---

## 4. Testes automatizados

### 4.1 Propósito

O **pytest** é o único framework de testes do projeto. O **pytest-cov** mede a cobertura de `src/f1`. O **pytest-mock** fornece a fixture `mocker` para isolar dependências externas.

### 4.2 Regras obrigatórias

- Todo código novo ou alterado em `src/f1/` **DEVE** vir acompanhado de testes que cubram o comportamento esperado e os casos de erro.
- A cobertura de `src/f1` **DEVE** ser de **no mínimo 50%**. Nenhuma alteração pode deixar a cobertura abaixo desse valor. O pytest falha automaticamente quando isso acontece.
- Testes unitários **NÃO PODEM** acessar a rede, a OpenF1 API real, bancos de dados ou o sistema de arquivos fora de `tmp_path`. Simule tudo isso com mocks ou fixtures.
- Os testes **DEVEM** ser independentes entre si e da ordem em que rodam. Nada de estado global compartilhado.
- Os testes **DEVEM** ser determinísticos. Fixe datas, aleatoriedade e respostas externas.
- É **PROIBIDO** apagar, pular (`skip`) ou marcar como `xfail` um teste existente para contornar uma falha. Corrija o código ou, se o comportamento esperado mudou de propósito, ajuste o teste e explique o motivo.

### 4.3 Organização

Os testes ficam em `tests/`, separados do código de produção, espelhando a estrutura de `src/f1/`:

```text
src/f1/
├── client.py
└── analise/
    └── voltas.py
tests/
├── conftest.py          # fixtures compartilhadas
├── test_client.py
└── analise/
    └── test_voltas.py
```

- Arquivos: `test_<modulo>.py`. Funções: `test_<comportamento>_<condicao>`, por exemplo `test_buscar_sessoes_ano_invalido_levanta_erro`.
- Siga o padrão **Arrange → Act → Assert**, com uma intenção por teste.
- Use `@pytest.mark.parametrize` em vez de repetir testes quase iguais.
- Coloque fixtures reutilizáveis em `conftest.py`. Fixtures usadas por um só arquivo ficam nesse arquivo.
- Dados de exemplo da API (respostas JSON) ficam em `tests/fixtures/` e são carregados por fixtures.

### 4.4 Exemplo de referência

```python
import pytest

from f1.client import OpenF1Client


@pytest.fixture
def resposta_sessoes() -> list[dict]:
    return [{"session_key": 9158, "session_name": "Race", "year": 2023}]


def test_listar_sessoes_retorna_dados_da_api(mocker, resposta_sessoes):
    # Arrange
    get = mocker.patch("f1.client.httpx.get")
    get.return_value.json.return_value = resposta_sessoes
    cliente = OpenF1Client()

    # Act
    sessoes = cliente.listar_sessoes(ano=2023)

    # Assert
    assert sessoes == resposta_sessoes
    get.assert_called_once()


@pytest.mark.parametrize("ano", [2020, 2022])
def test_listar_sessoes_ano_sem_dados_levanta_erro(ano):
    with pytest.raises(ValueError, match="2023"):
        OpenF1Client().listar_sessoes(ano=ano)
```

> Faça o patch no ponto **onde o objeto é usado** (`f1.client.httpx.get`), não onde ele é definido.

### 4.5 Configuração padrão (`pyproject.toml`)

```toml
[tool.pytest.ini_options]
minversion = "8.0"
testpaths = ["tests"]
addopts = [
    "-ra",
    "--strict-markers",
    "--strict-config",
    "--cov=f1",
    "--cov-report=term-missing",
]

[tool.coverage.run]
source = ["f1"]
branch = true

[tool.coverage.report]
fail_under = 50
show_missing = true
skip_covered = false
exclude_also = [
    "if TYPE_CHECKING:",
    "if __name__ == .__main__.:",
]
```

> O limite de 50% fica **só** em `fail_under`. Não repita `--cov-fail-under` no `addopts` nem na linha de comando: isso gera duas fontes de verdade.
> O pacote é instalado em modo editável pelo `poetry install`, por isso `import f1` funciona nos testes sem mexer no `pythonpath`.

### 4.6 Comandos padronizados

| Objetivo | Comando |
|---|---|
| Rodar todos os testes com cobertura | `poetry run pytest` |
| Rodar um arquivo / um teste | `poetry run pytest tests/test_client.py::test_listar_sessoes_retorna_dados_da_api` |
| Filtrar por nome | `poetry run pytest -k sessoes` |
| Parar na primeira falha | `poetry run pytest -x` |
| Gerar relatório HTML de cobertura | `poetry run pytest --cov-report=html` (abre `htmlcov/index.html`) |
| Rodar sem cobertura (depuração rápida) | `poetry run pytest --no-cov -x` |

O terminal mostra a tabela de cobertura com as linhas não cobertas. Se a cobertura total ficar abaixo de 50%, aparece a mensagem `FAIL Required test coverage of 50% not reached` e o comando termina com código de saída diferente de zero.

---

## 5. Documentação técnica

### 5.1 Propósito

O **MkDocs** com o tema **Material for MkDocs** gera o site de documentação a partir de arquivos Markdown em `docs/`. O **mkdocstrings** monta a referência dos módulos a partir das docstrings, o que mantém a documentação da API sincronizada com o código.

### 5.2 Regras obrigatórias

- Toda a documentação **DEVE** ficar em `docs/`. A configuração **DEVE** ficar em `mkdocs.yml`, na raiz.
- Qualquer mudança funcional (nova funcionalidade, mudança de comportamento, novo módulo público) ou arquitetural **DEVE** atualizar as páginas afetadas na mesma alteração.
- A documentação **DEVE** compilar sem avisos com `mkdocs build --strict`.
- Os exemplos de código da documentação **DEVEM** funcionar com a versão atual do código.

### 5.3 Estrutura de páginas

```text
docs/
├── index.md                 # O que é o projeto e como começar
├── instalacao.md            # Ambiente do zero (espelha a seção 2 deste guia)
├── arquitetura.md           # Camadas, fluxo de dados, decisões de design
├── uso/
│   └── exemplos.md          # Exemplos práticos de uso
├── api-openf1.md            # Resumo da OpenF1 API (conteúdo atual de doc_api.md)
└── referencia/
    └── f1.md                # Referência gerada pelo mkdocstrings
```

Exemplo de `docs/referencia/f1.md`:

```markdown
# Referência da API

::: f1
```

### 5.4 Configuração padrão (`mkdocs.yml`)

```yaml
site_name: F1
site_description: Consumo e análise de dados da OpenF1 API
docs_dir: docs

theme:
  name: material
  language: pt-BR
  features:
    - navigation.sections
    - navigation.top
    - search.suggest
    - content.code.copy
  palette:
    - media: "(prefers-color-scheme: light)"
      scheme: default
      toggle:
        icon: material/weather-night
        name: Modo escuro
    - media: "(prefers-color-scheme: dark)"
      scheme: slate
      toggle:
        icon: material/weather-sunny
        name: Modo claro

plugins:
  - search:
      lang: pt
  - mkdocstrings:
      handlers:
        python:
          paths: [src]
          options:
            docstring_style: google
            show_source: false

markdown_extensions:
  - admonition
  - pymdownx.details
  - pymdownx.superfences
  - pymdownx.highlight
  - pymdownx.inlinehilite
  - pymdownx.tabbed:
      alternate_style: true
  - toc:
      permalink: true

nav:
  - Início: index.md
  - Instalação: instalacao.md
  - Arquitetura: arquitetura.md
  - Uso:
      - Exemplos: uso/exemplos.md
  - OpenF1 API: api-openf1.md
  - Referência: referencia/f1.md
```

### 5.5 Comandos padronizados

| Objetivo | Comando |
|---|---|
| Servidor local com recarga automática | `poetry run mkdocs serve` (abre em <http://127.0.0.1:8000>) |
| Build do site (gera `site/`) | `poetry run mkdocs build --strict` |

---

## 6. Estrutura do projeto

### 6.1 Estrutura-alvo

```text
F1/
├── src/
│   └── f1/                  # Código de produção (único pacote importável)
│       ├── __init__.py
│       └── ...              # módulos organizados por responsabilidade
├── tests/                   # Testes, espelhando src/f1/
│   ├── __init__.py
│   ├── conftest.py
│   └── fixtures/            # Respostas JSON de exemplo da API
├── docs/                    # Documentação MkDocs
├── pyproject.toml           # Configuração central (Poetry, Ruff, pytest, coverage)
├── poetry.lock              # Versionado
├── poetry.toml              # Config local do Poetry (NÃO versionado)
├── .python-version          # Versão do Python (pyenv)
├── mkdocs.yml
├── README.md
├── .gitignore
└── SKILL.md                 # Este guia
```

### 6.2 Regras de organização

- O layout `src/` é obrigatório. Todo código importável fica em `src/f1/`. Não crie pacotes Python na raiz.
- Separe por responsabilidade. Uma sugestão de camadas para o domínio OpenF1:
  - `f1/client.py` ou `f1/api/`: acesso HTTP à OpenF1 (único lugar que faz rede).
  - `f1/models.py` ou `f1/models/`: estruturas de dados (dataclasses ou equivalentes).
  - `f1/<dominio>/`: regras de negócio e análises (sessões, voltas, pilotos...), sem I/O direto.
- A lógica de negócio **NÃO** deve depender de chamadas HTTP diretas. Receba o cliente por parâmetro (injeção de dependência) para facilitar os testes.
- Antes de criar um módulo novo, verifique se já existe um módulo com essa responsabilidade.
- Scripts e notebooks exploratórios, se existirem, ficam fora de `src/` (por exemplo, `notebooks/`) e não entram na cobertura.

---

## 7. Diretrizes para agentes de IA

Estas regras valem para **qualquer agente de IA** que implemente, altere ou revise código neste repositório. Elas são obrigatórias.

### 7.1 Antes de começar

1. Leia este `SKILL.md`, o `pyproject.toml` e o `mkdocs.yml` (se existir).
2. Analise a estrutura de `src/f1/` e `tests/` antes de criar arquivos. Reaproveite módulos, fixtures e padrões que já existem.
3. Use a versão do Python do `.python-version` e as ferramentas listadas na seção 1. Não introduza outras ferramentas (black, isort, flake8, unittest, pip-tools, Sphinx...).

### 7.2 Durante a implementação

- **NUNCA** instale nada fora do ambiente do Poetry. Use apenas `poetry add` / `poetry add --group <grupo>`. É proibido usar `pip install`.
- **NUNCA** adicione dependências sem necessidade clara. Prefira a biblioteca padrão e informe toda dependência nova no resumo da tarefa.
- Siga as regras do Ruff da seção 3. Não adicione `# noqa`, entradas em `ignore` ou `per-file-ignores` sem justificativa técnica escrita.
- Crie ou atualize testes para **toda** funcionalidade implementada ou alterada, simulando a OpenF1 API e qualquer outro serviço externo.
- **NUNCA** remova, pule ou enfraqueça testes existentes (asserts mais frouxos, `skip`, `xfail`) para fazer a suíte passar.
- **NUNCA** reduza o `fail_under`, desabilite regras do Ruff ou altere configurações de qualidade para contornar falhas.
- Atualize `docs/` quando houver mudança funcional ou arquitetural.
- Não altere arquivos de configuração (`pyproject.toml`, `mkdocs.yml`, `.python-version`, `.gitignore`) nem implemente funcionalidades fora do escopo pedido sem autorização explícita.
- Não grave segredos, tokens ou credenciais em código, testes, documentação ou commits.

### 7.3 Antes de considerar a tarefa concluída

Execute **todas** as verificações abaixo e confirme que todas passam:

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run pytest
poetry run mkdocs build --strict   # quando houver alteração em docs/ ou docstrings
```

Se alguma verificação falhar, corrija antes de encerrar. Se não for possível corrigir, informe **explicitamente** qual verificação falhou, a saída do erro e o motivo. É proibido declarar a tarefa concluída com verificações falhando ou sem tê-las executado.

No resumo final, informe: o que mudou, quais testes foram criados ou alterados, a cobertura obtida, dependências adicionadas e páginas de documentação atualizadas.

---

## 8. Checklist de conclusão de tarefa

Vale para pessoas e agentes. Uma tarefa só está concluída quando:

- [ ] O código está em `src/f1/`, no módulo com a responsabilidade adequada.
- [ ] `poetry run ruff check .` passa sem erros.
- [ ] `poetry run ruff format --check .` passa sem erros.
- [ ] Há testes novos ou atualizados para o comportamento alterado, sem acesso à rede.
- [ ] `poetry run pytest` passa e a cobertura de `f1` é ≥ 50%.
- [ ] Nenhum teste foi removido, pulado ou enfraquecido para contornar falhas.
- [ ] A documentação em `docs/` foi atualizada (se aplicável) e `poetry run mkdocs build --strict` passa.
- [ ] Dependências novas foram adicionadas pelo Poetry, no grupo certo, e o `poetry.lock` está atualizado.
- [ ] Não há segredos nem credenciais no código.

---

## 9. Estado atual do repositório e pendências de configuração

Esta seção registra o que falta para o repositório atender a este padrão. **Os itens abaixo não foram aplicados.** Cada um precisa de autorização explícita antes de ser feito.

| Item | Situação atual | Ação necessária |
|---|---|---|
| `.python-version` | Ausente | `pyenv local 3.13.x` e versionar o arquivo |
| pyenv | Não está instalado/no PATH nesta máquina (Windows) | Instalar o pyenv-win (seção 2.2) |
| `poetry.lock` | Ausente | `poetry install` / `poetry lock` e versionar |
| Dependências de dev/docs | Nenhuma declarada | Rodar os comandos da seção 2.4 |
| `[tool.ruff]` | Ausente no `pyproject.toml` | Adicionar o bloco da seção 3.3 |
| `[tool.pytest.ini_options]` e `[tool.coverage.*]` | Ausentes | Adicionar os blocos da seção 4.5 |
| `mkdocs.yml` e `docs/` | Ausentes | Criar conforme as seções 5.3 e 5.4 |
| `doc_api.md` | Na raiz | Mover para `docs/api-openf1.md` |
| `.gitignore` | Ausente | Criar com, no mínimo, o conteúdo abaixo |
| `[project].description` | Vazio | Preencher com a descrição do projeto |

Conteúdo mínimo sugerido para o `.gitignore`:

```gitignore
# Ambiente
.venv/
poetry.toml
__pycache__/
*.py[cod]

# Ferramentas
.ruff_cache/
.pytest_cache/
.coverage
.coverage.*
htmlcov/
coverage.xml

# Documentação
site/

# Segredos
.env
```

Depois de aplicar as pendências, esta seção deve ser atualizada ou removida.
