#!/usr/bin/env python3
"""dashboard_html.py - dashboard HUD do GunCode em HTML estatico.

Le um JSON no formato do dashboard do Setup Master e escreve um HTML
autonomo (CSS + SVG inline, sem dependencias), em portugues e ingles,
comutavel na propria pagina.

Uso:
    python scripts/dashboard_html.py
    python scripts/dashboard_html.py --dados demo/dashboard_dados.json --saida dashboard/index.html
    python scripts/dashboard_html.py --abrir
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import math
import sys
import webbrowser
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
DADOS = PROJ / "demo" / "dashboard_dados.json"
SAIDA = PROJ / "dashboard" / "index.html"
MARCA = PROJ / "docs" / "imagens" / "marca"
LOGO = MARCA / "g-mark-branco.png"
WORDMARK = MARCA / "guncode-wordmark-grok.png"
FAVICON = MARCA / "favicon-ciano.png"
YOUTUBE = "https://www.youtube.com/@gunfather-org"
FACEBOOK = "https://www.facebook.com/GunfatherOfficial"
MEDIUM = "https://medium.com/@gunfather"

CORES = {
    "ciano": "#ffffff",
    "verde": "#b5b5b5",
    "amarelo": "#d9d9d9",
    "vermelho": "#f2f2f2",
    "roxo": "#7a7a7a",
}

TEXTO = {
    "pt": {
        "subtitulo": "CONSOLA DE SETUP DO OPENCODE",
        "demo": "DADOS DEMO",
        "local": "DADOS LOCAIS",
        "modo": "MODO",
        "modos": {"normal": "Normal", "poupanca": "Poupança", "critico": "Crítico", "paragem": "Paragem"},
        "paralelismo": "paralelismo",
        "go_principal": "Go principal",
        "go_subtarefas": "Go subtarefas",
        "sim": "sim",
        "nao": "não",
        "janelas": {"5h": "5h", "dia": "dia", "semana": "semana", "mes": "mês"},
        "aneis": {"5h": "JANELA 5H", "semana": "SEMANAL", "mes": "MENSAL", "go": "GO NO MÊS"},
        "fontes": {"consola": "consola", "orcamento(go)": "orçamento Go"},
        "do_plano": "do plano Go",
        "estimado": "estimado",
        "sem_dados": "sem dados",
        "tokens": "tokens",
        "pedidos": "pedidos",
        "janela": "janela",
        "consumo": "CONSUMO POR JANELA",
        "series": {"5h": "TOKENS 5H", "semana": "TOKENS SEMANA", "mes": "TOKENS MÊS", "go_mes": "TOKENS GO (MÊS)"},
        "pontos": "pontos",
        "modelos": "MODELOS MAIS USADOS",
        "ped": "ped.",
        "atividade": "ATIVIDADE",
        "dias": "dias",
        "routing": "ROUTING RECENTE",
        "quando": "quando",
        "modo_col": "modo",
        "motivos": "motivos",
        "tokens_5h": "TOKENS 5H",
        "pedidos_hoje": "PEDIDOS HOJE",
        "modelos_ativos": "MODELOS ATIVOS",
        "custo_mes": "CUSTO MÊS",
        "go_no_mes": "Go no mês",
        "total_14d": "14 dias",
        "gratis": "grátis",
        "sem_historico": "sem histórico",
        "sem_modelos": "sem modelos",
        "sem_decisoes": "sem decisões",
        "rodape": "gerado por dashboard_html.py",
        "config": "CONFIGURAÇÃO DO SETUP",
        "config_intro": "Novo utilizador? Configura o setup e usa os atalhos abaixo.",
        "config_passos": [
            "Instala o OpenCode e define as chaves de API em variáveis de ambiente.",
            "Copia a configuração para %USERPROFILE%\\.config\\opencode (opencode.json, AGENTS.md, skills, agent, command).",
            "Gera o dashboard com o comando abaixo e abre dashboard/index.html.",
        ],
        "config_copiar_arranque": "Copiar comando de arranque",
        "config_copiar_dados": "Copiar comando com dados",
        "config_copiar_config": "Copiar caminho da config",
        "config_docs": "Docs do OpenCode",
        "config_copiado": "Copiado!",
        "config_nota": "Só de leitura: este HUD não altera a configuração. Os botões copiam comandos ou abrem pastas e documentação.",
        "setup": "SETUP E VAULT",
        "setup_notas": "notas",
        "setup_palavras": "palavras",
        "setup_links": "links quebrados",
        "setup_orfaos": "órfãos",
        "setup_skills": "skills",
        "setup_scripts": "scripts",
        "setup_regras": "regras memória",
        "setup_postits": "post-its",
        "setup_agents": "tokens AGENTS",
        "setup_pastas": "VAULT POR PASTA",
        "setup_tags": "TAGS TOP",
        "setup_importancia": "REGRAS POR IMPORTÂNCIA",
        "importancia": {"critica": "crítica", "alta": "alta", "media": "média"},
        "gpu": "GPU (ZEROGPU)",
        "gpu_24h": "GPU 24h",
        "gpu_chamadas": "chamadas",
        "gpu_ultima": "última",
        "gpu_nunca": "nunca usada",
        "automacoes": "AUTOMAÇÕES",
        "aut_nome": "nome",
        "aut_agenda": "agenda",
        "aut_exec": "exec.",
        "aut_falhas": "falhas",
        "aut_estado": "estado",
        "aut_ativa": "ativa",
        "aut_inativa": "inativa",
        "saude": "SAÚDE DOS SISTEMAS",
        "saude_sistema": "sistema",
        "saude_evento": "evento",
        "saude_registos": "registos",
        "saude_ultimo": "último",
        "saude_ok": "ok",
        "saude_falhou": "falhou",
    },
    "en": {
        "subtitulo": "OPENCODE SETUP CONSOLE",
        "demo": "DEMO DATA",
        "local": "LOCAL DATA",
        "modo": "MODE",
        "modos": {"normal": "Normal", "poupanca": "Saving", "critico": "Critical", "paragem": "Stopped"},
        "paralelismo": "parallelism",
        "go_principal": "Go main",
        "go_subtarefas": "Go subagents",
        "sim": "yes",
        "nao": "no",
        "janelas": {"5h": "5h", "dia": "day", "semana": "week", "mes": "month"},
        "aneis": {"5h": "5H WINDOW", "semana": "WEEKLY", "mes": "MONTHLY", "go": "GO THIS MONTH"},
        "fontes": {"consola": "console", "orcamento(go)": "Go budget"},
        "do_plano": "of Go plan",
        "estimado": "estimated",
        "sem_dados": "no data",
        "tokens": "tokens",
        "pedidos": "requests",
        "janela": "window",
        "consumo": "CONSUMPTION BY WINDOW",
        "series": {"5h": "5H TOKENS", "semana": "WEEK TOKENS", "mes": "MONTH TOKENS", "go_mes": "GO TOKENS (MONTH)"},
        "pontos": "points",
        "modelos": "TOP MODELS",
        "ped": "req.",
        "atividade": "ACTIVITY",
        "dias": "days",
        "routing": "RECENT ROUTING",
        "quando": "when",
        "modo_col": "mode",
        "motivos": "reason",
        "tokens_5h": "5H TOKENS",
        "pedidos_hoje": "REQUESTS TODAY",
        "modelos_ativos": "ACTIVE MODELS",
        "custo_mes": "MONTH COST",
        "go_no_mes": "Go this month",
        "total_14d": "14 days",
        "gratis": "free",
        "sem_historico": "no history",
        "sem_modelos": "no models",
        "sem_decisoes": "no decisions",
        "rodape": "generated by dashboard_html.py",
        "config": "SETUP CONFIGURATION",
        "config_intro": "New user? Configure the setup and use the shortcuts below.",
        "config_passos": [
            "Install OpenCode and set your API keys as environment variables.",
            "Copy the configuration to %USERPROFILE%\\.config\\opencode (opencode.json, AGENTS.md, skills, agent, command).",
            "Generate the dashboard with the command below and open dashboard/index.html.",
        ],
        "config_copiar_arranque": "Copy start command",
        "config_copiar_dados": "Copy data command",
        "config_copiar_config": "Copy config path",
        "config_docs": "OpenCode docs",
        "config_copiado": "Copied!",
        "config_nota": "Read-only: this HUD does not change the configuration. Buttons copy commands or open folders and docs.",
        "setup": "SETUP AND VAULT",
        "setup_notas": "notes",
        "setup_palavras": "words",
        "setup_links": "broken links",
        "setup_orfaos": "orphans",
        "setup_skills": "skills",
        "setup_scripts": "scripts",
        "setup_regras": "memory rules",
        "setup_postits": "post-its",
        "setup_agents": "AGENTS tokens",
        "setup_pastas": "VAULT BY FOLDER",
        "setup_tags": "TOP TAGS",
        "setup_importancia": "RULES BY IMPORTANCE",
        "importancia": {"critica": "critical", "alta": "high", "media": "medium"},
        "gpu": "GPU (ZEROGPU)",
        "gpu_24h": "GPU 24h",
        "gpu_chamadas": "calls",
        "gpu_ultima": "last",
        "gpu_nunca": "never used",
        "automacoes": "AUTOMATIONS",
        "aut_nome": "name",
        "aut_agenda": "schedule",
        "aut_exec": "runs",
        "aut_falhas": "fails",
        "aut_estado": "state",
        "aut_ativa": "active",
        "aut_inativa": "inactive",
        "saude": "SYSTEM HEALTH",
        "saude_sistema": "system",
        "saude_evento": "event",
        "saude_registos": "records",
        "saude_ultimo": "last",
        "saude_ok": "ok",
        "saude_falhou": "failed",
    },
}


# --------------------------------------------------------------------------- helpers

def e(valor) -> str:
    return html.escape(str(valor), quote=True)


def _dec(n: float, casas: int, lingua: str) -> str:
    texto = f"{n:.{casas}f}"
    return texto.replace(".", ",") if lingua == "pt" else texto


def fmt_tokens(n, lingua: str) -> str:
    n = float(n or 0)
    if n >= 1_000_000:
        return _dec(n / 1_000_000, 2, lingua) + "M"
    if n >= 1_000:
        return _dec(n / 1_000, 1, lingua) + "k"
    return str(int(n))


def fmt_pct(valor, lingua: str) -> str:
    if valor is None or not isinstance(valor, (int, float)):
        return "?"
    return _dec(float(valor), 1 if valor % 1 else 0, lingua) + "%"


def fmt_int(n, lingua: str) -> str:
    texto = f"{int(n):,}"
    return texto.replace(",", " ") if lingua == "pt" else texto


def fmt_ts(ts) -> str:
    if not isinstance(ts, str) or not ts:
        return "-"
    return ts.replace("T", " ")[:16]


def classe_modo(modo: str) -> str:
    return modo if modo in ("normal", "poupanca", "critico", "paragem") else "normal"


def _textos(lingua: str) -> dict:
    return TEXTO.get(lingua, TEXTO["pt"])


# --------------------------------------------------------------------------- componentes

def anel(rotulo: str, valor, cor: str, detalhe: str, lingua: str = "pt") -> str:
    n = 48
    cx = cy = 72
    r_int, r_ext = 46, 56
    try:
        ativos = 0 if valor is None else max(0, min(n, round(n * float(valor) / 100)))
    except (TypeError, ValueError):
        ativos = 0
    base, brilho = [], []
    for i in range(n):
        ang = math.radians(-90 + i * 360 / n)
        x1 = cx + math.cos(ang) * r_int
        y1 = cy + math.sin(ang) * r_int
        x2 = cx + math.cos(ang) * r_ext
        y2 = cy + math.sin(ang) * r_ext
        linha = (f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" '
                 f'stroke-width="3.2" stroke-linecap="round"/>')
        if i < ativos:
            brilho.append(linha.replace("/>", f' stroke="{cor}"/>'))
        else:
            base.append(linha.replace("/>", ' stroke="rgba(255,255,255,.16)"/>'))
    valor_txt = "?" if valor is None else fmt_pct(valor, lingua)
    return f"""<div class="anel-caixa">
  <svg viewBox="0 0 144 144" class="anel" role="img" aria-label="{e(rotulo)}">
    <g>{''.join(base)}</g>
    <g style="filter: drop-shadow(0 0 4px {cor})">{''.join(brilho)}</g>
    <text x="72" y="72" text-anchor="middle" class="anel-valor">{e(valor_txt)}</text>
    <text x="72" y="94" text-anchor="middle" class="anel-rotulo">{e(rotulo)}</text>
  </svg>
  <div class="anel-det">{e(detalhe)}</div>
