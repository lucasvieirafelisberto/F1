# Setor Roxo (v2) — Plano de Implementação

## Context

O dashboard atual (v1, ver [`plan.md`](plan.md)) responde a uma pergunta só: as 5 voltas mais rápidas de um circuito. Ele busca tudo na OpenF1 a cada acesso e usa o visual padrão do Streamlit: emoji no título, `st.dataframe` cru e barras horizontais que começam no zero (todas as barras ficam iguais e o gráfico não diz nada).

A v2 transforma o projeto num **produto de análise de dados de corrida**, em duas frentes:

1. **Engenharia de dados:** pipeline próprio com camadas **Bronze → Silver**, **quarentena** para o que falha na validação, **regras de qualidade** e **ingestão agendada** no GitHub Actions. O dashboard passa a ler os dados tratados, e não mais a API ao vivo.
2. **Produto:** app Streamlit com a marca **Setor Roxo** e **identidade visual própria**, inspirada na linguagem das transmissões de corrida (torre de cronometragem, cores de setor, cores das equipes), com **tema claro e escuro**, **layout responsivo**, páginas interativas e um link **"Fork no GitHub"** para o repositório.

O projeto segue à risca o [`SKILL.md`](SKILL.md): Poetry, Ruff, pytest com cobertura ≥ 50%, type hints, docstrings Google, injeção de dependência, MkDocs e nenhuma URL fixa no código.

### Cuidados com a marca

- O projeto é **análise independente de dados públicos**. Ele **não usa** o logo da Fórmula 1, as fontes oficiais da categoria, o "F1" estilizado, elementos gráficos que reproduzam a identidade oficial, o vermelho oficial como cor principal da marca nem imagens oficiais sem autorização.
- "F1" e "Fórmula 1" aparecem só **de forma descritiva** em textos, documentação e apresentação ("análise de dados da F1"), nunca no nome ou no logotipo da marca.
- As cores das equipes vêm do campo `team_colour` da própria OpenF1 e são usadas só para identificar dados (barras, linhas, faixas), nunca como identidade do app.
- O rodapé de todas as páginas traz o aviso: *"Projeto independente, sem vínculo com a Formula 1, a FIA ou as equipes. Dados: OpenF1 (openf1.org)."*

---

## Marca: Setor Roxo

### Identidade

| Item | Definição |
|---|---|
| **Nome** | SETOR ROXO (em textos corridos: Setor Roxo) |
| **Subtítulo** | RACE DATA ANALYTICS |
| **Slogan** | Além dos tempos, os dados revelam a corrida. |
| **Posicionamento** | MOTORSPORT · DATA ENGINEERING · ANALYTICS |
| **Descrição curta** | Plataforma independente de análise de dados da Fórmula 1. |
| **Descrição** | Plataforma independente de análise de dados e desempenho de corridas, com foco na Fórmula 1. O projeto transforma dados públicos em informações visuais e analíticas sobre pilotos, equipes, voltas, setores, estratégias e desempenho nas corridas. |
| **Repositório GitHub** | `setor-roxo` |
| **Descrição do repositório** | Plataforma independente de análise de dados e desempenho da Fórmula 1, utilizando Python, Streamlit e dados públicos da OpenF1. |
| **Aviso de independência** | Projeto independente, sem vínculo com a Formula 1, a FIA ou as equipes. Dados: OpenF1 (openf1.org). |

### Conceito

O nome faz referência ao **setor roxo** dos sistemas de cronometragem do automobilismo: o melhor tempo absoluto registrado num setor durante uma sessão. A marca une automobilismo, tecnologia, engenharia de dados e análise de desempenho, com uma identidade **moderna, tecnológica, sofisticada e profissional**, inspirada em cronometragem, telemetria e análise de performance.

### Logotipo (original)

- **Wordmark:** `SETOR ROXO` em Barlow Condensed 700, caixa alta, com espaçamento levemente aberto. Abaixo, `RACE DATA ANALYTICS` em Barlow Condensed 500, menor e em `muted`.
- **Símbolo:** três barras inclinadas lado a lado, representando os três setores de uma volta. As duas primeiras em `muted` e a terceira em roxo `#A855F7`: "o setor roxo". Funciona sozinho como favicon.
- Arquivos em `src/f1/ui/assets/`: `logo.svg` (símbolo + wordmark), `logo-icon.svg` (só o símbolo) e as versões para fundo claro e escuro. SVG feito à mão no projeto, sem imagem de terceiros.
- Nenhum elemento do logotipo lembra o logo oficial da categoria (sem "F1", sem faixas de velocidade horizontais no estilo oficial, sem vermelho).

### Onde a marca aparece no site

| Local | O que mostra | Como |
|---|---|---|
| Aba do navegador | `Setor Roxo · Race Data Analytics` + favicon com o símbolo | `st.set_page_config(page_title=..., page_icon=logo-icon.svg)` |
| Topo da sidebar | Logotipo completo (versão clara ou escura conforme o tema), link para a página inicial | `st.logo(...)` |
| Cabeçalho das páginas | Posicionamento `MOTORSPORT · DATA ENGINEERING · ANALYTICS` em letras pequenas acima do título do GP, e o botão **Fork no GitHub** à direita | `ui/components.header()` |
| Página inicial (Início) | Abertura com o logotipo, o slogan *"Além dos tempos, os dados revelam a corrida."* e o status da temporada | `pages/inicio.py` |
| Página **Sobre** | Descrição, conceito do nome, o que o projeto contempla, tecnologias, arquitetura resumida, aviso de independência e links (GitHub, documentação, OpenF1) | `pages/sobre.py` |
| Rodapé de todas as páginas | `SETOR ROXO · Race Data Analytics`, aviso de independência, fonte dos dados e horário da última ingestão | `ui/components.footer()` |
| GitHub | Nome `setor-roxo`, descrição do repositório, *topics* (`motorsport`, `data-engineering`, `streamlit`, `openf1`, `python`) e o link do app publicado no campo *Website* | Configuração manual no GitHub |
| README e MkDocs | Logotipo, slogan, descrição e aviso de independência | `README.md`, `mkdocs.yml` (`site_name`, `site_description`, `theme.logo`, `theme.favicon`) |

