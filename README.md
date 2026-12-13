# GunCode

![GunCode](docs/imagens/marca/guncode-wordmark-grok.png)

![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-0a0a0a?style=flat-square&labelColor=f2f2f2)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0a0a0a?style=flat-square&labelColor=f2f2f2)
![Sem dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-0a0a0a?style=flat-square&labelColor=f2f2f2)
![PT/EN](https://img.shields.io/badge/idioma-PT%20%2F%20EN-0a0a0a?style=flat-square&labelColor=f2f2f2)

**Dashboard HUD do setup OpenCode** — consola de leitura de quota, modelos, atividade e routing, em **PT/EN**, gerada como um único HTML autónomo (sem servidor, sem dependências).

**OpenCode setup HUD dashboard** — quota, models, activity and routing at a glance, in **PT/EN**, generated as a single self-contained HTML file (no server, no dependencies).

**Demo online / Live demo:** [gunfather.github.io/guncode/dashboard/index.html](https://gunfather.github.io/guncode/dashboard/index.html)

![Dashboard HUD do GunCode](docs/imagens/hero.jpg)

## Pré-visualização / Preview

<details>
<summary>Dashboard completo (PT / EN)</summary>

![Dashboard em português](docs/imagens/dashboard.jpg)

![Dashboard em inglês](docs/imagens/dashboard-en.jpg)

</details>

---

## O que mostra / What it shows

Um HUD de leitura do setup OpenCode: quota, consumo, modelos, atividade, routing e (quando os dados existem) o estado do próprio setup.

| Secção | Conteúdo |
|---|---|
| **Quota** | Janelas 5h / semana / mês, percentagens usadas, modo atual (normal, poupança, crítico, paragem), paralelismo e permissões Go, com os motivos da decisão. |
| **Consumo** | Tokens e pedidos por janela, custo do mês, séries históricas e repartição entre o plano principal e o Go. |
| **Modelos** | Modelos mais usados, por tokens e pedidos. |
| **Atividade** | Pedidos por dia (14 dias). |
| **Routing** | Decisões recentes de modo, com timestamp e motivos. |
| **Setup e vault** *(opcional)* | Notas, palavras, links quebrados, órfãos, skills, scripts, regras de memória, post-its, tokens do AGENTS, pastas e tags do vault. |
| **GPU** *(opcional)* | Segundos e chamadas ZeroGPU nas últimas 24h. |
| **Automações** *(opcional)* | Tarefas agendadas: agenda, execuções, falhas e estado. |
| **Saúde** *(opcional)* | Sistemas monitorizados (homeostase, lógica, recompensa, auditoria), registos e último evento. |

É **só de leitura**: observa e agrega, mas não altera a configuração, não define limites e não dispara alertas. O modo mostrado vem da lógica de quota do próprio setup.

## Como funciona / How it works

O GunCode não fala com o OpenCode diretamente: lê um JSON com o estado do setup e desenha o HUD a partir dele.

```
OpenCode (sessões, quota, modelos, vault…)
        │  agregador (ex.: dashboard_master.py numa tarefa agendada)
        ▼
dashboard_dados.json
        │  python scripts\dashboard_html.py --dados … --saida …
        ▼
dashboard/index.html (demo)  ·  dashboard/local.html (dados reais)
```

- O agregador que recolhe os dados vive fora deste repo; qualquer script que produza o esquema do `demo/dashboard_dados.json` serve. No setup original corre a cada 15 minutos.
- O painel de configuração no topo do HUD é onboarding estático (passos e botões de copiar) — não altera o setup nem deteta sessões.
- Não há exportação manual obrigatória: se já tiveres o JSON, basta apontar `--dados` para ele.

## Para que serve / What it is for

- **Antecipar limites:** ver quanto do plano já foi gasto em cada janela antes de bater no teto.
- **Perceber o consumo:** que modelos e rotas puxam os tokens, e quanto está a ir para o Go.
- **Entender o modo:** porque é que o setup mudou para poupança, crítico ou paragem, com os motivos à vista.
- **Vigiar o setup inteiro:** vault, GPU, automações e saúde dos sistemas no mesmo painel.
- **Mostrar sem expor:** o demo é anonimizado (modelos, rotas, datas e avisos removidos), por isso pode ser publicado como exemplo.

## GunCode e as alternativas / GunCode vs the alternatives

O GunCode não substitui as ferramentas de uso em tempo real: complementa-as.

- **Nativo do OpenCode** — `opencode stats` (CLI) resume sessões, custo e tokens por período (`--days`, `--models`, `--tools`, `--cost`, `--json`); no TUI, a barra lateral mostra os tokens do contexto e o custo da sessão atual.
- **Plugins em tempo real** — dashboards e statuslines por sessão (tokenomics, opencode-usage, TokenScope, token-monitor, token-counter…): detalhe ao vivo, por pedido, com cache e custo por modelo.
- **Analisadores de logs** — `ccusage`, `opencode-stats` (TUI) e afins leem a mesma base local para relatórios históricos.
- **GunCode** — visão de conjunto do setup: janelas 5h/semana/mês, modo de routing e motivos, permissões Go, vault/GPU/automações/saúde, num HTML estático PT/EN, sem dependências e sem sair da máquina.

Regra prática: **GunCode para o estado do setup; `opencode stats` ou um plugin para o detalhe em tempo real.**

GunCode does not replace real-time usage tools: it complements them.

- **OpenCode native** — `opencode stats` (CLI) summarises sessions, cost and tokens per period (`--days`, `--models`, `--tools`, `--cost`, `--json`); in the TUI, the sidebar shows the current context tokens and session cost.
- **Real-time plugins** — per-session dashboards and statuslines (tokenomics, opencode-usage, TokenScope, token-monitor, token-counter…): live, per-request detail with cache and per-model cost.
- **Log analysers** — `ccusage`, `opencode-stats` (TUI) and friends read the same local database for historical reports.
- **GunCode** — the whole setup at a glance: 5h/week/month windows, routing mode and reasons, Go permissions, vault/GPU/automations/health, as a static PT/EN HTML file, no dependencies and nothing leaving the machine.

Rule of thumb: **GunCode for the setup state; `opencode stats` or a plugin for real-time detail.**

## Início rápido / Quick start

```powershell
python scripts\dashboard_html.py
```

Abre `dashboard/index.html` no browser. Por omissão usa os dados do `demo/`.

O dashboard inclui no topo uma secção **Configuração do setup** com passos de onboarding e botões para copiar comandos/caminho da config e abrir a documentação.

Para abrir automaticamente:

```powershell
python scripts\dashboard_html.py --abrir
```

## Usar os teus dados / Use your own data

O gerador lê um JSON com as secções `quota`, `janelas`, `consumo_historico`, `modelos`, `atividade` e `decisoes`, e as secções opcionais `setup`, `gpu`, `automacoes` e `saude` (ver `demo/dashboard_dados.json`). O GunCode não recolhe os dados sozinho: o JSON tem de ser produzido por um agregador teu (ou pelo agregador de referência abaixo).

```powershell
python scripts\dashboard_html.py --dados caminho\dashboard_dados.json --saida dashboard\index.html
```

## Ler a base do OpenCode / Read the OpenCode database

O GunCode não recolhe dados. Inclui um agregador de referência (só stdlib, `sqlite3` + `json`) que lê a base local do OpenCode e escreve o JSON no esquema do HUD:

```powershell
python scripts\agregar_opencode.py --saida dados.json
python scripts\dashboard_html.py --dados dados.json --abrir
```

- Base por omissão: `%USERPROFILE%\.local\share\opencode\opencode.db` (ou `--db caminho` / variável `OPENCODE_DB`).
- Campos **core** (saem da base): `janelas`, `consumo_historico`, `modelos`, `atividade`. Campos **dependentes do setup**: `quota` e `decisoes` ficam neutros, porque as quotas/limites do provider não estão guardados localmente.
- `tokens` = input + output + reasoning (o cache é contabilizado à parte pelo provider) e `pedidos` = respostas do assistente.
- `--fator-go` escolhe o prefixo de provider tratado como Go (omissão: `opencode`).

## Gerar um demo anonimizado / Generate an anonymized demo

```powershell
python scripts\gerar_demo.py --origem caminho\dashboard_dados.json
```

O demo desloca datas, escala valores, remove caminhos e avisos do setup e substitui nomes reais de modelos e rotas por pseudónimos (`modelo-01`, `rota-01`, …).

## Estrutura / Structure

```
GunCode/
├─ scripts/
│  ├─ dashboard_html.py   # gerador do HUD (HTML+CSS+SVG inline)
│  ├─ agregar_opencode.py # agregador de referencia da base SQLite do OpenCode
│  └─ gerar_demo.py       # deriva um demo anonimizado dos dados reais
├─ tests/                 # testes pytest (31 testes)
├─ demo/dashboard_dados.json
├─ dashboard/
│  ├─ index.html          # saída gerada (demo público)
│  └─ local.html          # dados reais (gitignored)
├─ .github/workflows/     # CI (testes + lint) e deploy Pages
├─ docs/
│  ├─ imagens/            # capturas, marca, social preview
│  └─ artigo/             # artigo do Medium
├─ pyproject.toml         # config do projeto + ruff + pytest
└─ README.md
```

## Requisitos / Requirements

- Python 3.10+
- Nada mais: o gerador usa só a biblioteca padrão.

## Desenvolvimento / Development

```powershell
# Instalar dependências de dev (testes + lint)
pip install -e ".[dev]"

# Correr testes
python -m pytest tests/ -v

# Lint e formatação
ruff check scripts/ tests/
ruff format scripts/ tests/

# Regenerar o dashboard demo
python scripts\dashboard_html.py
```

CI corre automaticamente em cada push/PR: testes em Ubuntu + Windows com Python 3.10–3.12, lint com ruff e verificação de que o demo público está atualizado.

## Notas / Notes

- O demo incluído é derivado de utilização real, mas escalado e anonimizado: sem caminhos, datas reais, nomes de modelos ou rotas internas.
- A imagem de marca é da Gunfather / GunCode.
- O dashboard é só de leitura: agrega dados, não altera nada.
- `docs/imagens/social-preview.png` é a imagem de pré-visualização social (1280×640) para colar em *Settings → Social preview* do GitHub.

## Ligações / Links

- YouTube: [@gunfather-org](https://www.youtube.com/@gunfather-org)
- Facebook: [GunfatherOfficial](https://www.facebook.com/GunfatherOfficial/)
- Medium: [@gunfather](https://medium.com/@gunfather)

## Licença / License

MIT © Gunfather