</div>"""


def sparkline(valores, cor: str, ident: str, lingua: str) -> str:
    v = [float(x) for x in valores if isinstance(x, (int, float))]
    if len(v) < 2:
        return '<div class="vazio">-</div>'
    lo, hi = min(v), max(v)
    faixa = hi - lo
    w, h = 260, 54
    pontos = []
    for i, x in enumerate(v):
        px = i / (len(v) - 1) * w
        py = h / 2 if faixa == 0 else h - 5 - ((x - lo) / faixa) * (h - 10)
        pontos.append(f"{px:.1f},{py:.1f}")
    linha = " ".join(pontos)
    area = f"0,{h} {linha} {w},{h}"
    gid = f"g{ident}-{lingua}"
    return f"""<svg class="spark" viewBox="0 0 {w} {h}" preserveAspectRatio="none" role="img">
  <defs><linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="1">
    <stop offset="0" stop-color="{cor}" stop-opacity=".35"/><stop offset="1" stop-color="{cor}" stop-opacity="0"/>
  </linearGradient></defs>
  <polygon points="{area}" fill="url(#{gid})"/>
  <polyline points="{linha}" fill="none" stroke="{cor}" stroke-width="2"
    style="filter: drop-shadow(0 0 3px {cor})"/>
</svg>"""


def painel(titulo: str, conteudo: str) -> str:
    return f'<section class="painel"><h2>{e(titulo)}</h2>{conteudo}</section>'


def painel_config(lingua: str) -> str:
    l = _textos(lingua)
    passos = "".join(f"<li>{e(p)}</li>" for p in l["config_passos"])
    acoes = [
        ("copiar", r"python scripts\dashboard_html.py --abrir", l["config_copiar_arranque"], "primario"),
        ("copiar", r"python scripts\dashboard_html.py --dados demo\dashboard_dados.json --abrir", l["config_copiar_dados"], ""),
        ("copiar", r"%USERPROFILE%\.config\opencode", l["config_copiar_config"], ""),
        ("link", "https://opencode.ai/docs", l["config_docs"], ""),
    ]
    botoes = []
    for tipo, alvo, rotulo, classe in acoes:
        cls = f"btn {classe}".strip()
        if tipo == "copiar":
            botoes.append(f'<button type="button" class="{cls}" data-copiar="{e(alvo)}" '
                          f'data-ok="{e(l["config_copiado"])}">{e(rotulo)}</button>')
        else:
            botoes.append(f'<a class="{cls}" href="{e(alvo)}" target="_blank" rel="noopener">{e(rotulo)}</a>')
    return painel(
        l["config"],
        f'<div class="config-intro">{e(l["config_intro"])}</div>'
        f'<ol class="passos">{passos}</ol>'
        f'<div class="acoes">{"".join(botoes)}</div>'
        f'<div class="dica">{e(l["config_nota"])}</div>')


# --------------------------------------------------------------------------- extra (setup, gpu, automacoes, saude)

def _pills(itens: list[tuple[str, str]]) -> str:
    return '<div class="pills">' + "".join(
        f'<span class="pill">{e(rot)}: <b>{e(val)}</b></span>' for rot, val in itens) + "</div>"


def painel_setup(dados: dict, lingua: str) -> str:
    l = _textos(lingua)
    setup = dados.get("setup") or {}
    rec = setup.get("recolha") or {}
    vault = setup.get("vault") or {}
    if not rec and not vault:
        return ""
    conteudo = _pills([
        (l["setup_notas"], fmt_int(rec.get("notas") or 0, lingua)),
        (l["setup_palavras"], fmt_tokens(rec.get("palavras"), lingua)),
        (l["setup_links"], fmt_int(rec.get("quebrados") or 0, lingua)),
        (l["setup_orfaos"], fmt_int(rec.get("orfaos") or 0, lingua)),
        (l["setup_skills"], fmt_int(rec.get("skills") or 0, lingua)),
        (l["setup_scripts"], fmt_int(rec.get("scripts") or 0, lingua)),
        (l["setup_regras"], fmt_int(rec.get("regras_memoria") or 0, lingua)),
        (l["setup_postits"], fmt_int(rec.get("postits") or 0, lingua)),
        (l["setup_agents"], fmt_int(rec.get("agents_tokens") or 0, lingua)),
    ])
    pastas = vault.get("por_pasta") or {}
    if pastas:
        maximo = max(pastas.values()) or 1
        conteudo += f'<div class="mini">{e(l["setup_pastas"])}</div>'
        for nome, n in sorted(pastas.items(), key=lambda kv: kv[1], reverse=True):
            conteudo += (f'<div class="modelo"><div class="topo"><span class="nome">{e(nome)}</span>'
                         f'<span class="val">{fmt_int(n, lingua)}</span></div>'
                         f'<div class="trilho"><i style="width:{n / maximo * 100:.1f}%"></i></div></div>')
    tags = [t for t in (vault.get("tags_top") or [])[:8]
            if isinstance(t, (list, tuple)) and len(t) == 2]
    if tags:
        conteudo += f'<div class="mini">{e(l["setup_tags"])}</div>' + _pills(
            [(str(t), fmt_int(n, lingua)) for t, n in tags])
    importancia = vault.get("regras_por_importancia") or {}
    if importancia:
        conteudo += f'<div class="mini">{e(l["setup_importancia"])}</div>' + _pills(
            [(l["importancia"].get(k, k), fmt_int(v, lingua)) for k, v in importancia.items()])
    return painel(l["setup"], conteudo)


def painel_gpu(dados: dict, lingua: str) -> str:
    l = _textos(lingua)
    gpu = dados.get("gpu") or {}
    if not gpu:
        return ""
    ultima = gpu.get("ultima")
    if isinstance(ultima, dict):
        ultima = ultima.get("ts")
    conteudo = _pills([
        (l["gpu_24h"], f"{fmt_int(gpu.get('segundos_24h') or 0, lingua)} s"),
        (l["gpu_chamadas"], fmt_int(gpu.get("chamadas_24h") or 0, lingua)),
        (l["gpu_ultima"], fmt_ts(ultima) if ultima else l["gpu_nunca"]),
    ])
    return painel(l["gpu"], conteudo)


def painel_automacoes(dados: dict, lingua: str) -> str:
    l = _textos(lingua)
    autos = dados.get("automacoes") or []
    if not autos:
        return ""
    limite = 12
    linhas = []
    for a in autos[:limite]:
        estado = "normal" if a.get("ativa") else "critico"
        rotulo = l["aut_ativa"] if a.get("ativa") else l["aut_inativa"]
        falhas = int(a.get("falhas") or 0)
        linhas.append(
            f'<tr><td>{e(a.get("nome"))}</td>'
            f'<td class="muted">{e(a.get("agenda"))}</td>'
            f'<td class="num">{fmt_int(a.get("execucoes") or 0, lingua)}</td>'
            f'<td class="num{" destaque" if falhas else ""}">{fmt_int(falhas, lingua)}</td>'
            f'<td><span class="chip {estado}">{e(rotulo)}</span></td></tr>')
    tabela = ('<table><tr><th scope="col">' + e(l["aut_nome"]) + '</th><th scope="col">' + e(l["aut_agenda"]) +
              '</th><th class="num" scope="col">' + e(l["aut_exec"]) + '</th><th class="num" scope="col">' +
              e(l["aut_falhas"]) + '</th><th scope="col">' + e(l["aut_estado"]) + "</th></tr>" +
              "".join(linhas) + "</table>")
    if len(autos) > limite:
        tabela += f'<div class="vazio">+{fmt_int(len(autos) - limite, lingua)}</div>'
    return painel(l["automacoes"], tabela)


def painel_saude(dados: dict, lingua: str) -> str:
    l = _textos(lingua)
    saude = dados.get("saude") or {}
    linhas = []
    for nome, info in saude.items():
        if not isinstance(info, dict):
            continue
        ultimo = info.get("ultimo") or {}
        detalhe = (ultimo.get("categoria") or ultimo.get("acao") or ultimo.get("modelo")
                   or ultimo.get("tipo") or "")
        detalhe = str(detalhe).split("/")[-1]
        ok = ultimo.get("ok")
        marca = "" if ok is None else (" " + (l["saude_ok"] if ok else l["saude_falhou"]))
        linhas.append(f'<tr><td>{e(nome)}</td>'
                      f'<td class="num">{fmt_int(info.get("registos") or 0, lingua)}</td>'
                      f'<td class="muted">{e(detalhe + marca)}</td>'
                      f'<td class="muted">{e(fmt_ts(ultimo.get("ts")))}</td></tr>')
    if not linhas:
        return ""
    tabela = ('<table><tr><th scope="col">' + e(l["saude_sistema"]) + '</th><th class="num" scope="col">' +
              e(l["saude_registos"]) + '</th><th scope="col">' + e(l["saude_evento"]) +
              '</th><th scope="col">' + e(l["saude_ultimo"]) + "</th></tr>" +
              "".join(linhas) + "</table>")
    return painel(l["saude"], tabela)


# --------------------------------------------------------------------------- corpo

def construir_corpo(dados: dict, lingua: str) -> str:
    l = _textos(lingua)
    quota = dados.get("quota") or {}
    pct = quota.get("percentuais") or {}
    fontes = quota.get("fontes") or {}
    modo = classe_modo(str(quota.get("modo") or "normal"))
    janelas = dados.get("janelas") or {}
    modelos = dados.get("modelos") or []
    consumo = dados.get("consumo_historico") or []
    decisoes = dados.get("decisoes") or []
    atividade = dados.get("atividade") or {}
    por_dia = atividade.get("por_dia") or []
    hoje = (por_dia[-1].get("pedidos") or 0) if por_dia else 0
    mes = janelas.get("mes") or {}
    go_mes = (mes.get("go") or {}).get("tokens", 0)

    partes = [painel_config(lingua)]

    # faixa do modo
    pills = []
    for janela in ("5h", "semana", "mes"):
        fonte = fontes.get(janela)
        fonte_txt = f" <span class=\"muted\">({e(l['fontes'].get(fonte, fonte))})</span>" if fonte else ""
        pills.append(f'<span class="pill">{e(l["janelas"][janela])}: '
                     f'<b>{e(fmt_pct(pct.get(janela), lingua))}</b>{fonte_txt}</span>')
    pills.append(f'<span class="pill">{e(l["paralelismo"])}: <b>{quota.get("paralelismo", 0)}</b></span>')
    sim, nao = l["sim"], l["nao"]
    pills.append(f'<span class="pill">{e(l["go_principal"])}: <b>{sim if quota.get("permitir_go_principal") else nao}</b></span>')
    pills.append(f'<span class="pill">{e(l["go_subtarefas"])}: <b>{sim if quota.get("permitir_go_subtarefas") else nao}</b></span>')
    motivos = " · ".join(quota.get("motivos") or [])
    partes.append(f"""<div class="faixa {modo}">
  <div class="faixa-titulo">{e(l["modo"])} <span class="modo-nome {modo}">{e(l["modos"].get(modo, modo))}</span></div>
  <div class="pills">{''.join(pills)}</div>
  {f'<div class="motivos">{e(motivos)}</div>' if motivos else ''}
