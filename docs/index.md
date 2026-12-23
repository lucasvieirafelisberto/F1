# F1 — Voltas mais rápidas por circuito

Dashboard [Streamlit](https://streamlit.io/) que mostra as **voltas mais rápidas** de cada
circuito (as 5 primeiras por padrão, quantidade configurável) e o piloto que fez cada uma, com dados históricos gratuitos da
[OpenF1 API](https://openf1.org/docs/) (a partir de 2023).

## Como funciona

1. Você escolhe o **ano** e o **circuito** (meeting) na barra lateral.
2. O sistema busca as sessões do fim de semana, ignorando as canceladas e as que não
   estão nos **tipos de sessão** escolhidos (`Practice`, `Qualifying`, `Race`).
3. Para cada sessão, busca todas as voltas e os pilotos (2 chamadas por sessão).
4. Descarta as voltas inválidas: sem tempo, com tempo ≤ 0 ou de saída do pit.
5. Ordena pelo tempo (desempate pelo horário de início da volta) e mostra o Top N
   numa tabela e num gráfico de barras com as cores das equipes.

## Começando

```bash
poetry install --with dev,docs
cp .env.example .env
poetry run streamlit run src/f1/dashboard.py
```

Veja os detalhes em [Instalação](instalacao.md), a organização do código em
[Arquitetura](arquitetura.md) e exemplos de uso em [Exemplos](uso/exemplos.md).
