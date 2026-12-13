#!/usr/bin/env python3
"""gerar_demo.py - deriva um conjunto de dados demo a partir dos teus reais.

Le um JSON no formato do dashboard do Setup Master e anonimiza-o:
  - remove caminhos, IDs e campos pessoais (setup, gpu, saude, automacoes)
  - substitui rotas internas e nomes de modelos por pseudonimos
  - desloca todas as datas para um periodo neutro
  - escala tokens, pedidos e custo por um fator fixo

O resultado e um JSON estatico, pronto a commitar num repo publico.

Uso:
    python scripts/gerar_demo.py --origem "D:\\caminho\\dashboard_dados.json"
    python scripts/gerar_demo.py --origem ... --saida demo/dashboard_dados.json --fator 0.73
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import date, datetime, timedelta
from pathlib import Path

PROJ = Path(__file__).resolve().parents[1]
SAIDA = PROJ / "demo" / "dashboard_dados.json"
FATOR = 0.73
CAMPOS_JANELA = ("5h", "dia", "semana", "mes", "go_mes")
CAMPOS_ESCALADOS = ("tokens", "pedidos")


def _data_neutra() -> datetime:
    """Data ficticia relativa: hoje - 22 dias, para o demo nao envelhecer."""
    return (datetime.now() - timedelta(days=22)).replace(
        hour=9, minute=12, second=0, microsecond=0)


def _escalar(valor, fator: float):
    if isinstance(valor, (int, float)):
        return int(round(valor * fator))
    return valor


def _deslocar(ts, delta: timedelta):
    if not isinstance(ts, str) or not ts:
        return ts
    try:
        return (datetime.fromisoformat(ts) + delta).isoformat(timespec="seconds")
    except ValueError:
        return ts


def _resumo_janela(janela: dict, fator: float) -> dict:
    novo = dict(janela)
    for campo in CAMPOS_ESCALADOS:
        novo[campo] = _escalar(novo.get(campo), fator)
    novo["custo"] = round(float(janela.get("custo") or 0) * fator, 2)
    novo["por_modelo"] = {
        modelo: {**dados, "tokens": _escalar(dados.get("tokens"), fator),
                 "pedidos": _escalar(dados.get("pedidos"), fator)}
        for modelo, dados in (janela.get("por_modelo") or {}).items()
    }
    if isinstance(janela.get("go"), dict):
        novo["go"] = _resumo_janela(janela["go"], fator)
    return novo


def _anonimizar(demo: dict) -> None:
    """Troca nomes reais de modelos por pseudonimos estaveis (modelo-01...)."""
    nomes: list[str] = []
    for janela in (demo.get("janelas") or {}).values():
        nomes.extend((janela.get("por_modelo") or {}).keys())
        if isinstance(janela.get("go"), dict):
            nomes.extend((janela["go"].get("por_modelo") or {}).keys())
    nomes.extend(m.get("nome") for m in (demo.get("modelos") or []) if m.get("nome"))
    mapa = {nome: f"modelo-{i:02d}" for i, nome in enumerate(dict.fromkeys(nomes), start=1)}

    def traduzir(agregado: dict) -> dict:
        agregado["por_modelo"] = {
            mapa.get(nome, nome): dados for nome, dados in (agregado.get("por_modelo") or {}).items()
        }
        return agregado

    for janela in (demo.get("janelas") or {}).values():
        traduzir(janela)
        if isinstance(janela.get("go"), dict):
            traduzir(janela["go"])
    demo["modelos"] = [{**m, "nome": mapa.get(m.get("nome"), m.get("nome"))}
                       for m in (demo.get("modelos") or [])]


def _substituir_strings(obj, mapa: dict[str, str]):
    """Substitui nomes reais por pseudonimos em todas as strings do demo."""
    if isinstance(obj, dict):
        return {chave: _substituir_strings(valor, mapa) for chave, valor in obj.items()}
    if isinstance(obj, list):
        return [_substituir_strings(valor, mapa) for valor in obj]
    if isinstance(obj, str):
        for antigo, novo in mapa.items():
            obj = obj.replace(antigo, novo)
    return obj


def derivar(original: dict, fator: float, data_neutra: datetime | None = None) -> dict:
    if data_neutra is None:
        data_neutra = _data_neutra()
    try:
        gerado = datetime.fromisoformat(original.get("gerado_em") or "")
    except ValueError:
        gerado = None
    delta = data_neutra - gerado if gerado else timedelta(0)

    demo = {
        "versao": original.get("versao", 1),
        "demo": True,
        "gerado_em": (gerado + delta if gerado else data_neutra).isoformat(timespec="seconds"),
    }

    quota = dict(original.get("quota") or {})
    quota.pop("avisos", None)
    rotas = {nome: f"rota-{i:02d}" for i, nome in enumerate(
        dict.fromkeys(quota.get("modelos_subtarefas") or []), start=1)}
    if rotas:
        quota["modelos_subtarefas"] = [rotas[nome] for nome in quota["modelos_subtarefas"]]
    quota["ts"] = _deslocar(quota.get("ts"), delta)
    demo["quota"] = quota
    demo["snapshot_ts"] = _deslocar(original.get("snapshot_ts"), delta)

    demo["janelas"] = {
        janela: _resumo_janela(dados or {}, fator)
        for janela, dados in (original.get("janelas") or {}).items()
    }

    demo["consumo_historico"] = [
        {
            **ponto,
            "ts": _deslocar(ponto.get("ts"), delta),
            **{campo: _escalar(ponto.get(campo, 0), fator) for campo in CAMPOS_JANELA},
        }
        for ponto in (original.get("consumo_historico") or [])
    ]

    demo["modelos"] = [
        {**modelo, "tokens": _escalar(modelo.get("tokens"), fator),
         "pedidos": _escalar(modelo.get("pedidos"), fator)}
        for modelo in (original.get("modelos") or [])
    ]

    demo["decisoes"] = [
        {**decisao, "ts": _deslocar(decisao.get("ts"), delta)}
        for decisao in (original.get("decisoes") or [])
    ]

    atividade = original.get("atividade") or {}
    por_dia = atividade.get("por_dia") or []
    if por_dia:
        ultimo = date.fromisoformat(por_dia[-1]["dia"])
        deslocamento = (data_neutra.date() - ultimo).days
        demo["atividade"] = {
            "por_dia": [
                {"dia": (date.fromisoformat(item["dia"]) + timedelta(days=deslocamento)).isoformat(),
                 "pedidos": _escalar(item.get("pedidos", 0), fator)}
                for item in por_dia
            ],
            "total": _escalar(atividade.get("total", 0), fator),
            "dias": atividade.get("dias", len(por_dia)),
        }
    _anonimizar(demo)
    if rotas:
        demo = _substituir_strings(demo, rotas)
    return demo


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(errors="replace")
        except (AttributeError, OSError):
            pass

    p = argparse.ArgumentParser(description="Deriva um demo anonimizado a partir dos dados reais.")
    p.add_argument("--origem", required=True, help="dashboard_dados.json de origem")
    p.add_argument("--saida", default=str(SAIDA))
    p.add_argument("--fator", type=float, default=FATOR, help="fator de escala de tokens, pedidos e custo")
    p.add_argument("--data-neutra", help="ISO da data ficticia (omissao: hoje - 22 dias)")
    args = p.parse_args(argv)

    origem = Path(args.origem)
    if not origem.is_file():
        print(f"ERRO: origem nao encontrada: {origem}", file=sys.stderr)
        return 1
    original = json.loads(origem.read_text(encoding="utf-8"))
    data_neutra = datetime.fromisoformat(args.data_neutra) if args.data_neutra else None
    demo = derivar(original, args.fator, data_neutra)

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    tmp = saida.with_name(saida.name + ".tmp")
    tmp.write_text(json.dumps(demo, ensure_ascii=False, indent=2) + "\n",
                   encoding="utf-8", newline="\n")
    tmp.replace(saida)
    print(f"Demo gerado: {saida}")
    print(f"Janelas: {', '.join(demo['janelas'])} | modelos: {len(demo['modelos'])} | "
          f"dias de atividade: {len(demo.get('atividade', {}).get('por_dia', []))}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