</div>""")

    # aneis
    aneis = []
    for janela in ("5h", "semana", "mes"):
        valor = pct.get(janela)
        fonte = fontes.get(janela)
        detalhe = (l["do_plano"] if fonte == "consola" else l["estimado"]) if valor is not None else l["sem_dados"]
        cor = {"5h": CORES["ciano"], "semana": CORES["verde"], "mes": CORES["roxo"]}[janela]
        aneis.append(anel(l["aneis"][janela], valor, cor, detalhe, lingua))
    total_mes = float(mes.get("tokens") or 0)
    go_share = round(go_mes / total_mes * 100, 1) if total_mes else None
    aneis.append(anel(l["aneis"]["go"], go_share, CORES["amarelo"], l["go_no_mes"], lingua))
    partes.append(f'<div class="grelha aneis">{"".join(f"<div class=\"painel\">{a}</div>" for a in aneis)}</div>')

    # cartoes
    custo = float(mes.get("custo") or 0)
    cartoes = [
        (l["tokens_5h"], fmt_tokens((janelas.get("5h") or {}).get("tokens"), lingua),
         f"Go: {fmt_tokens((janelas.get('5h') or {}).get('go', {}).get('tokens'), lingua)}", "ciano"),
        (l["pedidos_hoje"], fmt_int(hoje, lingua), f"{l['total_14d']}: {fmt_int(atividade.get('total', 0), lingua)}", "verde"),
        (l["modelos_ativos"], str(len(modelos)), l["janelas"]["mes"], "roxo"),
        (l["custo_mes"], f"${custo:.2f}" if custo else l["gratis"],
         f"{fmt_tokens(mes.get('tokens'), lingua)} {l['tokens']}", "amarelo"),
    ]
    partes.append('<div class="grelha cartoes">' + "".join(
        f'<div class="painel stat"><div class="rotulo">{e(rot)}</div>'
        f'<div class="valor {cor}">{e(val)}</div><div class="det">{e(det)}</div></div>'
        for rot, val, det, cor in cartoes) + "</div>")

    # consumo
    linhas = []
    for janela in ("5h", "dia", "semana", "mes"):
        w = janelas.get(janela) or {}
        linhas.append(f'<tr><td>{e(l["janelas"][janela])}</td>'
                      f'<td class="num">{e(fmt_tokens(w.get("tokens"), lingua))}</td>'
                      f'<td class="num destaque">{e(fmt_tokens((w.get("go") or {}).get("tokens"), lingua))}</td>'
                      f'<td class="num">{fmt_int(w.get("pedidos") or 0, lingua)}</td></tr>')
    tabela = ('<table><tr><th scope="col">' + e(l["janela"]) + '</th><th class="num" scope="col">' + e(l["tokens"]) +
              '</th><th class="num" scope="col">Go</th><th class="num" scope="col">' + e(l["pedidos"]) + "</th></tr>" +
              "".join(linhas) + "</table>")
    series = ""
    for i, (chave, cor) in enumerate((("5h", CORES["ciano"]), ("semana", CORES["verde"]),
                                     ("mes", CORES["roxo"]), ("go_mes", CORES["amarelo"]))):
        valores = [p.get(chave, 0) for p in consumo]
        series += (f'<div class="serie"><div class="topo"><span>{e(l["series"][chave])}</span>'
                   f'<span>{len(consumo)} {e(l["pontos"])}</span></div>'
                   f'{sparkline(valores, cor, f"s{i}", lingua)}</div>')
    partes.append('<div class="grelha duas">' + painel(l["consumo"], tabela + series) + "</div>")

    # modelos + atividade
    maximo = max((float(m.get("tokens") or 0) for m in modelos), default=0) or 1
    barras = []
    for m in modelos[:8]:
        largura = float(m.get("tokens") or 0) / maximo * 100
        barras.append(f"""<div class="modelo"><div class="topo">
  <span class="nome" title="{e(m.get('nome'))}">{e(m.get('nome'))}</span>
  <span class="val">{e(fmt_tokens(m.get('tokens'), lingua))} · {fmt_int(m.get('pedidos') or 0, lingua)} {e(l['ped'])}</span>
