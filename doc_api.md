# OpenF1 API — Resumo

> Fonte: <https://openf1.org/docs/>. Resumo dos principais tópicos para uso no projeto.

## 1. Visão geral

- **URL base:** `https://api.openf1.org/v1/<endpoint>`
- **Dados históricos:** gratuitos, a partir da temporada **2023**, sem autenticação.
- **Dados em tempo real:** exigem assinatura paga e autenticação OAuth2.
- **Formato:** JSON por padrão (array de objetos). Adicione `csv=true` para receber CSV.

```text
https://api.openf1.org/v1/sessions?year=2024&csv=true
```

## 2. Autenticação (apenas para tempo real)

1. Envie um `POST` para `https://api.openf1.org/token` com os campos de formulário `username` e `password`.
2. A resposta traz `access_token`, `expires_in` (3600 s, ou seja, **1 hora**) e `token_type` (`bearer`).
3. Nas chamadas REST, envie o header `Authorization: Bearer <access_token>`.

Usuários autenticados têm limites de requisição maiores, mas a documentação não informa os valores. Códigos de erro também não estão documentados.

## 3. Filtros de consulta

Qualquer atributo pode ser usado como filtro, exceto os que são arrays (por exemplo `segments_sector_1`).

| Tipo | Exemplo |
|---|---|
| Igualdade | `driver_number=55` |
| Comparação (`>`, `<`, `>=`, `<=`) | `speed>=315`, `position<=3` |
| Intervalo | `interval>0&interval<0.005` |
| Vários valores | `driver_number=4&driver_number=81` |
| Booleano | `is_pit_out_lap=true` |
| Texto com espaço | `flag=BLACK AND WHITE` |
| Datas | `date>=2023-01-01&date<2023-09-01` |
| Mais recente | `session_key=latest`, `meeting_key=latest` |

- As datas aceitam os formatos do `dateutil.parser.parse`, como `2021-09-10`, `2021-09-10T14:30:20+00:00` e `10 September 2021`.
- Os operadores podem ser enviados codificados na URL, por exemplo `%3E%3D` para `>=` e `%3C%3D` para `<=`.

## 4. Conceitos-chave

```text
meeting_key  →  fim de semana de GP ou teste (ex.: GP de Singapura 2024)
  └── session_key  →  sessão (Practice 1, Qualifying, Sprint, Race...)
        └── driver_number  →  piloto
```

Quase todos os endpoints retornam `meeting_key` e `session_key`, que servem para relacionar os dados entre si.

## 5. Endpoints

| Endpoint | Descrição | Atualização / observação |
|---|---|---|
| `car_data` | Telemetria do carro | ~3,7 Hz |
| `championship_drivers` *(beta)* | Classificação do campeonato de pilotos | Só em corridas |
| `championship_teams` *(beta)* | Classificação do campeonato de construtores | Só em corridas |
| `drivers` | Dados dos pilotos em cada sessão | — |
| `intervals` | Gap para o líder e para o carro da frente | ~4 s, só em corridas |
| `laps` | Tempos de volta, setores e velocidades | — |
| `location` | Posição aproximada (x, y, z) do carro na pista | ~3,7 Hz |
| `meetings` | Fins de semana de GP e testes | Diária (00:00 UTC) |
| `overtakes` | Ultrapassagens | Só em corridas, pode estar incompleto |
| `pit` | Passagens pelo pit lane | — |
| `position` | Posição dos pilotos ao longo da sessão | — |
| `race_control` | Bandeiras, safety car, DRS, mensagens da direção de prova | — |
| `sessions` | Sessões (treinos, quali, sprint, corrida) | Diária (00:00 UTC) |
| `session_result` | Resultado final da sessão | Minutos após o resultado oficial |
| `starting_grid` | Grid de largada | Minutos após o resultado oficial |
| `stints` | Stints (períodos com o mesmo jogo de pneus) | — |
| `team_radio` | Áudios de rádio entre piloto e equipe | Seleção limitada |
| `weather` | Condições do clima na pista | A cada 1 min |

