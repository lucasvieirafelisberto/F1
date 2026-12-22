# Arquitetura

O código fica em `src/f1/` e é dividido em camadas. As regras de negócio dependem apenas
de **abstrações** (repositórios); as implementações concretas são injetadas pelo
*composition root* (`dashboard.py`).

```text
src/f1/
├── utils/          config.py (Settings, load_settings) · logger.py (get_logger)
├── domain/         models.py (Pydantic) · repositories.py (ABCs) · services.py
├── processing/     lap_processor.py (funções puras)
├── ingestion/      http_client.py (HttpClient) · openf1_client.py (repos OpenF1)
└── dashboard.py    composition root + UI Streamlit
```

## Dependências entre camadas

```text
            dashboard.py  (composition root)
             │        │
             ▼        ▼
       ingestion ──► domain ◄── processing
   (HTTP, repos)   (modelos,    (filtro e
                   ABCs,         ranking)
                   serviço)
```

- **domain** não importa `ingestion` nem Streamlit. O `F1DashboardService` recebe os
  repositórios no construtor.
- **processing** só conhece os modelos; não faz I/O.
- **ingestion** é o único lugar que acessa a rede.
- **dashboard.py** é o único lugar que liga as camadas (`build_service`).

## Fluxo de dados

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

## Decisões de design

| Decisão | Motivo |
|---|---|
| Repositórios como ABCs | Testar o serviço com repositórios falsos, sem HTTP. |
| Pydantic v2 com `extra="ignore"` e `frozen=True` | A API acrescenta campos com o tempo; modelos imutáveis evitam efeitos colaterais. |
| Item inválido é ignorado com `warning` | Um registro malformado não derruba a lista inteira. |
| `404` vira lista vazia | A OpenF1 responde `404` quando a consulta não tem resultados. |
| Retry com backoff (429/5xx) | Limites de requisição da API não são documentados. |
| `@st.cache_data(ttl=3600)` e `@st.cache_resource` | Evita repetir chamadas a cada interação na UI. |
| Erros viram `OpenF1Error` com mensagem genérica | A UI mostra a mensagem sem expor detalhes internos. |
| Logging `chave=valor` | Logs fáceis de filtrar (`endpoint`, `params`, `status`, `duration_ms`). |

## Regras do ranking

- Voltas descartadas: `lap_duration` nulo ou ≤ 0 e voltas de saída do pit
  (`is_pit_out_lap`).
- Junção: piloto por `(session_key, driver_number)`; sessão por `session_key`.
- Ordenação: `lap_duration` crescente; empate desfeito por `date_start`.
- Piloto sem cadastro na sessão aparece como `#<driver_number>`.