</div><div class="trilho"><i style="width:{largura:.1f}%"></i></div></div>""")
    painel_modelos = painel(l["modelos"], "".join(barras) or f'<div class="vazio">{e(l["sem_modelos"])}</div>')

    max_dia = max((int(d.get("pedidos") or 0) for d in por_dia), default=0) or 1
    colunas = "".join(
        f'<div class="col" title="{e(d.get("dia"))}: {int(d.get("pedidos") or 0)}">'
        f'<div class="barra" style="height:{max(2, int(d.get("pedidos") or 0) / max_dia * 100):.1f}%"></div>'
        f'<span>{e(str(d.get("dia", ""))[8:10])}</span></div>'
        for d in por_dia)
    painel_atividade = painel(
        f'{l["atividade"]} ({len(por_dia)} {l["dias"]})',
        f'<div class="barras">{colunas}</div>')

    # routing
    linhas = []
    for d in decisoes[:8]:
        m = classe_modo(str(d.get("modo") or "normal"))
        razao = " · ".join(d.get("motivos") or []) or "-"
        linhas.append(f'<tr><td class="muted">{e(fmt_ts(d.get("ts")))}</td>'
                      f'<td><span class="chip {m}">{e(l["modos"].get(m, m))}</span></td>'
                      f'<td class="muted">{e(razao)}</td></tr>')
    tabela_routing = ('<table><tr><th scope="col">' + e(l["quando"]) + '</th><th scope="col">' + e(l["modo_col"]) +
                      '</th><th scope="col">' + e(l["motivos"]) + "</th></tr>" + "".join(linhas) + "</table>"
                      if linhas else f'<div class="vazio">{e(l["sem_decisoes"])}</div>')
    painel_routing = painel(l["routing"], tabela_routing)

    partes.append('<div class="grelha duas">' + painel_modelos + painel_atividade + "</div>")
    partes.append('<div class="grelha duas">' + painel_routing + "</div>")

    # setup, automacoes, saude e gpu (opcionais: o demo nao os tem)
    extras = [p for p in (painel_setup(dados, lingua), painel_automacoes(dados, lingua),
                          painel_saude(dados, lingua), painel_gpu(dados, lingua)) if p]
    while extras:
        if len(extras) == 1:
            partes.append(extras.pop(0))
        else:
            a, b = extras.pop(0), extras.pop(0)
            partes.append('<div class="grelha duas">' + a + b + "</div>")

    return f'<div data-lang="{lingua}"{" hidden" if lingua != "pt" else ""}>' + "".join(partes) + "</div>"


# --------------------------------------------------------------------------- pagina

CSS = """
:root{--bg:#0a0a0a;--painel:rgba(18,18,18,.72);--borda:rgba(255,255,255,.22);--ciano:#f2f2f2;--azul:#8f8f8f;--verde:#b5b5b5;--amarelo:#d9d9d9;--vermelho:#ffffff;--roxo:#7a7a7a;--texto:#e6e6e6;--muted:#9a9a9a;--mono:Consolas,'Cascadia Mono','Courier New',monospace;--display:'Bahnschrift','Segoe UI Variable Display','Segoe UI',system-ui,sans-serif}
*{box-sizing:border-box}
body{margin:0;background:radial-gradient(1200px 700px at 15% -10%,rgba(255,255,255,.07),transparent 60%),radial-gradient(900px 500px at 90% 0%,rgba(255,255,255,.04),transparent 55%),var(--bg);color:var(--texto);font:14px/1.5 'Segoe UI',system-ui,sans-serif;min-height:100vh}
body::before{content:"";position:fixed;inset:0;pointer-events:none;background-image:linear-gradient(rgba(255,255,255,.04) 1px,transparent 1px),linear-gradient(90deg,rgba(255,255,255,.04) 1px,transparent 1px);background-size:34px 34px}
.wrap{max-width:1400px;margin:0 auto;padding:20px 22px 50px;position:relative}
header{display:flex;align-items:center;gap:10px;margin-bottom:14px;flex-wrap:wrap}
.marca{display:grid;grid-template-columns:auto 1fr;grid-template-rows:auto auto;column-gap:12px;row-gap:3px;align-items:center}
.marca-g{grid-column:1;grid-row:1/span 2;align-self:center;width:46px;height:46px;display:grid;place-items:center;border:1px solid var(--borda);background:rgba(255,255,255,.03);clip-path:polygon(7px 0,100% 0,100% calc(100% - 7px),calc(100% - 7px) 100%,0 100%,0 7px)}
.marca-g img{height:36px;width:auto;display:block}
.marca-g.glifo{font-size:18px;color:var(--ciano)}
h1{margin:0;font-size:14px;letter-spacing:3px;font-weight:700;color:#f5f5f5}
.wordmark{height:18px;width:auto;display:block}
h1.wordmark{grid-column:2;grid-row:1;display:flex;align-items:flex-end}
h1.wordmark img{height:23px;width:auto;display:block}
.sub{grid-column:2;grid-row:2;color:var(--muted);font-size:10px;letter-spacing:2px;margin-top:0;line-height:1.3}
html[lang="en"] .sub{font-size:10px;letter-spacing:1.5px}
.meta{margin-left:auto;text-align:right;display:flex;align-items:center;gap:12px}
.badge{border:1px solid var(--borda);padding:4px 12px;font:600 11px var(--mono);letter-spacing:1.5px;color:var(--ciano);background:rgba(255,255,255,.06)}
.badge.demo{color:var(--roxo);border-color:rgba(255,255,255,.35)}
.ts{font:12px var(--mono);color:var(--muted)}
.lingua{display:flex;border:1px solid var(--borda);overflow:hidden}
.lingua button{background:transparent;border:0;color:var(--muted);font:600 11px var(--mono);letter-spacing:1px;padding:5px 10px;cursor:pointer}
.lingua button.ativo{background:rgba(255,255,255,.16);color:var(--ciano)}
.grelha{display:grid;gap:16px;margin-bottom:16px}
.aneis{grid-template-columns:repeat(auto-fit,minmax(180px,1fr))}
.cartoes{grid-template-columns:repeat(auto-fit,minmax(190px,1fr))}
.duas{grid-template-columns:repeat(auto-fit,minmax(430px,1fr))}
.painel{position:relative;background:linear-gradient(180deg,rgba(255,255,255,.07),rgba(10,10,10,.88));border:1px solid var(--borda);padding:16px 18px;clip-path:polygon(16px 0,100% 0,100% calc(100% - 16px),calc(100% - 16px) 100%,0 100%,0 16px)}
.painel::before{content:"";position:absolute;inset:0;pointer-events:none;background:linear-gradient(90deg,var(--ciano),transparent 55%) top left/120px 2px no-repeat,linear-gradient(0deg,var(--ciano),transparent 55%) bottom right/2px 90px no-repeat;opacity:.55}
.painel h2{margin:0 0 14px;font-size:12px;letter-spacing:2.5px;text-transform:uppercase;color:var(--ciano);display:flex;align-items:center;gap:8px;font-weight:700}
.painel h2::before{content:"\\25B8";color:var(--ciano)}
.faixa{position:relative;border:1px solid var(--borda);border-left:3px solid var(--verde);background:linear-gradient(90deg,rgba(255,255,255,.06),rgba(10,10,10,.88));padding:14px 18px;margin-bottom:16px;clip-path:polygon(16px 0,100% 0,100% calc(100% - 16px),calc(100% - 16px) 100%,0 100%,0 16px)}
.faixa.poupanca{border-left-color:var(--amarelo)}
.faixa.critico{border-left-color:var(--vermelho)}
.faixa.paragem{border-left-color:var(--vermelho);background:linear-gradient(90deg,rgba(255,255,255,.12),rgba(10,10,10,.9))}
.faixa-titulo{font-size:12px;letter-spacing:2px;color:var(--muted);text-transform:uppercase}
.modo-nome{font-weight:800;letter-spacing:2px;margin-left:6px}
.modo-nome.normal{color:var(--verde)}.modo-nome.poupanca{color:var(--amarelo)}.modo-nome.critico,.modo-nome.paragem{color:var(--vermelho)}
.pills{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}
.pill{border:1px solid var(--borda);background:rgba(255,255,255,.05);border-radius:999px;padding:3px 12px;font-size:12px;color:var(--muted)}
.pill b{color:var(--texto);font-family:var(--mono)}
.motivos{color:var(--amarelo);font-size:12px;margin-top:8px}
.anel-caixa{text-align:center}
.anel{width:100%;max-width:150px;display:block;margin:0 auto}
.anel-valor{fill:#f5f5f5;font:700 26px var(--mono);filter:drop-shadow(0 0 6px rgba(255,255,255,.45))}
.anel-rotulo{fill:#9a9a9a;font:600 9px var(--mono);letter-spacing:1.5px}
.anel-det{font-size:11px;color:var(--muted);margin-top:2px;font-family:var(--mono)}
.stat .rotulo{font-size:10px;letter-spacing:2px;color:var(--muted);text-transform:uppercase}
.stat .valor{font:700 30px/1 var(--mono);margin-top:8px;color:#f5f5f5;text-shadow:0 0 12px rgba(255,255,255,.35)}
.stat .valor.ciano{color:var(--ciano)}.stat .valor.verde{color:var(--verde)}.stat .valor.roxo{color:var(--roxo)}.stat .valor.amarelo{color:var(--amarelo)}
.stat .det{font-size:12px;color:var(--muted);margin-top:6px}
table{width:100%;border-collapse:collapse;font-size:13px}
th,td{text-align:left;padding:7px 6px;border-bottom:1px solid rgba(255,255,255,.10)}
th{font-size:10px;letter-spacing:1.5px;text-transform:uppercase;color:var(--muted)}
td.num{text-align:right;font-family:var(--mono);color:#d8d8d8;font-variant-numeric:tabular-nums}
td.num.destaque{color:var(--amarelo)}
.muted{color:var(--muted)}
.chip{display:inline-block;padding:1px 8px;border-radius:4px;font-size:10px;letter-spacing:1px;text-transform:uppercase;font-weight:700}
.chip.normal{background:rgba(61,255,160,.14);color:var(--verde)}
.chip.poupanca{background:rgba(255,209,102,.14);color:var(--amarelo)}
.chip.critico,.chip.paragem{background:rgba(255,77,109,.14);color:var(--vermelho)}
.serie{margin-top:12px}
.serie .topo{display:flex;justify-content:space-between;font-size:11px;color:var(--muted);letter-spacing:1px;text-transform:uppercase}
.spark{width:100%;height:54px;display:block;margin-top:4px}
.modelo{margin-bottom:11px}
.modelo .topo{display:flex;justify-content:space-between;gap:10px;font-size:12px}
.modelo .nome{overflow:hidden;text-overflow:ellipsis;white-space:nowrap;color:#d8d8d8}
.modelo .val{font-family:var(--mono);color:var(--muted);white-space:nowrap}
.trilho{height:5px;background:rgba(255,255,255,.08);margin-top:5px;overflow:hidden}
.trilho i{display:block;height:100%;background:linear-gradient(90deg,var(--azul),var(--ciano));box-shadow:0 0 10px rgba(255,255,255,.35)}
.barras{display:flex;align-items:flex-end;gap:5px;height:110px;margin-top:8px}
.barras .col{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;gap:6px;height:100%}
.barras .barra{width:100%;max-width:26px;background:linear-gradient(180deg,var(--ciano),rgba(255,255,255,.25));box-shadow:0 0 8px rgba(255,255,255,.25);min-height:2px}
.barras span{font-size:9px;color:var(--muted);font-family:var(--mono)}
.vazio{color:var(--muted);font-size:12px;padding:6px 0}
.mini{font-size:10px;letter-spacing:2px;text-transform:uppercase;color:var(--muted);margin:14px 0 6px}
.config-intro{color:var(--muted);font-size:12px;margin-bottom:10px}
.passos{margin:0 0 4px;padding-left:20px;font-size:13px}
.passos li{margin-bottom:5px}
.acoes{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}
.btn{display:inline-flex;align-items:center;gap:6px;background:rgba(255,255,255,.05);border:1px solid var(--borda);color:var(--texto);font:600 11px var(--mono);letter-spacing:1px;padding:7px 12px;cursor:pointer;text-decoration:none;text-transform:uppercase;clip-path:polygon(4px 0,100% 0,100% calc(100% - 4px),calc(100% - 4px) 100%,0 100%,0 4px)}
.btn:hover{border-color:var(--ciano);color:var(--ciano);box-shadow:0 0 10px rgba(255,255,255,.18)}
.btn.primario{background:rgba(255,255,255,.14);border-color:rgba(255,255,255,.5);color:var(--ciano)}
.dica{color:var(--muted);font-size:11px;margin-top:12px}
footer{color:var(--muted);font-size:11px;letter-spacing:1px;text-align:center;margin-top:24px;font-family:var(--mono)}
footer a{color:var(--ciano);text-decoration:none}

/* ---- camada criativa: HUD monocromatico ---- */
::selection{background:#f2f2f2;color:#0a0a0a}
html{color-scheme:dark;scrollbar-color:#4a4a4a #0a0a0a;scrollbar-width:thin}
::-webkit-scrollbar{width:10px;height:10px}
::-webkit-scrollbar-track{background:#0a0a0a}
::-webkit-scrollbar-thumb{background:#3a3a3a;border:2px solid #0a0a0a}
::-webkit-scrollbar-thumb:hover{background:#5a5a5a}
body{background:radial-gradient(1100px 620px at 50% -18%,rgba(255,255,255,.10),transparent 62%),radial-gradient(900px 520px at 92% 0%,rgba(255,255,255,.05),transparent 55%),radial-gradient(140% 110% at 50% 45%,transparent 52%,rgba(0,0,0,.6) 100%),var(--bg)}
body::after{content:"";position:fixed;inset:0;pointer-events:none;opacity:.14;background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='140' height='140'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.85' numOctaves='2' stitchTiles='stitch'/%3E%3CfeColorMatrix type='saturate' values='0'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='.5'/%3E%3C/svg%3E")}
.wrap::before{content:"";position:fixed;left:0;right:0;top:0;height:1px;pointer-events:none;z-index:3;background:linear-gradient(90deg,transparent,rgba(255,255,255,.55),transparent);box-shadow:0 0 14px rgba(255,255,255,.3);animation:varrimento 11s linear infinite}
header{position:relative;gap:14px;padding-bottom:16px;margin-bottom:20px}
header::after{content:"";position:absolute;left:0;right:0;bottom:0;height:6px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.3) 0 1px,transparent 1px 12px) bottom left/100% 5px no-repeat,linear-gradient(90deg,rgba(255,255,255,.4),rgba(255,255,255,.06) 70%,transparent) bottom left/100% 1px no-repeat}
.marca-g{position:relative;box-shadow:inset 0 0 0 1px rgba(255,255,255,.05),0 0 26px rgba(255,255,255,.1)}
.marca-g::after{content:"";position:absolute;right:-3px;top:-3px;width:5px;height:5px;background:#fff;box-shadow:0 0 8px #fff;animation:pulso 2.6s ease-in-out infinite}
.marca-g img{filter:drop-shadow(0 0 8px rgba(255,255,255,.35))}
h1.wordmark img{filter:drop-shadow(0 0 12px rgba(255,255,255,.3))}
h1,h2{font-family:var(--display)}
.sub{display:flex;align-items:center;gap:8px}
.sub::before{content:"";width:16px;height:1px;flex:none;background:var(--ciano);box-shadow:0 0 6px rgba(255,255,255,.5)}
.badge{display:inline-flex;align-items:center;gap:7px;clip-path:polygon(5px 0,100% 0,100% calc(100% - 5px),calc(100% - 5px) 100%,0 100%,0 5px)}
.ts::before{content:"[";color:var(--muted)}
.ts::after{content:"]";color:var(--muted)}
.lingua button{transition:background .2s,color .2s,box-shadow .2s}
.lingua button.ativo{background:var(--ciano);color:#0a0a0a;box-shadow:0 0 16px rgba(255,255,255,.25)}
.wrap{counter-reset:sec}
.painel{transition:border-color .25s,box-shadow .25s,transform .25s}
.painel:hover{border-color:rgba(255,255,255,.4);box-shadow:0 0 0 1px rgba(255,255,255,.05),0 14px 36px rgba(0,0,0,.45);transform:translateY(-1px)}
.painel::before{background:linear-gradient(90deg,var(--ciano),transparent) top left/16px 1px no-repeat,linear-gradient(180deg,var(--ciano),transparent) top left/1px 16px no-repeat,linear-gradient(270deg,var(--ciano),transparent) top right/16px 1px no-repeat,linear-gradient(180deg,var(--ciano),transparent) top right/1px 16px no-repeat,linear-gradient(90deg,var(--ciano),transparent) bottom left/16px 1px no-repeat,linear-gradient(0deg,var(--ciano),transparent) bottom left/1px 16px no-repeat,linear-gradient(270deg,var(--ciano),transparent) bottom right/16px 1px no-repeat,linear-gradient(0deg,var(--ciano),transparent) bottom right/1px 16px no-repeat;opacity:.5}
.painel h2{font-family:var(--display);letter-spacing:3.5px;font-size:11px;counter-increment:sec}
.painel h2::before{animation:pisca 2.8s steps(1) infinite}
.painel h2::after{content:counter(sec,decimal-leading-zero);margin-left:auto;color:var(--muted);font:600 9px var(--mono);letter-spacing:2px;border-left:1px solid var(--borda);padding-left:10px}
.faixa{overflow:hidden}
.faixa::before{content:"";position:absolute;left:0;right:0;top:0;height:6px;background:repeating-linear-gradient(90deg,rgba(255,255,255,.25) 0 1px,transparent 1px 10px);opacity:.3}
.faixa::after{content:"";position:absolute;right:-34px;bottom:-34px;width:120px;height:120px;border:1px solid var(--borda);transform:rotate(45deg);opacity:.3}
.faixa-titulo{font-family:var(--display);letter-spacing:3px;display:flex;align-items:baseline;gap:10px}
.faixa-titulo::after{content:"_";color:var(--ciano);animation:pisca 1.1s steps(1) infinite}
.modo-nome{font:700 22px/1 var(--display);letter-spacing:5px;text-transform:uppercase;text-shadow:0 0 20px currentColor}
.pill{font-family:var(--mono);font-size:11px;letter-spacing:.5px;border-radius:0;clip-path:polygon(6px 0,100% 0,100% calc(100% - 6px),calc(100% - 6px) 100%,0 100%,0 6px);transition:border-color .2s,color .2s}
.pill:hover{border-color:rgba(255,255,255,.45);color:var(--texto)}
.stat{position:relative;overflow:hidden}
.stat .valor{font-size:34px;letter-spacing:-1px}
.stat::after{content:"";position:absolute;right:14px;top:14px;width:5px;height:5px;border:1px solid rgba(255,255,255,.3);transform:rotate(45deg)}
.anel{max-width:160px}
.anel-valor{font-size:27px;letter-spacing:.5px}
th{border-bottom-color:rgba(255,255,255,.28)}
table tr{transition:background .2s}
table tr:hover td{background:rgba(255,255,255,.03)}
.chip{background:transparent;border:1px solid currentColor;border-radius:0;padding:2px 8px;font-size:9px;letter-spacing:1.5px}
.chip::before{content:"\\25CF";font-size:7px;margin-right:5px;vertical-align:1px}
.barras{border-bottom:1px solid var(--borda)}
.barra{position:relative}
.barra::after{content:"";position:absolute;left:0;right:0;top:0;height:2px;background:#fff;box-shadow:0 0 6px rgba(255,255,255,.8)}
.trilho i{position:relative}
.trilho i::after{content:"";position:absolute;right:0;top:-1px;bottom:-1px;width:2px;background:#fff;box-shadow:0 0 8px #fff}
.btn{transition:background .2s,color .2s,border-color .2s,box-shadow .2s}
.btn:hover{background:var(--ciano);color:#0a0a0a;border-color:var(--ciano);box-shadow:0 0 22px rgba(255,255,255,.28)}
.btn.primario{background:var(--ciano);color:#0a0a0a;border-color:#fff}
.btn.primario:hover{background:#fff;box-shadow:0 0 26px rgba(255,255,255,.4)}
.passos{list-style:none;counter-reset:passo;padding-left:0}
.passos li{counter-increment:passo;display:flex;gap:10px;align-items:baseline}
.passos li::before{content:"[" counter(passo,decimal-leading-zero) "]";font:600 10px var(--mono);color:var(--ciano);letter-spacing:1px;flex:none}
footer{position:relative;padding-top:16px;letter-spacing:2px}
footer::before{content:"";position:absolute;top:0;left:25%;right:25%;height:1px;background:linear-gradient(90deg,transparent,var(--borda),transparent)}
footer a{transition:color .2s,text-shadow .2s}
footer a:hover{color:#fff;text-shadow:0 0 10px rgba(255,255,255,.6)}
@keyframes varrimento{0%{top:-2vh;opacity:0}6%{opacity:.6}94%{opacity:.6}100%{top:102vh;opacity:0}}
@keyframes pulso{0%,100%{opacity:.25}50%{opacity:1}}
@keyframes pisca{0%,49%{opacity:1}50%,100%{opacity:0}}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}}
@media (max-width:640px){header{padding-bottom:12px}.modo-nome{font-size:16px;letter-spacing:3px}.stat .valor{font-size:28px}}
"""

JS = """
(function(){
  var corpos = document.querySelectorAll('[data-lang]');
  var botoes = document.querySelectorAll('[data-set]');
  function aplicar(lang){
    corpos.forEach(function(el){ el.hidden = el.getAttribute('data-lang') !== lang; });
    botoes.forEach(function(b){ b.classList.toggle('ativo', b.getAttribute('data-set') === lang); });
    document.querySelectorAll('[data-i18n]').forEach(function(el){
      var v = el.getAttribute('data-' + lang); if (v !== null) el.textContent = v;
    });
    document.documentElement.lang = lang === 'en' ? 'en' : 'pt-PT';
    try { localStorage.setItem('guncode-lingua', lang); } catch (e) {}
  }
  botoes.forEach(function(b){ b.addEventListener('click', function(){ aplicar(b.getAttribute('data-set')); }); });
  document.querySelectorAll('[data-copiar]').forEach(function(b){
    b.addEventListener('click', function(){
      var texto = b.getAttribute('data-copiar');
      var rotulo = b.textContent;
      function feedback(){ b.textContent = b.getAttribute('data-ok') || 'OK'; setTimeout(function(){ b.textContent = rotulo; }, 1500); }
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).then(feedback, function(){});
      } else {
        var ta = document.createElement('textarea'); ta.value = texto; document.body.appendChild(ta); ta.select();
        try { document.execCommand('copy'); feedback(); } catch (err) {}
        ta.remove();
      }
    });
  });
  var guardada = null;
  try { guardada = localStorage.getItem('guncode-lingua'); } catch (e) {}
  aplicar(guardada === 'en' ? 'en' : 'pt');
})();
"""


def _t_span(chave: str) -> str:
    pt = e(TEXTO["pt"][chave])
    en = e(TEXTO["en"][chave])
    return f'<span data-i18n="{chave}" data-pt="{pt}" data-en="{en}">{pt}</span>'


def _data_uri(caminho: Path) -> str:
    if not caminho.is_file():
        return ""
    return f"data:image/png;base64,{base64.b64encode(caminho.read_bytes()).decode('ascii')}"


def construir_pagina(dados: dict) -> str:
    demo = bool(dados.get("demo"))
    badge_cls = "badge demo" if demo else "badge"
    badge_txt = "DEMO" if demo else "LOCAL"
    ts = fmt_ts(dados.get("gerado_em"))
    logo_uri = _data_uri(LOGO)
    wordmark_uri = _data_uri(WORDMARK)
    favicon_uri = _data_uri(FAVICON)
    marca_g = (f'<div class="marca-g"><img src="{logo_uri}" alt="GunCode"></div>' if logo_uri
               else '<div class="marca-g glifo">&#9672;</div>')
    titulo = (f'<h1 class="wordmark"><img src="{wordmark_uri}" alt="GunCode"></h1>'
              if wordmark_uri else "<h1>GUNCODE</h1>")
    favicon = f'<link rel="icon" type="image/png" href="{favicon_uri}">' if favicon_uri else ""
    cabecalho = f"""<header>
  <div class="marca">
    {marca_g}
    {titulo}
    <div class="sub">{_t_span("subtitulo")}</div>
  </div>
  <div class="meta">
    <div class="{badge_cls}">&#9679; {badge_txt}</div>
    <div class="ts">{e(ts)}</div>
    <div class="lingua"><button data-set="pt" class="ativo">PT</button><button data-set="en">EN</button></div>
  </div>
</header>"""
    corpo = construir_corpo(dados, "pt") + construir_corpo(dados, "en")
    rodape = (f'GUNCODE · {e(TEXTO["pt"]["rodape"])} · {e(TEXTO["en"]["rodape"])}'
              f' · <a href="{YOUTUBE}">YouTube @gunfather-org</a>'
              f' · <a href="{FACEBOOK}">Facebook GunfatherOfficial</a>'
              f' · <a href="{MEDIUM}">Medium @gunfather</a>')
    return (f'<!DOCTYPE html>\n<html lang="pt-PT">\n<head>\n<meta charset="utf-8">\n'
            f'<meta name="viewport" content="width=device-width, initial-scale=1">\n'
            f'{favicon}\n'
            f'<title>GunCode - OpenCode Setup Console</title>\n<style>{CSS}</style>\n</head>\n<body>\n'
            f'<div class="wrap">\n{cabecalho}\n{corpo}\n<footer>{rodape}</footer>\n</div>\n'
            f'<script>{JS}</script>\n</body>\n</html>\n')


# --------------------------------------------------------------------------- CLI

def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Gera o dashboard HUD do GunCode em HTML.")
    p.add_argument("--dados", default=str(DADOS))
    p.add_argument("--saida", default=str(SAIDA))
    p.add_argument("--abrir", action="store_true")
    args = p.parse_args(argv)

    origem = Path(args.dados)
    if not origem.is_file():
        print(f"ERRO: dados nao encontrados: {origem}", file=sys.stderr)
        return 1
    try:
        dados = json.loads(origem.read_text(encoding="utf-8-sig"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"ERRO: dados invalidos em {origem}: {exc}", file=sys.stderr)
        return 1

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = saida.with_name(saida.name + ".tmp")
    tmp.write_text(construir_pagina(dados), encoding="utf-8", newline="\n")
    tmp.replace(saida)
    print(f"Dashboard gerado: {saida} ({saida.stat().st_size} bytes)")

    if args.abrir:
        webbrowser.open(saida.resolve().as_uri())
    return 0


if __name__ == "__main__":
    sys.exit(main())
