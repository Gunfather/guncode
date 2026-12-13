# GunCode

![GunCode](docs/imagens/marca/guncode-wordmark-grok.png)

![Licença MIT](https://img.shields.io/badge/licen%C3%A7a-MIT-0a0a0a?style=flat-square&labelColor=f2f2f2)
![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-0a0a0a?style=flat-square&labelColor=f2f2f2)
![Sem dependências](https://img.shields.io/badge/depend%C3%AAncias-nenhuma-0a0a0a?style=flat-square&labelColor=f2f2f2)
![PT/EN](https://img.shields.io/badge/idioma-PT%20%2F%20EN-0a0a0a?style=flat-square&labelColor=f2f2f2)

**Dashboard HUD do setup OpenCode** — consola de leitura de quota, modelos, atividade e routing, em **PT/EN**, gerada como um único HTML autónomo (sem servidor, sem dependências).

**OpenCode setup HUD dashboard** — quota, models, activity and routing at a glance, in **PT/EN**, generated as a single self-contained HTML file (no server, no dependencies).

![Dashboard HUD do GunCode](docs/imagens/hero.jpg)

## Pré-visualização / Preview

<details>
<summary>Dashboard completo (PT / EN)</summary>

![Dashboard em português](docs/imagens/dashboard.jpg)

![Dashboard em inglês](docs/imagens/dashboard-en.jpg)

</details>

---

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

O gerador lê um JSON com as secções `quota`, `janelas`, `consumo_historico`, `modelos`, `atividade` e `decisoes`, e as secções opcionais `setup`, `gpu`, `automacoes` e `saude` (ver `demo/dashboard_dados.json`).

```powershell
python scripts\dashboard_html.py --dados caminho\dashboard_dados.json --saida dashboard\index.html
```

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
│  └─ gerar_demo.py       # deriva um demo anonimizado dos dados reais
├─ demo/dashboard_dados.json
├─ dashboard/index.html   # saída gerada (demo)
└─ docs/imagens/          # capturas e marca
   ├─ hero.jpg · dashboard.jpg · dashboard-en.jpg
   ├─ social-preview.png  # 1280×640 para as definições do repositório
   └─ marca/              # marca e variantes
```

## Requisitos / Requirements

- Python 3.10+
- Nada mais: o gerador usa só a biblioteca padrão.

## Notas / Notes

- O demo incluído é derivado de utilização real, mas escalado e anonimizado: sem caminhos, datas reais, nomes de modelos ou rotas internas.
- A imagem de marca é da Gunfather / GunCode.
- O dashboard é só de leitura: agrega dados, não altera nada.
- `docs/imagens/social-preview.png` é a imagem de pré-visualização social (1280×640) para colar em *Settings → Social preview* do GitHub.

## Licença / License

MIT © Gunfather
