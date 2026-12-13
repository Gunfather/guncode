"""Testes para scripts/dashboard_html.py — gerador do HUD HTML."""
from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

import pytest

PROJ = Path(__file__).resolve().parents[1]
SCRIPT = PROJ / "scripts" / "dashboard_html.py"


class TestDashboardHtml:
    """Testes do gerador de HTML."""

    def test_gera_html_valido(self, dados_demo_minimo, tmp_path):
        """O HTML gerado deve conter DOCTYPE e estrutura básica."""
        import dashboard_html
        html = dashboard_html.construir_pagina(dados_demo_minimo)
        assert html.startswith("<!DOCTYPE html>")
        assert "<html" in html
        assert "</html>" in html
        assert "GunCode" in html

    def test_tem_ambas_linguas(self, dados_demo_minimo):
        """O HTML deve ter conteúdo em PT e EN."""
        import dashboard_html
        html = dashboard_html.construir_pagina(dados_demo_minimo)
        assert 'data-lang="pt"' in html
        assert 'data-lang="en"' in html
        assert "CONSOLA DE SETUP" in html  # PT
        assert "SETUP CONSOLE" in html     # EN

    def test_tem_seccoes_principais(self, dados_demo_minimo):
        """Deve conter as secções principais do HUD (PT e EN)."""
        import dashboard_html
        html = dashboard_html.construir_pagina(dados_demo_minimo)
        html_upper = html.upper()
        # Secções que devem existir (aparecem em PT e/ou EN)
        for termo in ["MODE", "CONSUMPTION BY WINDOW", "TOP MODELS", "ACTIVITY", "RECENT ROUTING"]:
            assert termo in html_upper, f"Falta a secção: {termo}"
        # A quota aparece na faixa do modo (não como painel separado)
        assert "5H WINDOW" in html_upper or "JANELA 5H" in html_upper

    def test_badge_demo(self, dados_demo_minimo):
        """Com demo=True deve mostrar badge DEMO."""
        import dashboard_html
        html = dashboard_html.construir_pagina(dados_demo_minimo)
        assert "DEMO" in html

    def test_badge_local(self, dados_demo_minimo):
        """Com demo=False deve mostrar badge LOCAL."""
        import dashboard_html
        dados = dict(dados_demo_minimo)
        dados["demo"] = False
        html = dashboard_html.construir_pagina(dados)
        assert "LOCAL" in html
        assert "DEMO" not in html.split("badge")[1].split(">")[0] if "badge" in html else True

    def test_cli_gera_ficheiro(self, dados_demo_minimo, tmp_path):
        """Correr o script via CLI deve criar o ficheiro de saída."""
        dados_path = tmp_path / "dados.json"
        dados_path.write_text(json.dumps(dados_demo_minimo), encoding="utf-8")
        saida = tmp_path / "out.html"

        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--dados", str(dados_path), "--saida", str(saida)],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 0, resultado.stderr
        assert saida.is_file()
        conteudo = saida.read_text(encoding="utf-8")
        assert "<!DOCTYPE html>" in conteudo

    def test_cli_erro_dados_em_falta(self, tmp_path):
        """Se o ficheiro de dados não existir, deve devolver erro."""
        saida = tmp_path / "out.html"
        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--dados", str(tmp_path / "nao_existe.json"), "--saida", str(saida)],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 1
        assert "ERRO" in resultado.stderr

    def test_cli_erro_json_invalido(self, tmp_path):
        """Se o JSON for inválido, deve devolver erro."""
        dados_path = tmp_path / "dados.json"
        dados_path.write_text("{ isto nao e json", encoding="utf-8")
        saida = tmp_path / "out.html"

        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--dados", str(dados_path), "--saida", str(saida)],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 1
        assert "ERRO" in resultado.stderr

    def test_formatacao_tokens(self):
        """fmt_tokens deve formatar corretamente."""
        import dashboard_html as d
        assert d.fmt_tokens(500, "pt") == "500"
        assert d.fmt_tokens(1500, "pt") == "1,5k"
        assert d.fmt_tokens(2_500_000, "pt") == "2,50M"
        assert d.fmt_tokens(1500, "en") == "1.5k"

    def test_formatacao_percentagem(self):
        """fmt_pct deve formatar corretamente."""
        import dashboard_html as d
        assert d.fmt_pct(50, "pt") == "50%"
        assert d.fmt_pct(12.5, "pt") == "12,5%"
        assert d.fmt_pct(None, "pt") == "?"

    def test_classe_modo(self):
        """classe_modo deve normalizar modos válidos."""
        import dashboard_html as d
        assert d.classe_modo("normal") == "normal"
        assert d.classe_modo("poupanca") == "poupanca"
        assert d.classe_modo("critico") == "critico"
        assert d.classe_modo("paragem") == "paragem"
        assert d.classe_modo("desconhecido") == "normal"

    def test_anel_gera_svg(self):
        """anel deve gerar um SVG válido."""
        import dashboard_html as d
        svg = d.anel("TESTE", 50, "#fff", "detalhe", "pt")
        assert "<svg" in svg
        assert "</svg>" in svg
        assert "50%" in svg
        assert "TESTE" in svg

    def test_sparkline_vazia(self):
        """sparkline com menos de 2 pontos deve devolver placeholder."""
        import dashboard_html as d
        resultado = d.sparkline([1], "#fff", "x", "pt")
        assert "vazio" in resultado

    def test_sparkline_normal(self):
        """sparkline com dados deve gerar SVG."""
        import dashboard_html as d
        resultado = d.sparkline([1, 2, 3, 4, 5], "#fff", "x", "pt")
        assert "<svg" in resultado
        assert "polyline" in resultado

    def test_usa_dados_demo_reais(self, dados_demo, tmp_path):
        """O script deve conseguir gerar HTML a partir do demo real do repo."""
        import dashboard_html
        html = dashboard_html.construir_pagina(dados_demo)
        assert "<!DOCTYPE html>" in html
        assert len(html) > 10_000  # deve ser um HTML substantial
