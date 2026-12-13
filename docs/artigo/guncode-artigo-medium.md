# GunCode: o HUD que mostra onde os teus tokens vão parar

**Um dashboard só de leitura para o setup OpenCode: um único HTML, zero dependências e em PT/EN.**

![GunCode](imagens/01-capa-hero.jpg)
*O GunCode é o HUD do setup: quota, consumo, modelos, atividade e routing num só painel.*

---

Quem trabalha todos os dias com agentes de código conhece a sensação: os modelos multiplicam-se, as janelas de quota acumulam-se e, a certo ponto, já ninguém sabe bem porque é que o setup mudou de comportamento, quanto é que a semana já custou, ou que rota está a comer os tokens todos.

O **GunCode** nasce desse incómodo. É um dashboard estilo HUD para monitorizar um setup OpenCode: uma consola de leitura que junta quota, modelos, atividade e routing num único ecrã, gerada como **um só ficheiro HTML autónomo** — sem servidor, sem base de dados própria, sem dependências.

## O que é, exatamente

O GunCode é um gerador de HUD em Python que lê um JSON com o estado do setup e desenha o painel. Escreve-se um comando, sai um HTML pronto a abrir no browser:

```powershell
python scripts\dashboard_html.py
```

O resultado abre em `dashboard/index.html`. O demo incluído é derivado de uso real, mas anonimizado, por isso pode ser visto e partilhado sem expor nada.

![Dashboard em português](imagens/02-dashboard-pt.jpg)
*O HUD completo em português: janelas de quota, consumo, modelos, atividade e decisões de routing.*

![Dashboard em inglês](imagens/03-dashboard-en.jpg)
*O mesmo painel em inglês — toda a interface alterna entre PT e EN.*

## O que o HUD mostra

- **Quota** — janelas de 5 horas, semana e mês, percentagens usadas, modo atual (normal, poupança, crítico, paragem), paralelismo e permissões do Go, com os motivos da decisão à vista.
- **Consumo** — tokens e pedidos por janela, custo do mês, séries históricas e a repartição entre o plano principal e o Go.
- **Modelos** — os modelos mais usados, por tokens e por pedidos.
- **Atividade** — pedidos por dia nos últimos 14 dias.
- **Routing** — as decisões recentes de modo, com timestamp e a razão de cada uma.
- **Setup e vault** *(opcional)* — notas, palavras, links quebrados, órfãos, skills, scripts, regras de memória, post-its, tokens do AGENTS, pastas e tags do vault.
- **GPU** *(opcional)* — segundos e chamadas de ZeroGPU nas últimas 24 horas.
- **Automações** *(opcional)* — tarefas agendadas: agenda, execuções, falhas e estado.
- **Saúde** *(opcional)* — sistemas monitorizados, registos e último evento.

Tudo isto é **só de leitura**: o GunCode observa e agrega, mas não altera a configuração, não define limites nem dispara alertas. O modo mostrado vem da lógica de quota do próprio setup.

## Como funciona

O GunCode não fala com o OpenCode diretamente. Lê um JSON com o estado do setup e desenha o HUD a partir dele:

```
OpenCode (sessões, quota, modelos, vault…)
        │  agregador (ex.: dashboard_master.py numa tarefa agendada)
        ▼
dashboard_dados.json
        │  python scripts\dashboard_html.py --dados … --saida …
        ▼
dashboard/index.html (demo)  ·  dashboard/local.html (dados reais)
```

O agregador que recolhe os dados vive fora do repositório: qualquer script que produza o esquema do `demo/dashboard_dados.json` serve. No setup original corre a cada 15 minutos.

Para quem quer começar sem escrever um agregador de raiz, o repositório inclui um **agregador de referência** (só biblioteca padrão) que lê a base local do OpenCode:

```powershell
python scripts\agregar_opencode.py --saida dados.json
python scripts\dashboard_html.py --dados dados.json --abrir
```

Por omissão lê `%USERPROFILE%\.local\share\opencode\opencode.db` (ou um caminho indicado com `--db` / `OPENCODE_DB`). Os campos centrais saem da base; quota e decisões ficam neutros, porque as quotas do provider não estão guardadas localmente.

## Privacidade por defeito

Um dashboard destes vê muita coisa, e por isso o desenho é conservador: o ficheiro com dados reais (`dashboard/local.html`) está no `.gitignore` e nunca deve ser publicado. O que se partilha é o demo, gerado por um script que desloca datas, escala valores, remove caminhos e avisos e troca nomes reais de modelos e rotas por pseudónimos (`modelo-01`, `rota-01`, …).

Em suma: **mostrar sem expor**.

## Começar

```powershell
git clone https://github.com/Gunfather/guncode
cd guncode
python scripts\dashboard_html.py --abrir
```

Requisitos: **Python 3.10+** e nada mais. O gerador usa só a biblioteca padrão.

Para usar os teus próprios dados, basta apontar `--dados` para o teu JSON:

```powershell
python scripts\dashboard_html.py --dados caminho\dashboard_dados.json --saida dashboard\index.html
```

## O que o GunCode não é

- Não recolhe dados sozinho: o JSON tem de ser produzido por um agregador.
- Não altera o setup, não define limites nem dispara alertas.
- Não é um serviço: não há servidor, não há conta, não há telemetria.

É uma janela. E, como todas as boas janelas, a utilidade está naquilo que deixa ver.

---

**GunCode** está em [github.com/Gunfather/guncode](https://github.com/Gunfather/guncode) e é publicado sob licença MIT.

**Ligações**

- GitHub: [Gunfather/guncode](https://github.com/Gunfather/guncode)
- YouTube: [@gunfather-org](https://www.youtube.com/@gunfather-org)
- Instagram: [@gunfather_official](https://www.instagram.com/gunfather_official/)
- Facebook: [GunfatherOfficial](https://www.facebook.com/GunfatherOfficial/)
- Medium: [@gunfather](https://medium.com/@gunfather)