Os textos da marca ficam num só lugar, `src/f1/ui/brand.py` (constantes `NAME`, `SUBTITLE`, `SLOGAN`, `POSITIONING`, `DESCRIPTION`, `DISCLAIMER`), e todas as telas leem dali.

---

## Diferenciais do projeto

O que este projeto faz e um dashboard comum de F1 não faz:

| Diferencial | O que é | Por que é interessante |
|---|---|---|
| **Home da temporada** | A página de entrada mostra a temporada inteira: líder ou campeão, destaques dos pilotos (vitórias, poles, pódios, regularidade, duelo entre companheiros de equipe), batalha pelo título, números da temporada e o calendário | Quem chega entende a temporada em segundos e escolhe o que explorar. A última corrida vira um card, não a página toda |
| **Replay pela torre** | Um slider de volta (1 → N) atualiza a torre de cronometragem com a ordem, a diferença para o líder e o pneu de cada piloto **naquela volta** | O usuário "assiste" à corrida mexendo num controle, em vez de ler uma tabela final |
| **Mapa de domínio do traçado** | O circuito é desenhado com as coordenadas reais dos carros (`location`) e dividido em mini-setores. Cada trecho é pintado com a cor da equipe do piloto mais rápido ali, comparando a volta mais rápida de cada um | Mostra *onde* cada carro é forte (retas x curvas). Não depende de imagem oficial de circuito |
| **Duelo** | O usuário escolhe dois pilotos e vê o delta volta a volta, os setores lado a lado (roxo/verde/amarelo) e os stints de pneu | Interação direta: é a página que o usuário mais vai mexer |
| **Transparência dos dados** | Página que mostra o pipeline: quantos registros entraram no Bronze, quantos viraram Silver, quantos foram para a quarentena e por qual regra, e quando foi a última ingestão | Mostra a engenharia de dados no próprio produto |
| **Ritmo limpo** | Ritmo de corrida sem voltas de pit, safety car ou bandeira vermelha (cruzando `laps`, `pit` e `race_control`) | Uma análise que exige tratamento de dados, não só exibição |

---

## Estrutura de Arquivos

Arquivos novos (★) e alterados (✎). O restante da v1 continua como está.

```text
.streamlit/
└── config.toml                 ★ tema claro/escuro, fontes, toolbar mínima

src/f1/
├── ingestion/
│   ├── http_client.py          ✎ aceita filtros com operadores (date>=, lap_number<=)
│   ├── openf1_client.py        ✎ novos endpoints (session_result, starting_grid,
│   │                              position, intervals, stints, pit, race_control,
│   │                              location, championship_*, overtakes, weather)
│   └── runner.py               ★ ingestão: API → Bronze (CLI `task ingest`)
├── lake/                       ★ camada de dados
│   ├── __init__.py
│   ├── paths.py                ★ layout do lake (bronze/silver/quarantine/_meta)
│   ├── bronze.py               ★ grava e lê o JSON bruto (gzip) + manifesto
│   ├── silver.py               ★ Bronze → modelos → Parquet tipado
│   ├── quarantine.py           ★ grava registros rejeitados + motivo
│   ├── quality.py              ★ regras de qualidade (funções puras)
│   └── sources.py              ★ LocalSource / RemoteSource (de onde o app lê)
├── domain/
│   ├── models.py               ✎ + SessionResult, GridPosition, Position, Interval,
│   │                              Stint, PitStop, RaceControl, Location,
│   │                              ChampionshipDriver/Team, Overtake, Weather
│   ├── repositories.py         ✎ + ABCs dos novos dados
│   └── services.py             ✎ dividido por assunto (abaixo)
├── analytics/                  ★ lógica pura, sem I/O
│   ├── __init__.py
│   ├── race.py                 ★ resultado, pódio, destaques, posições ganhas, abandonos
│   ├── replay.py               ★ estado da torre em cada volta
│   ├── pace.py                 ★ ritmo limpo, degradação por stint
│   ├── sectors.py              ★ cores de setor (roxo/verde/amarelo)
│   ├── duel.py                 ★ delta entre dois pilotos
│   ├── track.py                ★ mini-setores e domínio do traçado
│   ├── season.py               ★ classificação e evolução do campeonato
│   └── highlights.py           ★ destaques e números da temporada (home)
├── processing/
│   └── lap_processor.py        ✎ mantido (Top N continua na página Voltas)
├── repositories/               ★ implementações que leem o lake
│   ├── __init__.py
│   └── parquet_repos.py        ★ implementam as ABCs lendo a Silver
├── ui/                         ★ camada visual (fina, sem regra de negócio)
│   ├── __init__.py
│   ├── brand.py                ★ textos da marca (nome, slogan, aviso de independência)
│   ├── assets/                 ★ logo.svg, logo-icon.svg (versões clara e escura)
│   ├── theme.py                ★ tokens de cor/tipo para claro e escuro
│   ├── styles.css              ★ CSS próprio (usa variáveis do theme.py)
│   ├── filters.py              ★ filtros globais da sidebar (estado + URL)
│   ├── components.py           ★ torre, cards de pódio, stat tiles, chip de pneu,
│   │                              cabeçalho com "Fork no GitHub", rodapé
│   └── charts.py               ★ template Plotly + fábricas de gráfico
├── pages/                      ★ uma página por arquivo (st.navigation)
│   ├── inicio.py               (home: visão geral da temporada)
│   ├── ultima_corrida.py
│   ├── replay.py
│   ├── duelo.py
│   ├── tracado.py
│   ├── estrategia.py
│   ├── temporada.py
│   ├── voltas.py               (Top N da v1, redesenhado)
│   ├── dados.py                (transparência do pipeline)
│   └── sobre.py                (a marca, o projeto e o aviso de independência)
├── utils/config.py             ✎ + DATA_SOURCE, DATA_DIR, DATA_BASE_URL, REPO_URL
└── app.py                      ★ composition root + st.navigation (substitui dashboard.py)

tests/
├── fixtures/                   ✎ + JSON reduzidos dos novos endpoints
├── unit/
│   ├── test_quality.py         ★
│   ├── test_bronze.py          ★ (usa tmp_path)
│   ├── test_silver.py          ★ (usa tmp_path)
│   ├── test_quarantine.py      ★
│   ├── analytics/test_*.py     ★ um arquivo por módulo de analytics/
│   ├── test_theme.py           ★ contraste mínimo dos tokens nos dois temas
│   └── test_components.py      ★ HTML gerado (escape de texto, cores)
└── integration/
    ├── test_ingestion_runner.py ★ API simulada → Bronze → Silver em tmp_path
    ├── test_parquet_repos.py    ★
    └── test_app_pages.py        ★ AppTest de cada página com um lake de fixture

.github/workflows/
├── ci.yml                      ✎ (sem mudança de jobs; cobre os módulos novos)
└── ingest.yml                  ★ ingestão agendada → branch `data`

docs/
├── arquitetura.md              ✎ camadas do lake + diagrama novo
├── dados/pipeline.md           ★ Bronze, Silver, quarentena, regras de qualidade
├── dados/catalogo.md           ★ tabelas da Silver, colunas e origem
├── uso/exemplos.md             ✎ páginas do app e uso do lake no Python
└── referencia/f1.md            (sem mudança: `::: f1` pega os módulos novos)
```

