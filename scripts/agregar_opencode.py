#!/usr/bin/env python3
"""agregar_opencode.py - agregador de referencia: le a base SQLite local do
OpenCode e escreve um JSON no esquema do GunCode.

Campos "core" (saem da base local): janelas, consumo_historico, modelos e
atividade. Campos dependentes do setup (quota, decisoes) ficam neutros: as
quotas/limites do provider nao estao guardados na base local.

Uso:
    python scripts/agregar_opencode.py
    python scripts/agregar_opencode.py --db caminho\\opencode.db --saida dados.json
    python scripts/agregar_opencode.py --dias 14 --fator-go opencode

O "tokens" somado e input + output + reasoning (o cache fica de fora, e
contabilizado a parte pelo provider). "pedidos" conta respostas do assistente
(chamadas ao modelo). "go" agrupa os providers cujo nome comeca pelo prefixo
indicado em --fator-go (por omissao "opencode").
"""
from __future__ import annotations

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path


def iso(ts: datetime) -> str:
    return ts.strftime("%Y-%m-%dT%H:%M:%S")


def achar_db(explicito: str | None) -> Path:
    if explicito:
        return Path(explicito)
    env = os.environ.get("OPENCODE_DB")
    if env:
        return Path(env)
    return Path.home() / ".local" / "share" / "opencode" / "opencode.db"


def abrir(caminho: Path) -> sqlite3.Connection:
    if not caminho.is_file():
        raise SystemExit(f"ERRO: base nao encontrada: {caminho} (usa --db)")
    uri = "file:" + caminho.resolve().as_posix().replace("?", "%3f") + "?mode=ro&immutable=1"
    return sqlite3.connect(uri, uri=True)


def colunas(con: sqlite3.Connection, tabela: str) -> set[str]:
    return {r[1] for r in con.execute(f"pragma table_info({tabela})")}


def ler_mensagens(con: sqlite3.Connection, desde_ms: int) -> list[dict]:
    """Devolve as respostas do assistente desde desde_ms: ts, modelo, tokens, custo."""
    if "session_message" not in {r[0] for r in con.execute(
            "select name from sqlite_master where type='table'")}:
        raise SystemExit("ERRO: tabela session_message em falta (schema nao reconhecido)")
    cols = colunas(con, "session_message")
    col_ts = "time_created" if "time_created" in cols else None
    sql_cols = ", ".join(c for c in ("type", "data", col_ts) if c)
    mensagens = []
    for tipo, data, ts_col in con.execute(f"select {sql_cols} from session_message where type='assistant'"):
        try:
            d = json.loads(data)
        except (TypeError, json.JSONDecodeError):
            continue
        tempo = (d.get("time") or {}).get("created") or ts_col
        if not isinstance(tempo, (int, float)) or tempo < desde_ms:
            continue
        tok = d.get("tokens") or {}
        cache = tok.get("cache") or {}
        total = (int(tok.get("input") or 0) + int(tok.get("output") or 0)
                 + int(tok.get("reasoning") or 0))
        modelo = d.get("model") or {}
        nome = f"{modelo.get('providerID', '?')}/{modelo.get('id', '?')}" if modelo else "?"
        mensagens.append({
            "ts": int(tempo),
            "modelo": nome,
            "provider": str(modelo.get("providerID") or ""),
            "tokens": total,
            "custo": float(d.get("cost") or 0),
            "cache_read": int(cache.get("read") or 0),
            "cache_write": int(cache.get("write") or 0),
        })
    mensagens.sort(key=lambda m: m["ts"])
    return mensagens


def resumo(msgs: list[dict], desde_ms: int, prefixo_go: str, ate_ms: int | None = None) -> dict:
    janela = [m for m in msgs if m["ts"] >= desde_ms and (ate_ms is None or m["ts"] <= ate_ms)]
    por_modelo: dict[str, dict] = {}
    go = {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}}
    for m in janela:
        alvo = por_modelo.setdefault(m["modelo"], {"tokens": 0, "pedidos": 0, "custo": 0.0})
        alvo["tokens"] += m["tokens"]
        alvo["pedidos"] += 1
        alvo["custo"] += m["custo"]
        if m["provider"].startswith(prefixo_go):
            go["tokens"] += m["tokens"]
            go["pedidos"] += 1
            go["custo"] += m["custo"]
            g = go["por_modelo"].setdefault(m["modelo"], {"tokens": 0, "pedidos": 0, "custo": 0.0})
            g["tokens"] += m["tokens"]
            g["pedidos"] += 1
            g["custo"] += m["custo"]
    return {
        "desde": iso(datetime.fromtimestamp(desde_ms / 1000)),
        "tokens": sum(m["tokens"] for m in janela),
        "pedidos": len(janela),
        "custo": round(sum(m["custo"] for m in janela), 4),
        "por_modelo": dict(sorted(por_modelo.items(), key=lambda kv: kv[1]["tokens"], reverse=True)),
        "go": go,
    }