### Campos principais e exemplos

**`car_data`**: `brake` (0 ou 100), `date`, `driver_number`, `drs`, `n_gear` (0 = neutro, 1–8), `rpm`, `speed` (km/h), `throttle` (%).
`/v1/car_data?driver_number=55&session_key=9159&speed>=315`

**`championship_drivers`**: `driver_number`, `points_start`, `points_current`, `position_start`, `position_current`.
`/v1/championship_drivers?session_key=9839&driver_number=4&driver_number=81`

**`championship_teams`**: `team_name`, `points_start`, `points_current`, `position_start`, `position_current`.
`/v1/championship_teams?session_key=9839&team_name=McLaren`

**`drivers`**: `broadcast_name`, `driver_number`, `first_name`, `last_name`, `full_name`, `name_acronym`, `headshot_url`, `team_name`, `team_colour` (hex RRGGBB), `country_code` *(depreciado)*.
`/v1/drivers?driver_number=1&session_key=9158`

**`intervals`**: `date`, `driver_number`, `gap_to_leader` e `interval`. Ambos são dados em segundos; vêm como `+1 LAP` quando o piloto está uma volta atrás e como `null` para o líder.
`/v1/intervals?session_key=9165&interval>0&interval<0.005`

**`laps`**: `lap_number`, `date_start`, `lap_duration`, `duration_sector_1/2/3`, `i1_speed`, `i2_speed`, `st_speed` (speed trap), `is_pit_out_lap`, `segments_sector_1/2/3` (mini-setores; não disponíveis em corridas).
`/v1/laps?session_key=9161&driver_number=63&lap_number=8`

**`location`**: `date`, `driver_number`, `x`, `y`, `z`. A origem é arbitrária; os valores mostram o progresso na pista, mas não a posição lateral.
`/v1/location?session_key=9161&driver_number=81&date>2023-09-16T13:03:35.200&date<2023-09-16T13:03:35.800`

**`meetings`**: `meeting_key`, `meeting_name`, `meeting_official_name`, `year`, `date_start`, `date_end`, `gmt_offset`, `location`, `country_name`, `country_code`, `circuit_key`, `circuit_short_name`, `circuit_type`, `circuit_image`, `is_cancelled`.
`/v1/meetings?year=2026&country_name=Singapore`

**`overtakes`**: `date`, `overtaking_driver_number`, `overtaken_driver_number`, `position` (posição de quem ultrapassou, depois da manobra).
`/v1/overtakes?session_key=9636&overtaking_driver_number=63`

**`pit`**: `date`, `driver_number`, `lap_number`, `lane_duration` (tempo no pit lane), `stop_duration` (tempo parado; disponível desde o GP dos EUA de 2024), `pit_duration` *(depreciado)*.
`/v1/pit?session_key=9877&stop_duration<2.3`

**`position`**: `date`, `driver_number`, `position`.
`/v1/position?meeting_key=1217&driver_number=40&position<=3`

**`race_control`**: `category` (`Flag`, `SafetyCar`, `Drs`, `SessionStatus`, `CarEvent`...), `flag` (`GREEN`, `YELLOW`, `DOUBLE YELLOW`, `CHEQUERED`...), `message`, `scope` (`Track`, `Driver`, `Sector`), `sector`, `lap_number`, `qualifying_phase`, `driver_number`.
`/v1/race_control?flag=BLACK AND WHITE&driver_number=1&date>=2023-01-01&date<2023-09-01`

**`sessions`**: `session_key`, `session_name` (`Practice 1`, `Qualifying`, `Race`...), `session_type`, `date_start`, `date_end`, `year`, `circuit_short_name`, `country_name`, `is_cancelled`.
`/v1/sessions?country_name=Belgium&session_name=Sprint%20Qualifying&year=2023`