> **Por que `analytics/` em vez de crescer `processing/`:** a v1 tem uma única função de processamento. A v2 tem sete assuntos de análise. Separar por assunto segue o SKILL §6.2 ("separe por responsabilidade"). O `lap_processor.py` fica onde está para não quebrar a v1.

---

## Arquivos Críticos a Modificar

- `pyproject.toml`: novas dependências (tabela abaixo), tasks `ingest` e `app`, e `[tool.coverage.run] omit` **apenas** para `src/f1/pages/*` se a cobertura delas pelo AppTest não for viável (com comentário justificando, SKILL §7.2).
- `src/f1/dashboard.py`: vira `src/f1/app.py`. O comando passa a ser `poetry run streamlit run src/f1/app.py`.
- `src/f1/utils/config.py`: novas variáveis, todas lidas do ambiente.
- `.env.example`: `DATA_SOURCE`, `DATA_DIR`, `DATA_BASE_URL`, `REPO_URL`.
- `.gitignore`: `data/` (o lake local não vai para a `main`).
- `README.md` e `docs/`: marca Setor Roxo (logotipo, slogan, descrição, aviso de independência), prints das páginas, como rodar a ingestão.
- `mkdocs.yml`: `site_name: Setor Roxo`, `site_description` com a descrição curta, `theme.logo`/`theme.favicon` com o símbolo e `repo_url` para o novo repositório.
- `pyproject.toml` `[project].description`: descrição do repositório. O **pacote Python continua `f1`** (ver decisões em aberto).
- `.project/SKILL.md` §6: incluir `lake/`, `analytics/`, `repositories/`, `ui/` e `pages/` na estrutura-alvo.

---

## Dependências

| Grupo | Pacote | Motivo |
|---|---|---|
| produção | `pyarrow` | Ler e gravar Parquet na Silver (o `pandas` já está no projeto) |
| produção | `plotly` | Gráficos interativos com hover, zoom e template próprio. Necessário para o mapa do traçado |
| dev | — | Nada novo: as regras de qualidade usam Pydantic + funções puras |

```bash
poetry add pyarrow plotly
```

Descartados de propósito: `polars`/`duckdb` (o volume cabe em pandas), `streamlit-extras`/`streamlit-option-menu` (o `st.navigation` nativo resolve), Great Expectations/Pandera (as regras são poucas e simples) e qualquer biblioteca de componentes de terceiros.

---

## Identidade Visual

### Princípios

1. **Cor só onde carrega informação:** cor da equipe, cor do setor e cor do pneu. Todo o resto é neutro (grafite no escuro, papel no claro).
2. **Números primeiro:** tempos em fonte monoespaçada com algarismos tabulares, sempre alinhados à direita.
3. **Nada de emoji** em títulos, rótulos ou menus. Ícones, quando houver, são os Material Symbols nativos do Streamlit (`:material/flag:`).
4. **Densidade de transmissão:** linhas compactas, rótulos curtos em caixa alta (`VOLTA MAIS RÁPIDA`), siglas dos pilotos (VER, NOR).
5. **Gráfico só se responde a uma pergunta.** Barras de tempo de volta **nunca** começam no zero: mostram a diferença para a mais rápida (`+0.231 s`).

### Tipografia (Google Fonts, licença livre)

| Uso | Fonte | Observação |
|---|---|---|
| Títulos e rótulos | **Barlow Condensed** (600/700) | Condensada, lembra grafismo de transmissão sem ser a fonte oficial |
| Texto | **Inter** (400/500) | Legível em tela pequena |
| Tempos e números | **JetBrains Mono** (500) | Algarismos tabulares |

Configuradas em `.streamlit/config.toml` (`font`, `headingFont`, `codeFont`, `fontFaces`).

### Cores

Tokens definidos em `ui/theme.py`, com um valor para cada tema:

