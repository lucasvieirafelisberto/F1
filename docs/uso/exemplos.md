# Exemplos de uso

## Dashboard

```bash
poetry run streamlit run src/f1/dashboard.py
```

Abra <http://localhost:8501> e use a barra lateral:

- **Ano**: temporadas a partir de 2023 (padrão: `DEFAULT_YEAR`).
- **Circuito**: no formato `meeting_name — circuit_short_name`.
- **Tipos de sessão**: `Practice`, `Qualifying` e `Race` (sprints têm tipo `Race` ou
  `Qualifying` na OpenF1).
- **Quantidade de voltas**: de 1 a 20 (padrão: `TOP_N_LAPS`).

## Usando o serviço direto no Python

O `F1DashboardService` não depende do Streamlit e pode ser usado em scripts ou
notebooks:

```python
from dotenv import load_dotenv

from f1.dashboard import build_service
from f1.utils.config import load_settings

load_dotenv()
service = build_service(load_settings())

meetings = service.list_circuits(2024)
singapore = next(m for m in meetings if m.circuit_short_name == "Singapore")

top5 = service.get_top_laps(
    singapore.meeting_key,
    n=5,
    session_types={"Qualifying"},
    circuit=singapore.circuit_short_name,
)
for entry in top5:
    print(entry.position, entry.driver_name, entry.team_name, entry.lap_time_formatted)
```

## Usando só o processamento

As funções de `f1.processing.lap_processor` são puras e funcionam com qualquer lista de
modelos:

```python
from f1.domain.models import Driver, Lap
from f1.processing.lap_processor import compute_top_n_laps, filter_valid_laps

laps = [
    Lap(session_key=1, driver_number=4, lap_number=2, lap_duration=89.95),
    Lap(
        session_key=1,
        driver_number=1,
        lap_number=1,
        lap_duration=120.0,
        is_pit_out_lap=True,
    ),
    Lap(session_key=1, driver_number=16, lap_number=3, lap_duration=None),
]
drivers = [
    Driver(session_key=1, driver_number=4, full_name="Lando NORRIS", name_acronym="NOR")
]

top = compute_top_n_laps(filter_valid_laps(laps), drivers, [], circuit="Singapore", n=5)
print(top[0].driver_name, top[0].lap_time_formatted)  # Lando NORRIS 1:29.950
```

## Implementando outra fonte de dados

Para trocar a OpenF1 por outra fonte (cache local, banco etc.), implemente as ABCs de
`f1.domain.repositories` e passe-as ao serviço:

```python
from f1.domain.models import Meeting
from f1.domain.repositories import MeetingRepo


class InMemoryMeetingRepo(MeetingRepo):
    def __init__(self, meetings: list[Meeting]) -> None:
        self._meetings = meetings

    def list_by_year(self, year: int) -> list[Meeting]:
        return [m for m in self._meetings if m.year == year]
```
