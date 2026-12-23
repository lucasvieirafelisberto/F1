# Progresso — Setor Roxo (v2)

Acompanhamento da execução do [`plan-v2.md`](plan-v2.md). Atualizado ao final de cada sessão de trabalho.

**Legenda:** `[ ]` pendente · `[~]` em andamento · `[x]` concluído

**Próximo passo:** 0. Decisões e fundação

---

## Checklist

### Preparação (antes da v2)

- [x] CI no GitHub Actions (lint, testes, deploy da documentação na `main`)
- [x] pre-commit (Ruff, checagens de arquivos, `poetry check --lock`, pytest no push)
- [x] Plano da v2 (`plan-v2.md`) com marca, home, filtros e decisões

### Passos do plano

- [ ] **0. Decisões e fundação**
  - [x] Decisões fechadas (ver abaixo)
  - [ ] Renomear o repositório no GitHub para `setor-roxo` (**manual, pelo usuário**) e `git remote set-url`
  - [ ] `poetry add pyarrow plotly`
  - [ ] Novas variáveis em `config.py` e `.env.example` (`DATA_SOURCE`, `DATA_DIR`, `DATA_BASE_URL`, `REPO_URL`)
  - [ ] `data/` no `.gitignore`
  - [ ] Marca aplicada no README, `mkdocs.yml`, `docs/index.md` e `[project].description`
- [ ] **1. Ingestão ampliada** (filtros com operador, novos modelos e repositórios OpenF1, `location` só da volta mais rápida)
- [ ] **2. Camada Bronze** (`lake/paths.py`, `lake/bronze.py`, manifesto, idempotência, `task ingest`)
- [ ] **3. Silver, qualidade e quarentena** (`lake/silver.py`, `lake/quality.py`, `lake/quarantine.py`, `--rebuild-silver`)
- [ ] **4. Leitura do lake** (`lake/sources.py`, `repositories/parquet_repos.py`)
- [ ] **5. Analytics**
  - [ ] `race.py`
  - [ ] `season.py`
  - [ ] `highlights.py`
  - [ ] `sectors.py`
  - [ ] `replay.py`
  - [ ] `duel.py`
  - [ ] `pace.py`
  - [ ] `track.py`
- [ ] **6. Identidade visual e componentes**
  - [ ] Logotipo SVG (`ui/assets/`) e textos em `ui/brand.py`
  - [ ] `.streamlit/config.toml` (temas claro e escuro, fontes)
  - [ ] `ui/theme.py`, `ui/styles.css`, injeção do CSS
  - [ ] `ui/components.py`, `ui/charts.py`, `ui/filters.py`
  - [ ] Protótipo da home aprovado pelo usuário (dois temas + celular)
- [ ] **7. Páginas** (`app.py` + uma página por sessão)
  - [ ] `app.py` (composition root, `st.navigation`, cabeçalho, rodapé)
  - [ ] Início
  - [ ] Última corrida
  - [ ] Voltas (migração da v1; remover `dashboard.py`)
  - [ ] Temporada
  - [ ] Sobre
  - [ ] Dados
  - [ ] Replay
  - [ ] Duelo
  - [ ] Estratégia
  - [ ] Traçado
- [ ] **8. Ingestão agendada** (`.github/workflows/ingest.yml` → branch `data`)
- [ ] **9. Testes** (revisão final da cobertura; os testes de cada passo entram no próprio passo)
- [ ] **10. Documentação** (revisão final; `docs/dados/pipeline.md`, `docs/dados/catalogo.md`, README com prints)
- [ ] **11. Publicação** (Streamlit Community Cloud; cadastro **manual, pelo usuário**)

---

## Decisões tomadas

| # | Decisão | Escolha | Data |
|---|---|---|---|
| — | Nome do produto | **Setor Roxo** · Race Data Analytics | 23/12/2026 |
| 1 | Nome do pacote Python | Manter **`f1`** | 23/12/2026 |
| 2 | Onde fica o lake | Branch **`data`** no mesmo repositório | 23/12/2026 |
| 3 | Hospedagem do app | **Streamlit Community Cloud** | 23/12/2026 |
| 4 | Troca de tema | Seguir o sistema + menu nativo do Streamlit | 23/12/2026 |
| 5 | Página Traçado | Depois das outras páginas | 23/12/2026 |
| 6 | Contador de acessos | Não ter no MVP | 23/12/2026 |

---

## Notas para a próxima sessão

- O passo 0 depende de o usuário renomear o repositório no GitHub. Se ainda não tiver sido feito, seguir com os outros itens do passo 0 e usar `https://github.com/lucasvieirafelisberto/setor-roxo` no `.env.example` mesmo assim.

---

## Histórico

| Data | Sessão | Resultado |
|---|---|---|
| 23/12/2026 | Preparação | CI, pre-commit, plano da v2, decisões fechadas |