| Token | Escuro | Claro | Uso |
|---|---|---|---|
| `bg` | `#0E1014` | `#F6F7F9` | Fundo da página |
| `surface` | `#161A20` | `#FFFFFF` | Cards, torre |
| `border` | `#262B33` | `#E2E5EA` | Divisórias |
| `text` | `#E8EAED` | `#14171C` | Texto principal |
| `muted` | `#8A93A0` | `#5B6470` | Rótulos, legendas |
| `accent` | `#A855F7` | `#7E22CE` | Cor principal de destaque da marca e foco de widgets |
| `sector-purple` | `#A855F7` | `#7E22CE` | Melhor setor absoluto da sessão |
| `sector-green` | `#22C55E` | `#15803D` | Melhor setor pessoal do piloto |
| `sector-yellow` | `#EAB308` | `#A16207` | Melhoria ou referência intermediária |
| `tyre-soft/medium/hard/inter/wet` | vermelho / amarelo / branco-cinza / verde / azul | ajustados para contraste no claro | Chip de pneu e stints |

- Os valores do tema escuro (`#0E1014`, `#161A20`, `#A855F7`) são os da marca. O tema claro usa `#7E22CE` nos textos e destaques para manter contraste no fundo branco; no logotipo o roxo é sempre `#A855F7`.
- O vermelho fica **reservado para os pneus macios e para os alertas** (abandono, bandeira vermelha). Não é cor de marca.
- Cor de equipe vem do `team_colour`. Se ela tiver contraste ruim com o fundo (por exemplo, uma equipe de cor branca no tema claro), `ui/theme.py` escurece ou clareia o tom só para aquele tema. `test_theme.py` garante contraste mínimo de 3:1 contra `surface`.

### Tema claro e escuro

- O `config.toml` define `[theme.light]` e `[theme.dark]` (suportados no Streamlit 1.69). Por padrão o app **segue o tema do sistema**, e o usuário troca pelo menu do Streamlit.
- O CSS próprio lê o tema ativo com `st.context.theme.type` e injeta os tokens certos como variáveis CSS (`--sr-bg`, `--sr-text`...), então os componentes próprios e os nativos sempre combinam.
- O template Plotly é gerado a partir dos mesmos tokens (fundo transparente, grade em `border`, texto em `muted`).

### Componentes (`ui/components.py`)

| Componente | Descrição |
|---|---|
| `header(meeting)` | Posicionamento da marca em letras pequenas, nome do GP, circuito · país, data e rodada (`Rodada 23 de 24`), com o link **Fork no GitHub** à direita |
| `timing_tower(rows)` | Lista vertical: posição, faixa de 4 px na cor da equipe, sigla, nome (escondido no celular), diferença para o líder, chip do pneu |
| `podium(results)` | Três cards (2º, 1º, 3º; o 1º mais alto), com a borda superior na cor da equipe |
| `stat_tile(label, value, caption)` | Rótulo em caixa alta, valor grande em mono, legenda curta |
| `tyre_chip(compound, age)` | Círculo com a inicial do composto (S/M/H/I/W) e a idade do pneu |
| `sector_cell(time, status)` | Tempo de setor com a cor roxo/verde/amarelo |
| `highlight_card(title, driver, value, detail)` | Card de destaque da home: rótulo, piloto (sigla, nome, faixa da equipe), número grande e uma linha de contexto |
| `mini_standings(rows, n)` | Classificação resumida (top N) com pontos e diferença para o líder |
| `calendar_strip(meetings)` | Faixa do calendário com as rodadas: concluída (vencedor), próxima (destacada em roxo) e futuras |
| `page_card(title, text, page)` | Card "Explorar" que leva a outra página (`st.page_link`) |
| `footer()` | `SETOR ROXO · Race Data Analytics`, aviso de independência, fonte dos dados e horário da última ingestão |

Todo texto vindo da API passa por `html.escape` antes de entrar no HTML (`test_components.py` cobre isso).

### Link "Fork no GitHub"

- Botão no cabeçalho de todas as páginas (link estilizado com o ícone do GitHub em SVG inline, ou `st.link_button`), abrindo `REPO_URL` em nova aba.
- `REPO_URL` vem do `.env` (SKILL §3.5). Valor no `.env.example`: `https://github.com/lucasvieirafelisberto/setor-roxo` (depois da renomeação do repositório no passo 0).
- O menu do Streamlit fica com `toolbarMode = "minimal"`, para que o único link do GitHub visível seja o nosso.

### Responsivo

