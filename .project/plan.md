# F1 Dashboard — Plano de Implementação

## Context

Criar um dashboard **Streamlit** que mostra as **5 voltas mais rápidas por circuito** e o piloto que fez cada uma, com dados da [OpenF1 API](https://openf1.org/docs/) (resumo em [`doc_api.md`](doc_api.md)). O projeto segue à risca as regras do [`SKILL.md`](SKILL.md): Poetry, Ruff, pytest com cobertura ≥ 50%, type hints, docstrings Google, logging estruturado, injeção de dependência e documentação MkDocs.

Fluxo principal: o usuário escolhe **ano** e **circuito (meeting)**. O sistema busca as sessões do fim de semana, junta as voltas e os pilotos de cada sessão, descarta as voltas inválidas e mostra o **Top N** (padrão 5).

---

## Estrutura de Arquivos

Hoje existem apenas `src/f1/__init__.py` e `tests/__init__.py`. É preciso criar todos os arquivos abaixo:

```text
src/f1/
├── ingestion/
│   ├── __init__.py
│   ├── http_client.py        # requests.Session com retry/timeout
│   └── openf1_client.py      # 4 repos concretos (Meeting, Session, Lap, Driver)
├── processing/
│   ├── __init__.py
│   └── lap_processor.py      # filter_valid_laps + compute_top_n_laps (lógica pura)
├── domain/
│   ├── __init__.py
│   ├── models.py             # Pydantic v2: Meeting, Session, Lap, Driver, FastestLapEntry
│   ├── repositories.py       # ABCs: MeetingRepo, SessionRepo, LapRepo, DriverRepo
│   └── services.py           # F1DashboardService (orquestra repos + processing)
├── utils/
│   ├── __init__.py
│   ├── logger.py             # get_logger(name) → logging.Logger
│   └── config.py             # BASE_URL, REQUEST_TIMEOUT, DEFAULT_YEAR, TOP_N_LAPS
└── dashboard.py              # Streamlit app (composition root + UI)

tests/
├── conftest.py               # fixtures: sample_laps, sample_drivers, sample_sessions
├── fixtures/                 # respostas JSON reduzidas da OpenF1
│   ├── meetings.json
│   ├── sessions.json
│   ├── laps.json
│   └── drivers.json
├── unit/
│   ├── __init__.py
│   ├── test_config.py
│   ├── test_models.py
│   ├── test_lap_processor.py
│   └── test_services.py
└── integration/
    ├── __init__.py
    ├── test_http_client.py
    └── test_openf1_client.py # HTTP simulado com mocker (sem rede real)

docs/                         # MkDocs Material (SKILL §5.3)
├── index.md
├── instalacao.md
├── arquitetura.md
├── uso/exemplos.md
├── api-openf1.md             # conteúdo atual de doc_api.md
└── referencia/f1.md

.env.example                  # OPENF1_BASE_URL, REQUEST_TIMEOUT_SECONDS, DEFAULT_YEAR, TOP_N_LAPS, LOG_LEVEL
.gitignore                    # .env, __pycache__, .venv, htmlcov, .ruff_cache, .pytest_cache, site/, poetry.toml
.python-version               # 3.13.x (pyenv)
mkdocs.yml
```

---

## Arquivos Críticos a Modificar

- `pyproject.toml`: preencher `description`, adicionar as dependências e os blocos `[tool.ruff]`, `[tool.pytest.ini_options]` e `[tool.coverage.*]` (SKILL §3.3 e §4.5).
- `src/f1/__init__.py`: já existe; continua vazio (ou só com `__version__`).
- `tests/__init__.py`: já existe; continua vazio.
- `README.md`: corrigir o título duplicado e incluir o comando para rodar o dashboard.
- `doc_api.md`: mover para `docs/api-openf1.md` com `git mv`.

---

## Dependências

| Grupo | Pacotes | Motivo |
|---|---|---|
| produção | `requests` | Cliente HTTP com `Session` e `HTTPAdapter`/`Retry` |
| produção | `pydantic` (v2) | Validação e parsing dos JSON da API |
| produção | `streamlit` | Interface do dashboard |
| produção | `pandas` | Tabela e gráfico do Top N (já é dependência do Streamlit) |
| produção | `python-dotenv` | Carregar o `.env` no composition root |
| dev | `ruff`, `pytest`, `pytest-cov`, `pytest-mock` | Padrão do SKILL §2.4 |
| docs | `mkdocs-material`, `mkdocstrings[python]` | Padrão do SKILL §2.4 |

```bash
poetry add requests pydantic streamlit pandas python-dotenv
poetry add --group dev ruff pytest pytest-cov pytest-mock
poetry add --group docs mkdocs-material "mkdocstrings[python]"
```

---

## Passos de Implementação

### 1. Fundação do ambiente (pendências do SKILL §9)

1. `pyenv install 3.13.x` e `pyenv local 3.13.x`, que gera o `.python-version`.
2. `poetry config virtualenvs.in-project true --local` e `poetry env use (pyenv which python)`.
3. Criar o `.gitignore` e o `.env.example`.
4. Editar o `pyproject.toml` (configurações do SKILL) e instalar as dependências da tabela acima.
5. Versionar `pyproject.toml`, `poetry.lock`, `.python-version` e `.gitignore`.

### 2. `utils/config.py` e `utils/logger.py`

- `Settings` (dataclass `frozen`) com `base_url`, `request_timeout`, `default_year`, `top_n_laps` e `log_level`.
- `load_settings(env: Mapping[str, str] | None = None) -> Settings` lê `os.environ` (ou o mapping injetado, para os testes), converte os tipos e valida: `OPENF1_BASE_URL` é obrigatória, `default_year >= 2023` e `top_n_laps > 0`. Valor inválido levanta `ValueError` com uma mensagem clara.
- Nenhuma URL fixa no código: o valor fica só no `.env.example` (SKILL §3.5).
- `get_logger(name) -> logging.Logger` configura o formato estruturado (`%(asctime)s %(levelname)s %(name)s %(message)s` com `key=value` no `extra`) uma única vez, com o nível vindo de `LOG_LEVEL`.

### 3. `domain/models.py` (Pydantic v2)

- `Meeting`: `meeting_key`, `meeting_name`, `circuit_short_name`, `country_name`, `year`, `date_start`.
- `Session`: `session_key`, `meeting_key`, `session_name`, `session_type`, `date_start`, `is_cancelled` (padrão `False`).
- `Lap`: `session_key`, `driver_number`, `lap_number`, `lap_duration: float | None`, `duration_sector_1/2/3: float | None`, `is_pit_out_lap: bool | None`, `date_start: datetime | None`.
- `Driver`: `session_key`, `driver_number`, `full_name`, `name_acronym`, `team_name`, `team_colour: str | None`, `headshot_url: str | None`.
- `FastestLapEntry`: `position`, `driver_name`, `name_acronym`, `team_name`, `team_colour`, `lap_duration`, `lap_number`, `session_name`, `circuit` e a propriedade `lap_time_formatted` (`1:32.456`).
- Todos com `model_config = ConfigDict(extra="ignore", frozen=True)`. Campos depreciados (`country_code`, `pit_duration`) não são usados.

### 4. `domain/repositories.py` (ABCs)

```python
class MeetingRepo(ABC):
    @abstractmethod
    def list_by_year(self, year: int) -> list[Meeting]: ...


class SessionRepo(ABC):
    @abstractmethod
    def list_by_meeting(self, meeting_key: int) -> list[Session]: ...


class LapRepo(ABC):
    @abstractmethod
    def list_by_session(self, session_key: int) -> list[Lap]: ...


class DriverRepo(ABC):
    @abstractmethod
    def list_by_session(self, session_key: int) -> list[Driver]: ...
```

### 5. `ingestion/http_client.py`

- `HttpClient(base_url: str, timeout: float, session: requests.Session | None = None)`.
- Por padrão, monta a `Session` com `HTTPAdapter(max_retries=Retry(total=3, backoff_factor=0.5, status_forcelist=(429, 500, 502, 503, 504), allowed_methods=("GET",)))`.
- `get_json(endpoint: str, params: dict | None = None) -> list[dict]` chama `raise_for_status()`, valida que a resposta é uma lista e registra no log o endpoint, os parâmetros, o status e a duração.
- Erros viram `OpenF1Error` (definida em `ingestion/__init__.py` ou num `errors.py`), sem expor detalhes internos.

### 6. `ingestion/openf1_client.py`

- `OpenF1MeetingRepo`, `OpenF1SessionRepo`, `OpenF1LapRepo` e `OpenF1DriverRepo` implementam as ABCs e recebem `HttpClient` por injeção.
- Endpoints: `meetings?year=`, `sessions?meeting_key=`, `laps?session_key=` e `drivers?session_key=`.
- Convertem cada item com `Model.model_validate(item)`. Um item inválido gera um log `warning` e é ignorado, sem derrubar a lista inteira.
- `MeetingRepo.list_by_year` rejeita `year < 2023` (não há dados antes disso).

### 7. `processing/lap_processor.py` (lógica pura, sem I/O)

- `filter_valid_laps(laps: Iterable[Lap]) -> list[Lap]` descarta as voltas com `lap_duration` nulo ou ≤ 0 e as voltas de saída do pit (`is_pit_out_lap`).
- `compute_top_n_laps(laps, drivers, sessions, *, circuit: str, n: int) -> list[FastestLapEntry]`:
  - Junta cada volta ao piloto pela chave `(session_key, driver_number)` e à sessão por `session_key`.
  - Ordena por `lap_duration` em ordem crescente (desempate por `date_start`) e devolve as `n` primeiras com `position` de 1 a n.
  - Piloto sem cadastro na sessão aparece como `#<driver_number>`.
  - `n <= 0` levanta `ValueError`.

### 8. `domain/services.py`

- `F1DashboardService(meetings: MeetingRepo, sessions: SessionRepo, laps: LapRepo, drivers: DriverRepo, logger: logging.Logger | None = None)`.
- `list_circuits(year) -> list[Meeting]`: meetings do ano, ordenados por `date_start`.
- `get_top_laps(meeting_key, *, n, session_types: set[str] | None = None) -> list[FastestLapEntry]`:
  1. Busca as sessões do meeting, ignorando as canceladas e filtrando por `session_types` quando informado (ex.: `{"Race", "Qualifying"}`).
  2. Para cada sessão, busca as voltas e os pilotos.
  3. Chama `filter_valid_laps` e depois `compute_top_n_laps`.
- O serviço não sabe nada de HTTP nem de Streamlit.

### 9. `dashboard.py` (composition root + UI)

- `build_service(settings: Settings) -> F1DashboardService` monta `HttpClient` → repos → serviço. É o único lugar que liga as camadas.
- `main()`:
  - `load_dotenv()`, `load_settings()` e `get_logger()`.
  - Sidebar: ano (padrão `DEFAULT_YEAR`), circuito (`selectbox` com `meeting_name — circuit_short_name`), tipos de sessão (`multiselect`) e N (`slider`, padrão `TOP_N_LAPS`).
  - Corpo: título do circuito, `st.dataframe` com Posição, Piloto, Equipe, Tempo, Volta e Sessão, e um gráfico de barras horizontais com as cores das equipes (`team_colour`).
  - Cache das chamadas com `@st.cache_data(ttl=3600)` e `@st.cache_resource` para o serviço.
  - Mensagens amigáveis para os casos sem dados (`st.info`) e para `OpenF1Error` (`st.error`).
- Fica fino de propósito: toda a lógica testável está nas camadas abaixo.
- Execução: `poetry run streamlit run src/f1/dashboard.py`.

### 10. Testes

- `conftest.py` carrega `tests/fixtures/*.json` e expõe `sample_laps`, `sample_drivers`, `sample_sessions` e `settings_fake`.
- **unit/**
  - `test_config.py`: valores válidos, variável obrigatória ausente e ano/N inválidos (`parametrize`).
  - `test_models.py`: parsing das fixtures, campos extras ignorados, `null` aceito e `lap_time_formatted`.
  - `test_lap_processor.py`: filtro (pit out, `None`, ≤ 0), ordenação, desempate, `n` maior que o total, lista vazia, piloto ausente e `n <= 0`.
  - `test_services.py`: repos falsos (classes que implementam as ABCs), filtro por `session_types`, sessões canceladas e ordem dos circuitos.
- **integration/**
  - `test_http_client.py`: `mocker.patch.object(session, "get")` simulando 200, 404, 500, timeout e resposta que não é lista.
  - `test_openf1_client.py`: cada repo com `HttpClient` simulado, conferindo os parâmetros enviados e a conversão para os modelos.
- **Nenhum teste acessa a rede** (SKILL §4.2). Meta: cobertura bem acima de 50% fora do `dashboard.py`.

### 11. Documentação (MkDocs)

- Criar o `mkdocs.yml` conforme o SKILL §5.4 e as páginas da árvore `docs/`.
- `arquitetura.md`: diagrama das camadas `ingestion → domain (repos/services) ← processing`, com `dashboard.py` como composition root.
- `uso/exemplos.md`: como rodar o dashboard e como usar o `F1DashboardService` direto no Python.
- `referencia/f1.md`: `::: f1`, gerada a partir das docstrings.
- Ao final, atualizar ou remover o SKILL §9.

---

## Fluxo de Dados

```text
Streamlit (dashboard.py)
   │  ano, circuito, N, tipos de sessão
   ▼
F1DashboardService ──► MeetingRepo / SessionRepo / LapRepo / DriverRepo (ABCs)
   │                         ▲
   │                         │ implementados por
   │                  ingestion/openf1_client.py ──► HttpClient ──► OpenF1 API
   ▼
processing/lap_processor.py
   filter_valid_laps → compute_top_n_laps
   ▼
list[FastestLapEntry] ──► tabela + gráfico
```

---

## Observações da API

- `laps` sem `driver_number` traz todas as voltas da sessão numa única chamada, então são 2 chamadas por sessão (laps + drivers).
- `lap_duration` pode vir `null` (volta incompleta, bandeira vermelha). O filtro trata isso.
- `segments_sector_*` são arrays e não servem como filtro (não são usados aqui).
- Os limites de requisição não são documentados: o retry com backoff e o cache do Streamlit reduzem o risco.

---

## Verificação

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run pytest                  # cobertura de f1 ≥ 50%
poetry run mkdocs build --strict
poetry run streamlit run src/f1/dashboard.py   # teste manual com a API real
```

Teste manual: abrir <http://localhost:8501>, escolher 2024 e Singapura, conferir as 5 voltas mais rápidas e o piloto de cada uma, e comparar o resultado com uma consulta direta a `laps?session_key=<quali>`.
