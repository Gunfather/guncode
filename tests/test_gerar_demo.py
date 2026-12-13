"""Testes para scripts/gerar_demo.py — derivação de demo anonimizado."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

PROJ = Path(__file__).resolve().parents[1]
SCRIPT = PROJ / "scripts" / "gerar_demo.py"


@pytest.fixture
def dados_originais() -> dict:
    """Dados de exemplo com nomes reais para anonimizar."""
    return {
        "versao": 1,
        "gerado_em": "2026-12-13T10:00:00",
        "quota": {
            "ts": "2026-12-13T10:00:00",
            "modo": "poupanca",
            "motivos": ["limite atingido"],
            "avisos": ["aviso secreto"],
            "percentuais": {"semana": 80.0, "mes": 45.0},
            "fontes": {"semana": "orcamento(go)"},
            "niveis": {},
            "modelos_subtarefas": ["rota-secreta-01", "rota-secreta-02"],
            "permitir_go_principal": True,
            "permitir_go_subtarefas": False,
            "paralelismo": 2,
            "pausa": False,
        },
        "snapshot_ts": "2026-12-13T09:59:00",
        "janelas": {
            "5h": {
                "desde": "2026-12-13T05:00:00",
                "tokens": 100000,
                "pedidos": 50,
                "custo": 1.50,
                "por_modelo": {
                    "nvidia/modelo-secreto": {"tokens": 100000, "pedidos": 50, "custo": 1.50}
                },
                "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}},
            },
            "mes": {
                "desde": "2026-12-01T00:00:00",
                "tokens": 5000000,
                "pedidos": 1000,
                "custo": 25.0,
                "por_modelo": {
                    "nvidia/modelo-secreto": {"tokens": 5000000, "pedidos": 1000, "custo": 25.0}
                },
                "go": {"tokens": 0, "pedidos": 0, "custo": 0.0, "por_modelo": {}},
            },
        },
        "consumo_historico": [
            {"ts": "2026-12-01T00:00:00", "5h": 10000, "dia": 50000, "semana": 500000, "mes": 5000000, "go_mes": 0},
            {"ts": "2026-12-13T10:00:00", "5h": 100000, "dia": 200000, "semana": 1000000, "mes": 5000000, "go_mes": 0},
        ],
        "modelos": [
            {"nome": "nvidia/modelo-secreto", "tokens": 5000000, "pedidos": 1000, "custo": 25.0},
        ],
        "decisoes": [
            {"ts": "2026-12-13T10:00:00", "modo": "poupanca", "motivos": ["rota-secreta-01 muito usada"]},
        ],
        "atividade": {
            "por_dia": [
                {"dia": "2026-12-12", "pedidos": 100},
                {"dia": "2026-12-13", "pedidos": 900},
            ],
            "total": 1000,
            "dias": 2,
        },
        # Campos que devem ser removidos no demo:
        "setup": {"recolha": {"notas": 500}},
        "gpu": {"segundos_24h": 120},
        "saude": {"sistema": {"registos": 10}},
        "automacoes": [{"nome": "tarefa-secreta"}],
    }


class TestGerarDemo:
    """Testes do derivador de demo."""

    def test_demo_tem_flag_demo(self, dados_originais):
        """O resultado deve ter demo=True."""
        import gerar_demo
        demo = gerar_demo.derivar(dados_originais, 0.73)
        assert demo["demo"] is True

    def test_remove_campos_sensiveis(self, dados_originais):
        """setup, gpu, saude e automacoes não devem aparecer no demo."""
        import gerar_demo
        demo = gerar_demo.derivar(dados_originais, 0.73)
        for campo in ("setup", "gpu", "saude", "automacoes"):
            assert campo not in demo

    def test_remove_avisos(self, dados_originais):
        """O campo 'avisos' da quota deve ser removido."""
        import gerar_demo
        demo = gerar_demo.derivar(dados_originais, 0.73)
        assert "avisos" not in demo["quota"]

    def test_anonimiza_modelos(self, dados_originais):
        """Nomes reais de modelos devem ser substituídos por pseudónimos."""
        import gerar_demo
        demo = gerar_demo.derivar(dados_originais, 0.73)
        texto = json.dumps(demo)
        assert "modelo-secreto" not in texto
        assert "modelo-01" in texto

    def test_anonimiza_rotas(self, dados_originais):
        """Nomes de rotas devem ser substituídos."""
        import gerar_demo
        demo = gerar_demo.derivar(dados_originais, 0.73)
        texto = json.dumps(demo)
        assert "rota-secreta" not in texto
        assert "rota-01" in texto

    def test_escala_valores(self, dados_originais):
        """Tokens e pedidos devem ser escalados pelo fator."""
        import gerar_demo
        fator = 0.5
        demo = gerar_demo.derivar(dados_originais, fator)
        # 100000 * 0.5 = 50000
        assert demo["janelas"]["5h"]["tokens"] == 50000
        assert demo["janelas"]["5h"]["pedidos"] == 25

    def test_desloca_datas(self, dados_originais):
        """As datas devem ser deslocadas para o período neutro."""
        import gerar_demo
        from datetime import datetime
        data_neutra = datetime(2026, 11, 21, 9, 12, 0)
        demo = gerar_demo.derivar(dados_originais, 0.73, data_neutra)
        # gerado_em original: 2026-12-13T10:00:00 → deslocado para 2026-11-21T09:12:00
        assert demo["gerado_em"].startswith("2026-11-21")

    def test_cli_gera_demo(self, dados_originais, tmp_path):
        """Correr via CLI deve criar o ficheiro de saída."""
        origem = tmp_path / "original.json"
        origem.write_text(json.dumps(dados_originais), encoding="utf-8")
        saida = tmp_path / "demo.json"

        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--origem", str(origem), "--saida", str(saida)],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 0, resultado.stderr
        assert saida.is_file()
        demo = json.loads(saida.read_text(encoding="utf-8"))
        assert demo["demo"] is True

    def test_cli_erro_origem_em_falta(self, tmp_path):
        """Se a origem não existir, deve devolver erro."""
        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--origem", str(tmp_path / "nao_existe.json")],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 1
        assert "ERRO" in resultado.stderr

    def test_demo_real_do_repo_e_valido(self, dados_demo):
        """O demo incluído no repo deve ter a estrutura esperada."""
        assert dados_demo.get("demo") is True
        assert "janelas" in dados_demo
        assert "modelos" in dados_demo
        assert "atividade" in dados_demo
        # Não deve conter campos sensíveis
        for campo in ("setup", "gpu", "saude", "automacoes"):
            assert campo not in dados_demo