def inicio_dia(agora: datetime) -> datetime:
    return agora.replace(hour=0, minute=0, second=0, microsecond=0)


def inicio_mes(agora: datetime) -> datetime:
    return agora.replace(day=1, hour=0, minute=0, second=0, microsecond=0)


def ms(dt: datetime) -> int:
    return int(dt.timestamp() * 1000)


def construir(con: sqlite3.Connection, dias: int, prefixo_go: str) -> dict:
    agora = datetime.now()
    horizonte = agora - timedelta(days=max(dias + 1, 31))
    msgs = ler_mensagens(con, ms(horizonte))

    janelas = {}
    for nome, desde in (
        ("5h", agora - timedelta(hours=5)),
        ("dia", inicio_dia(agora)),
        ("semana", agora - timedelta(days=7)),
        ("mes", inicio_mes(agora)),
    ):
        janelas[nome] = resumo(msgs, ms(desde), prefixo_go)
    janelas["go_mes"] = janelas["mes"]["go"]

    historico = []
    for atras in range(dias, 0, -1):
        t = inicio_dia(agora) - timedelta(days=atras - 1) - timedelta(seconds=1)
        limite = ms(t)
        historico.append({
            "ts": iso(t),
            "5h": resumo(msgs, ms(t - timedelta(hours=5)), prefixo_go, limite)["tokens"],
            "dia": resumo(msgs, ms(inicio_dia(t)), prefixo_go, limite)["tokens"],
            "semana": resumo(msgs, ms(t - timedelta(days=7)), prefixo_go, limite)["tokens"],
            "mes": resumo(msgs, ms(inicio_mes(t)), prefixo_go, limite)["tokens"],
            "go_mes": resumo(msgs, ms(inicio_mes(t)), prefixo_go, limite)["go"]["tokens"],
        })
    historico.append({
        "ts": iso(agora),
        "5h": janelas["5h"]["tokens"],
        "dia": janelas["dia"]["tokens"],
        "semana": janelas["semana"]["tokens"],
        "mes": janelas["mes"]["tokens"],
        "go_mes": janelas["go_mes"]["tokens"],
    })

    modelos: dict[str, dict] = {}
    for m in msgs:
        alvo = modelos.setdefault(m["modelo"], {"nome": m["modelo"], "tokens": 0, "pedidos": 0, "custo": 0.0})
        alvo["tokens"] += m["tokens"]
        alvo["pedidos"] += 1
        alvo["custo"] += m["custo"]
    lista_modelos = sorted(modelos.values(), key=lambda x: x["tokens"], reverse=True)

    por_dia = []
    for atras in range(dias - 1, -1, -1):
        dia = inicio_dia(agora) - timedelta(days=atras)
        fim = dia + timedelta(days=1)
        n = sum(1 for m in msgs if ms(dia) <= m["ts"] < ms(fim))
        por_dia.append({"dia": dia.strftime("%Y-%m-%d"), "pedidos": n})

    return {
        "versao": 1,
        "gerado_em": iso(agora),
        "snapshot_ts": iso(agora),
        "quota": {
            "ts": iso(agora),
            "modo": "normal",
            "motivos": ["quotas do provider nao estao na base local"],
            "percentuais": {},
            "fontes": {},
            "niveis": {},
            "modelos_subtarefas": [],
            "permitir_go_principal": True,
            "permitir_go_subtarefas": True,
            "paralelismo": 1,
            "pausa": False,
        },
        "janelas": janelas,
        "consumo_historico": historico,
        "modelos": lista_modelos,
        "decisoes": [],
        "atividade": {"por_dia": por_dia, "total": sum(d["pedidos"] for d in por_dia), "dias": dias},
    }


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description="Agrega a base SQLite do OpenCode no esquema JSON do GunCode.")
    p.add_argument("--db", default=None, help="caminho para opencode.db (ou variavel OPENCODE_DB)")
    p.add_argument("--saida", default=None, help="ficheiro JSON de saida (omisso: stdout)")
    p.add_argument("--dias", type=int, default=14, help="dias de atividade e historico (omisso: 14)")
    p.add_argument("--fator-go", default="opencode", help="prefixo do provider tratado como Go (omisso: opencode)")
    args = p.parse_args(argv)

    con = abrir(achar_db(args.db))
    try:
        dados = construir(con, max(2, args.dias), args.fator_go)
    finally:
        con.close()

    texto = json.dumps(dados, ensure_ascii=False, indent=2)
    if args.saida:
        destino = Path(args.saida)
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto + "\n", encoding="utf-8")
        print(f"Dados agregados: {destino} ({destino.stat().st_size} bytes)")
    else:
        print(texto)
    return 0


if __name__ == "__main__":
    sys.exit(main())