- Abaixo de 640 px o Streamlit empilha `st.columns` sozinho. Os componentes próprios seguem a mesma regra com `@media (max-width: 640px)` no `styles.css`.
- No celular: a torre mostra só a sigla (sem o nome), o pódio vira uma coluna, os stat tiles ficam 2 por linha e os gráficos ocupam a largura toda, com altura menor.
- Nenhuma tabela larga: as tabelas grandes (Temporada) usam `st.dataframe` com `column_config` e rolagem horizontal **dentro** do componente, nunca na página.
- Verificação manual em 375 px, 768 px e 1440 px, nos dois temas (ver [Verificação](#verificação)).

---

## Páginas

Navegação com `st.navigation` em grupos. Ícones da navegação com Material Symbols (sem emoji).

| Grupo | Página | Conteúdo | Interação |
|---|---|---|---|
| — | **Início** (inicial) | Visão geral da temporada (detalhada em [Página inicial](#página-inicial-início)) | Seletor de temporada, cards que levam às outras páginas |
| Corrida | **Última corrida** | Cabeçalho, pódio (piloto, equipe, nacionalidade, tempo do vencedor e diferença dos demais), destaques (volta mais rápida, mais posições ganhas, abandonos, pit stop mais rápido), torre final | Clicar num piloto abre o Duelo com ele pré-selecionado |
| Corrida | **Replay** | Torre de cronometragem na volta N + gráfico de posições volta a volta (linhas nas cores das equipes) com marcadores de pit e safety car | Slider de volta, botão play/pausa (avança com `st.fragment(run_every=...)`), destaque de um piloto |
| Corrida | **Estratégia** | Stints de pneu por piloto (barras horizontais por composto), duração dos pit stops, ritmo limpo por stint (degradação) | Filtro por equipe, alternar entre "por volta" e "por stint" |
| Análise | **Duelo** | Delta volta a volta entre dois pilotos, setores lado a lado com cores, comparação dos stints | Dois seletores de piloto, escolha da sessão (corrida/quali) |
| Análise | **Traçado** | Mapa de domínio do traçado por mini-setores; alternativa: velocidade ao longo da volta mais rápida | Escolher 2 a 4 pilotos; número de mini-setores |
| Análise | **Voltas** | Top N da v1, redesenhado: frase-resumo ("Volta mais rápida: 1:27.335, de VER, Red Bull Racing, corrida, volta 36"), gráfico de pontos com o tempo e a diferença para a mais rápida em cada ponto (eixo começando perto da mais rápida, nunca no zero), setores coloridos e tabela detalhada | Tipos de sessão (Corrida, Sprint, Classificação, Treino), N, chave **"Uma volta por piloto"** (só a melhor de cada um), GP padrão = o mais recente |
| Temporada | **Temporada** | Frase-resumo ("ANT soma 442 pontos; 6 pilotos diferentes venceram as 23 corridas"), KPIs (corridas, sprints, vencedores diferentes, pontos do líder), classificação de pilotos e equipes (`championship_*`) somando corridas e sprints, evolução de pontos rodada a rodada, tabela de vencedores por corrida | Alternar pilotos/equipes, chave "Mostrar pilotos sem pontos", **clicar numa corrida da tabela** (`st.dataframe` com `on_select`) abre os detalhes dela logo abaixo |
| Projeto | **Dados** | Painel do pipeline: métricas gerais (arquivos no Bronze, registros processados, registros rejeitados), **estado das camadas** (Bronze/Silver/quarentena: disponível, nº de arquivos, nº de tabelas, tamanho, caminho), id e horário da última execução, regras que mais rejeitam, amostra da quarentena, catálogo das tabelas e versão do app | Botão **Recarregar dados** (limpa o cache), filtro por endpoint e por regra |
| Projeto | **Sobre** | Logotipo, slogan, descrição, conceito do nome, o que o projeto contempla (engenharia de dados, Bronze/Silver, qualidade, ingestão agendada, análises, Streamlit, OpenF1), tecnologias, diagrama resumido da arquitetura e aviso de independência | Links para GitHub, documentação e OpenF1 |

### Página inicial (Início)

A home **não é a última corrida**: é o retrato da temporada atual. Blocos, de cima para baixo:

| # | Bloco | Conteúdo | Fonte (analytics) |
|---|---|---|---|
| 1 | **Abertura** | Logotipo, slogan, seletor de temporada (padrão: a atual) e status: `Rodada 18 de 24 · próxima: GP de São Paulo em 5 dias` durante a temporada, ou `Temporada 2026 encerrada · Campeão: <piloto>` depois da última corrida | `season.py` |
| 2 | **Líder / campeão** | Card grande do piloto líder (ou campeão): pontos, vitórias, pódios, diferença para o 2º e um mini-gráfico (sparkline) da evolução dos pontos | `season.py` |
| 3 | **Batalha pelo título** | Pontos acumulados rodada a rodada dos 5 primeiros (linhas nas cores das equipes) + `mini_standings` de pilotos e de equipes lado a lado | `season.py` |
| 4 | **Destaques dos pilotos** | Grade de `highlight_card`: mais vitórias · mais poles · mais pódios · mais voltas mais rápidas · mais posições ganhas na temporada · mais regular (mais corridas nos pontos e menor variação de posição) · maior sequência pontuando · mais pontos nos últimos 5 GPs ("em alta") | `highlights.py` |
| 5 | **Duelo de companheiros** | Para cada equipe, quem está na frente contra o companheiro: placar em classificação e em corrida (ex.: `NOR 14 × 9 PIA`) | `highlights.py` |
| 6 | **Números da temporada** | Stat tiles: corridas, sprints, vencedores diferentes, líderes diferentes, pole positions convertidas em vitória, abandonos, safety cars (`race_control`), ultrapassagens (`overtakes`, se disponível) | `highlights.py` |
| 7 | **Última corrida** | Card compacto: GP, vencedor, pódio em uma linha e volta mais rápida, com link para a página Última corrida | `race.py` |
| 8 | **Calendário** | `calendar_strip` com todas as rodadas: vencedor nas concluídas, a próxima destacada e as futuras com data | `season.py` |
| 9 | **Explorar** | `page_card` para Replay, Duelo, Estratégia e Traçado, cada um com uma frase sobre o que dá para fazer ali | — |

Regras da home:

- **Entressafra:** se a temporada do ano ainda não tem corrida, a home mostra a anterior com o aviso `Temporada 2027 começa em <data>. Mostrando 2026.`
- Poles saem do resultado da sessão de classificação (posição 1). Sprints contam pontos e entram nos totais, mas "vitórias" conta só corridas principais (os cards deixam isso explícito).
- No celular, os blocos 2 e 3 ficam empilhados e a grade de destaques fica com 2 cards por linha.

### Filtros globais

- Sidebar com **Temporada**, **Grande Prêmio** (padrão: o mais recente), **Tipo de sessão** e um grupo recolhível **Equipe e piloto**, mais o botão **Limpar filtros**.
- Os filtros persistem entre páginas (`st.session_state`) e vão para a URL (`?season=2026&gp=abu-dhabi`), para o link poder ser compartilhado.
- Cada página mostra **só os filtros que usa**. Em vez de deixar um filtro visível com a explicação "não se aplica a esta página", ele não aparece.

### Acabamento da interface

- **Tudo em português**, inclusive os textos dos widgets ("Escolha um GP", nunca "Choose an option") e os nomes dos GPs ("GP da Austrália", "GP de São Paulo"), com um mapa de tradução em `ui/brand.py` e o nome original como alternativa.
- **Números e datas no padrão brasileiro:** `2.613` registros, `1,672 s`, `23/12/2026 16:32`. Horários exibidos no fuso de Brasília (`America/Sao_Paulo`), guardados em UTC no lake.
- **Nacionalidade do piloto:** código de três letras (`NED`, `GBR`) ao lado do nome, sem bandeira em emoji (o Windows não renderiza bandeiras em emoji). Bandeiras em SVG só se houver fonte com licença livre, decidido na implementação.
- **Sidebar:** abaixo dos filtros, `Dados: OpenF1 · atualizado em <data> (Brasília)`.
- Identificadores técnicos (como o id da execução) aparecem em fonte pequena e monoespaçada, nunca como número grande.

---

## Passos de Implementação

Cada passo termina com `ruff check`, `ruff format --check`, `pytest` e, quando mexer em docs, `mkdocs build --strict` passando (SKILL §7.3), e vira um commit próprio na `dev`.

### 0. Decisões e fundação

1. Decisões fechadas em 23/12/2026, todas conforme a recomendação (ver [Decisões](#decisões) e o [`progresso.md`](progresso.md)).
2. **Renomear o repositório** no GitHub de `F1` para `setor-roxo` (Settings → General → Repository name). O GitHub redireciona o endereço antigo. Depois: `git remote set-url origin https://github.com/lucasvieirafelisberto/setor-roxo.git`, atualizar a descrição, os *topics* e o campo *Website*. A pasta local pode continuar `F1`.
3. `poetry add pyarrow plotly`.
4. Novas variáveis em `config.py` e `.env.example`: `DATA_SOURCE` (`local` | `remote`), `DATA_DIR` (padrão `data`), `DATA_BASE_URL`, `REPO_URL`. Validação no `load_settings` com o mesmo padrão da v1.
5. Adicionar `data/` ao `.gitignore`.
6. Aplicar a marca no que já existe: `README.md`, `mkdocs.yml`, `docs/index.md` e `[project].description`.

### 1. Ingestão ampliada

- `HttpClient.get_json` aceita filtros com operador (`{"date>=": "...", "lap_number<=": 10}`) montando a query string à mão, como o `docs/api-openf1.md` §9 mostra.
- Novos modelos Pydantic (`extra="ignore"`, `frozen=True`) e repositórios OpenF1 para cada endpoint da tabela de [Observações da API](#observações-da-api).
- `location` é baixado **só para a volta mais rápida de cada piloto** na corrida e na classificação, usando a janela `date_start` → `date_start + lap_duration` da volta. Baixar a sessão inteira geraria milhões de linhas.

### 2. Camada Bronze

- `lake/paths.py` define o layout:

  ```text
  data/
  ├── bronze/<endpoint>/year=<YYYY>/meeting=<key>/session=<key>.json.gz
  ├── silver/<tabela>/year=<YYYY>/part-<meeting>.parquet
  ├── quarantine/<tabela>/year=<YYYY>/part-<meeting>.parquet
  └── _meta/ingestions.parquet      # uma linha por execução (início, fim, contagens, status)
  ```

- `bronze.py` grava a resposta **exatamente como chegou** (gzip), com um manifesto (`url`, parâmetros, horário, status HTTP, nº de registros, hash do conteúdo).
- A ingestão é **idempotente**: se o hash não mudou, não regrava. Sessões já concluídas há mais de 7 dias não são buscadas de novo (salvo `--force`).
- `runner.py` expõe `poetry run task ingest --year 2026 [--meeting <key>] [--force]`.

### 3. Camada Silver, qualidade e quarentena

- `silver.py` lê o Bronze, valida cada registro com o modelo Pydantic e aplica as regras de `quality.py`.
- Registro que passa → Silver (Parquet com tipos explícitos). Registro que falha → **quarentena**, com as colunas extras `_rule`, `_reason`, `_source_file` e `_ingested_at`. **Nada é descartado em silêncio** (hoje a v1 só loga e descarta).
- Regras iniciais (`quality.py`, funções puras `(registro, contexto) -> list[Violation]`):

  | Regra | Tabela | Falha quando |
  |---|---|---|
  | `schema` | todas | o modelo Pydantic não valida |
  | `lap_duration_positiva` | laps | `lap_duration` ≤ 0 |
  | `lap_duration_plausivel` | laps | volta > 3× a mediana da sessão (fora de bandeira vermelha) |
  | `setores_somam_volta` | laps | soma dos setores difere da volta em mais de 0,5 s |
  | `piloto_na_sessao` | laps, stints, pit | `driver_number` não existe em `drivers` da sessão |
  | `posicao_unica` | session_result | duas linhas com a mesma posição |
  | `stint_sem_sobreposicao` | stints | stints do mesmo piloto se sobrepõem em voltas |
  | `chave_duplicada` | todas | registro repetido pela chave natural |

- Regras de **conjunto** (ex.: `posicao_unica`) mandam para a quarentena todas as linhas envolvidas, não só uma.
- A Silver é reconstruível a partir do Bronze a qualquer momento (`task ingest --rebuild-silver`).

### 4. Leitura do lake pelo app

- `lake/sources.py`: `LocalSource(DATA_DIR)` lê do disco. `RemoteSource(DATA_BASE_URL)` baixa os Parquet da branch `data` (ver decisões) com cache em disco temporário.
- `repositories/parquet_repos.py` implementa as ABCs lendo da Silver. O `F1DashboardService` e os demais serviços **não mudam**: só o composition root troca os repos da OpenF1 pelos do lake. Esse é o ganho da injeção de dependência da v1.
- Os repos OpenF1 continuam existindo: são usados pela ingestão.

### 5. Analytics (lógica pura)

Um módulo por assunto em `analytics/`, todos sem I/O e com testes unitários:

- `race.py`: pódio, diferença para o vencedor, posições ganhas (`starting_grid` x `session_result`), abandonos, pit stop mais rápido.
- `replay.py`: para cada volta, ordem, diferença para o líder (`intervals`/`position`) e pneu atual (`stints`).
- `pace.py`: remove voltas de pit-in/pit-out, safety car e bandeira vermelha (`race_control`) e calcula o ritmo médio e a degradação por stint (regressão linear simples do tempo pela idade do pneu, com `statistics.linear_regression`).
- `sectors.py`: classifica cada setor em roxo/verde/amarelo.
- `duel.py`: delta acumulado volta a volta entre dois pilotos.
- `track.py`: divide a volta em N mini-setores pela distância percorrida (calculada das coordenadas x/y) e aponta o mais rápido de cada trecho.
- `season.py`: classificação e pontos acumulados por rodada (corridas + sprints), status da temporada (rodada atual, próxima corrida, campeão), calendário.
- `highlights.py`: destaques dos pilotos (vitórias, poles, pódios, voltas mais rápidas, posições ganhas, regularidade, sequência pontuando, forma nos últimos 5 GPs), duelo entre companheiros de equipe e números da temporada.

### 6. Identidade visual e componentes

1. Logotipo em SVG (`ui/assets/`) e textos da marca em `ui/brand.py`, conforme a seção [Marca](#marca-setor-roxo).
2. `.streamlit/config.toml` com `[theme.light]`, `[theme.dark]`, fontes e `toolbarMode = "minimal"`.
3. `ui/theme.py` (tokens + ajuste de contraste das cores de equipe), `ui/styles.css` e a injeção do CSS conforme `st.context.theme.type`.
4. `ui/components.py` e `ui/charts.py` conforme a seção [Identidade Visual](#identidade-visual).
5. Antes de aplicar no app, montar **uma página de protótipo** (Início) e validar o visual com o usuário nos dois temas e no celular.

### 7. Páginas

- `app.py` vira o composition root: carrega config, `st.set_page_config` com o nome e o favicon da marca, `st.logo`, monta source → repos → serviços, registra as páginas no `st.navigation`, desenha cabeçalho e rodapé.
- Ordem de entrega: **Início → Última corrida → Voltas (migração da v1) → Temporada → Sobre → Dados → Replay → Duelo → Estratégia → Traçado**. Cada página é um commit.
- Filtros globais e acabamento da interface (seções acima) entram junto com a primeira página, num módulo `ui/filters.py`.
- Páginas finas: só chamam serviços e componentes. `@st.cache_data` nas leituras do lake, com `ttl` alinhado à frequência da ingestão.
- Estados vazios e de erro com mensagem amigável (sessão sem dados, sprint sem resultado, etc.), sem emoji.

### 8. Ingestão agendada (`.github/workflows/ingest.yml`)

- Gatilhos: `schedule` (segunda e terça, 06:00 UTC, cobrindo GPs de domingo e o atraso da OpenF1) e `workflow_dispatch` com entrada `year`/`meeting`.
- Passos: checkout da `main` → checkout da branch `data` em `data/` → `poetry run task ingest --year <ano atual>` → commit e push na `data` **somente se algo mudou**.
- Autor dos commits: `github-actions[bot]`. A branch `data` não é a padrão, então **não altera a lista de contribuidores** do repositório.
- Permissão `contents: write` só nesse workflow. Falha na ingestão não apaga dados anteriores (escrita em pasta temporária e troca no fim).

### 9. Testes

- Tudo de `lake/`, `analytics/` e `ui/theme.py` com testes unitários. Bronze/Silver/quarentena usam `tmp_path` (SKILL §4.2).
- `test_ingestion_runner.py`: OpenF1 simulada → Bronze → Silver → quarentena, conferindo contagens e que um registro inválido de fixture caiu na regra certa.
- `test_app_pages.py`: `AppTest` de cada página com um lake de fixture em `tmp_path` (`DATA_SOURCE=local`), cobrindo caminho feliz, estado vazio e erro.
- Nenhum teste acessa a rede. Cobertura alvo bem acima de 50% (a v1 está em 100%; a meta é não cair abaixo de 90%).

### 10. Documentação

- `docs/dados/pipeline.md`: camadas, layout do lake, idempotência, quarentena e tabela de regras.
- `docs/dados/catalogo.md`: cada tabela da Silver com colunas, tipos e endpoint de origem.
- `docs/arquitetura.md`: diagrama novo (abaixo). `docs/uso/exemplos.md`: páginas do app e como ler a Silver no Python.
- README com logotipo, slogan, descrição, prints das páginas nos dois temas, link do app publicado e o aviso de independência.
- `docs/index.md` abre com a marca (nome, subtítulo, slogan, descrição) e a seção "O que o projeto contempla".

### 11. Publicação

- Streamlit Community Cloud apontando para `src/f1/app.py` na `main`, com `DATA_SOURCE=remote`, `DATA_BASE_URL` e `REPO_URL` em *Secrets*.
- Conferir, na hora de publicar, se o Community Cloud instala direto do `pyproject.toml`/`poetry.lock`. O SKILL proíbe `requirements.txt`; se for indispensável para a plataforma, a decisão volta para o usuário antes.

---

## Fluxo de Dados

```text
                 GitHub Actions (ingest.yml, agendado)
                               │
OpenF1 API ──► HttpClient ──► repos OpenF1 ──► runner.py
                                                 │
                                                 ▼
                                   BRONZE  (JSON bruto, gzip + manifesto)
                                                 │
                                   silver.py: Pydantic + quality.py
                                       │                     │
                                   passou                 falhou
                                       ▼                     ▼
                         SILVER (Parquet tipado)    QUARENTENA (+ regra e motivo)
                                       │                     │
                                       └──── branch `data` ──┘
                                                 │
                         LocalSource / RemoteSource
                                                 │
                                  repos Parquet (implementam as ABCs)
                                                 │
                                     serviços de domínio
                                                 │
                                        analytics/ (puro)
                                                 │
                              ui/components + ui/charts + pages/
                                                 │
                                   app Streamlit (claro/escuro, responsivo)
```

---

## Observações da API

| Endpoint | Usado em | Cuidado |
|---|---|---|
| `meetings`, `sessions` | tudo | Testes de pré-temporada aparecem como meeting ("Pre-Season Testing"). Separar em "Testes" e não contar como rodada |
| `drivers` | tudo | Varia por sessão (substitutos). Sempre juntar por `(session_key, driver_number)` |
| `laps` | Voltas, Duelo, Ritmo | `lap_duration` pode ser `null` |
| `session_result`, `starting_grid` | Última corrida, posições ganhas | Conferir o formato de abandonos (`dnf`/`dns`/`dsq`) nas fixtures antes de modelar |
| `position`, `intervals` | Replay | `intervals` só existe na corrida. Dados por tempo, não por volta: o `replay.py` alinha pelo `date_start` de cada volta |
| `stints`, `pit` | Estratégia, Replay | `pit_duration` está depreciado; usar os campos atuais documentados em `docs/api-openf1.md` |
| `race_control` | Ritmo limpo, marcadores do Replay | Bandeiras e safety car por intervalo de tempo |
| `location` | Traçado | Volume alto: baixar só a janela da volta mais rápida de cada piloto |
| `championship_drivers/teams` | Temporada | Em beta na OpenF1: se faltar dado, calcular pelos `session_result` como alternativa |
| `overtakes`, `weather` | Destaques, contexto | Opcionais; entram depois das páginas principais |

- Limite de requisições não documentado: a ingestão agendada usa o retry com backoff da v1 e faz as chamadas em sequência, com uma pausa curta entre elas.
- O app publicado **não chama a OpenF1**: só lê o lake. Isso elimina o risco de limite de requisições para o usuário final.

---

## Decisões

Todas fechadas em 23/12/2026 seguindo a coluna **Escolha**. O acompanhamento fica no [`progresso.md`](progresso.md).

| # | Decisão | Opções | Escolha |
|---|---|---|---|
| 1 | Nome do pacote Python | (a) manter `f1`; (b) renomear para `setor_roxo` | **(a)**: a marca fica na interface, no README e no GitHub; renomear o pacote mexe em todos os imports, testes e na referência do MkDocs sem ganho para o usuário |
| 2 | Onde fica o lake | (a) branch `data` no mesmo repo; (b) release do GitHub com um `.zip`; (c) bucket S3/GCS | **(a)**: grátis, versionado, não polui a `main` nem a lista de contribuidores |
| 3 | Hospedagem do app | Streamlit Community Cloud, Hugging Face Spaces, Render | **Streamlit Community Cloud** |
| 4 | Troca de tema | (a) seguir o sistema + menu nativo; (b) botão próprio na sidebar | **(a)**: um botão próprio só troca o CSS próprio, e os widgets nativos ficariam no outro tema |
| 5 | Página Traçado no MVP | entra agora / fica para depois | **Depois**: é a mais cara (volume de `location`) e não bloqueia as outras |
| 6 | Contador de acessos | (a) não ter; (b) contador próprio (precisa de um armazenamento externo, porque o Streamlit Cloud não guarda estado); (c) analytics de terceiros | **(a)** no MVP: não agrega análise e (b)/(c) trazem infraestrutura ou rastreamento de usuário |

---

## Verificação

```bash
poetry run ruff check .
poetry run ruff format --check .
poetry run pytest                              # cobertura ≥ 50% (meta ≥ 90%)
poetry run mkdocs build --strict
poetry run task ingest --year 2026             # ingestão real → data/ (manual, usa a rede)
poetry run streamlit run src/f1/app.py         # app lendo o lake local
```

Teste manual:

1. Rodar a ingestão de 2026 e conferir na página **Dados** as contagens de Bronze, Silver e quarentena. Abrir uma amostra da quarentena e confirmar que a regra e o motivo fazem sentido.
2. **Início**: conferir líder/campeão, pontos e vitórias contra a classificação oficial da temporada; conferir o status (rodada atual ou temporada encerrada) e que cada card de destaque leva ao piloto certo. Simular a entressafra com uma temporada sem corridas no lake de fixture.
3. **Última corrida**: comparar pódio, volta mais rápida e abandonos com `session_result?session_key=<corrida>` direto na API.
4. **Replay**: mover o slider até a última volta e conferir que a torre bate com o resultado final.
5. **Duelo** e **Voltas**: conferir um tempo de volta e os setores coloridos contra `laps?session_key=...&driver_number=...`; ligar "Uma volta por piloto" e conferir que nenhum piloto se repete.
6. **Filtros**: trocar a temporada numa página, ir para outra e conferir que o filtro continua; copiar a URL numa aba nova e conferir o mesmo estado; "Limpar filtros" volta ao padrão. Nenhum texto em inglês nos widgets e números no formato brasileiro.
7. Repetir as páginas nos temas **claro** e **escuro** e nas larguras **375 px**, **768 px** e **1440 px** (DevTools): sem rolagem horizontal na página, textos legíveis, cores de equipe com contraste.
8. Clicar em **Fork no GitHub** e confirmar que abre `REPO_URL` em nova aba.
9. Conferir o rodapé com a marca e o aviso de independência em todas as páginas.
10. Marca: aba do navegador com `Setor Roxo · Race Data Analytics` e o favicon, logotipo na sidebar nos dois temas, slogan na página inicial e página **Sobre** com todos os textos de `ui/brand.py`.
11. Conferir que nenhuma tela, documento ou arquivo de imagem usa logo, fonte ou imagem oficial da categoria, e que "F1" só aparece de forma descritiva.