**`session_result`**: `position`, `driver_number`, `number_of_laps`, `dnf`, `dns`, `dsq`, `duration` e `gap_to_leader` (na classificação, ambos são arrays com os valores de Q1, Q2 e Q3).
`/v1/session_result?session_key=7782&position<=3`

**`starting_grid`**: `position`, `driver_number`, `lap_duration` (volta da classificação).
`/v1/starting_grid?session_key=7783&position<=3`

**`stints`**: `stint_number`, `driver_number`, `compound` (`SOFT`, `MEDIUM`, `HARD`...), `lap_start`, `lap_end`, `tyre_age_at_start`.
`/v1/stints?session_key=9165&tyre_age_at_start>=3`

**`team_radio`**: `date`, `driver_number`, `recording_url` (arquivo MP3).
`/v1/team_radio?session_key=9158&driver_number=11`

**`weather`**: `air_temperature` e `track_temperature` (°C), `humidity` (%), `pressure` (mbar), `rainfall`, `wind_direction` (0–359°), `wind_speed` (m/s).
`/v1/weather?meeting_key=1208&wind_direction>=130&track_temperature>=52`

## 6. Tabelas de códigos

**DRS (`car_data.drs`)**

| Valor | Significado |
|---|---|
| 0, 1 | DRS desligado |
| 8 | Elegível; ativação na próxima zona |
| 10, 12, 14 | DRS ligado |
| 2, 3, 9 | Desconhecido |

**Mini-setores (`laps.segments_sector_*`)**

| Valor | Cor |
|---|---|
| 0 | Não disponível |
| 2048 | Amarelo |
| 2049 | Verde |
| 2051 | Roxo |
| 2064 | Pit lane |
| 2050, 2052, 2068 | Desconhecido |

## 7. Streaming em tempo real (MQTT / WebSocket)

Requer autenticação. É o método recomendado para dados ao vivo, em vez de fazer polling na API REST.

- **MQTT:** `mqtt.openf1.org`, porta `8883` (TLS)
- **WebSocket:** `wss://mqtt.openf1.org:8084/mqtt`
- **Credenciais:** o usuário pode ser qualquer string não vazia; a senha é o `access_token`.
- **Tópicos:** iguais aos endpoints (`v1/laps`, `v1/location`...). Use `#` para assinar todos.
- **Mensagens:** o mesmo JSON da API REST, com dois campos extras:
  - `_id`: número crescente, útil para ordenar as mensagens.
  - `_key`: identifica o mesmo objeto entre atualizações; útil em `v1/laps`, que é atualizado durante a volta.
- O token expira em 1 h, então clientes de longa duração precisam renová-lo. Faça a troca de token no backend, não no cliente.

## 8. Observações e limitações

- `intervals`, `overtakes` e os endpoints de campeonato só têm dados de **corridas**.
- `drivers.country_code` e `pit.pit_duration` estão **depreciados** e serão removidos no fim da temporada 2026.
- `pit.stop_duration` existe a partir do GP dos EUA de 2024. Desde 2026, pode faltar durante a sessão ao vivo e costuma ser preenchido horas depois.
- `team_radio` traz apenas uma seleção dos áudios, e a cobertura caiu muito em 2026.
- Limites numéricos de requisição e códigos de erro não estão documentados.

## 9. Exemplo rápido em Python

```python
import requests

BASE = "https://api.openf1.org/v1"

# Sessão mais recente
sessao = requests.get(f"{BASE}/sessions", params={"session_key": "latest"}).json()[0]
print(sessao["session_name"], sessao["circuit_short_name"], sessao["year"])

# Voltas de um piloto nessa sessão
voltas = requests.get(
    f"{BASE}/laps",
    params={"session_key": sessao["session_key"], "driver_number": 1},
).json()

# Filtros com operadores: monte a query manualmente
r = requests.get(f"{BASE}/car_data?session_key=9159&driver_number=55&speed>=315")
```

## 10. Links

- Documentação: <https://openf1.org/docs/>
- Autenticação e streaming: <https://openf1.org/auth.html>
- Repositório: <https://github.com/br-g/openf1>
