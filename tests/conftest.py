"""Configuração partilhada dos testes do GunCode."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

PROJ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJ / "scripts"))


@pytest.fixture
def projeto() -> Path:
    """Caminho raiz do projeto."""
    return PROJ


@pytest.fixture
def dados_demo() -> dict:
    """Carrega o JSON de demo incluído no repositório."""
    caminho = PROJ / "demo" / "dashboard_dados.json"
    return json.loads(caminho.read_text(encoding="utf-8"))


@pytest.fixture
def dados_demo_minimo() -> dict:
    """Um JSON mínimo válido para testar o gerador de HTML."""
    return {
        "versao": 1,
        "demo": True,
        "gerado_em": "2026-12-13T10:00:00",
        "quota": {
            "ts": "2026-12-13T10:00:00",
            "modo": "normal",
            "motivos": [],
            "percentuais": {"5h": 10.0, "semana": 25.0, "mes": 5.0},
            "fontes": {"5h": "consola", "semana": "consola", "mes": "consola"},
            "niveis": {},
            "modelos_subtarefas": [],
            "permitir_go_principal": True,
            "permitir_go_subtarefas": True,
            "paralelismo": 1,
            "pausa": False,
        },
        "janelas": {
            "5h": {"desde": "2026-12-13T05:00:00", "tokens": 1000, "pedidos": 5, "custo": 0.0,
                   "por_modelo": {"modelo-01": {"tokens": 1000, "pedidos": 5, "custo": 0.0}},
                   "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}}},
            "dia": {"desde": "2026-12-13T00:00:00", "tokens": 5000, "pedidos": 20, "custo": 0.0,
                    "por_modelo": {"modelo-01": {"tokens": 5000, "pedidos": 20, "custo": 0.0}},
                    "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}}},
            "semana": {"desde": "2026-12-06T10:00:00", "tokens": 50000, "pedidos": 100, "custo": 0.0,
                       "por_modelo": {"modelo-01": {"tokens": 50000, "pedidos": 100, "custo": 0.0}},
                       "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}}},
            "mes": {"desde": "2026-12-01T00:00:00", "tokens": 200000, "pedidos": 400, "custo": 0.0,
                    "por_modelo": {"modelo-01": {"tokens": 200000, "pedidos": 400, "custo": 0.0}},
                    "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}}},
        },
        "consumo_historico": [
            {"ts": "2026-12-01T00:00:00", "5h": 1000, "dia": 5000, "semana": 50000, "mes": 200000, "go_mes": 0},
            {"ts": "2026-12-13T10:00:00", "5h": 1000, "dia": 5000, "semana": 50000, "mes": 200000, "go_mes": 0},
        ],
        "modelos": [
            {"nome": "modelo-01", "tokens": 200000, "pedidos": 400, "custo": 0.0},
        ],
        "decisoes": [
            {"ts": "2026-12-13T10:00:00", "modo": "normal", "motivos": ["teste"]},
        ],
        "atividade": {
            "por_dia": [
                {"dia": "2026-12-12", "pedidos": 10},
                {"dia": "2026-12-13", "pedidos": 20},
            ],
            "total": 30,
            "dias": 2,
        },
    }
