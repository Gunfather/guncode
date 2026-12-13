"""Testes para scripts/agregar_opencode.py — agregador da base SQLite."""
from __future__ import annotations

import json
import sqlite3
import subprocess
import sys
from pathlib import Path

import pytest

PROJ = Path(__file__).resolve().parents[1]
SCRIPT = PROJ / "scripts" / "agregar_opencode.py"


def criar_db_teste(caminho: Path) -> None:
    """Cria uma base SQLite mínima no schema esperado pelo agregador."""
    con = sqlite3.connect(caminho)
    con.execute("""
        CREATE TABLE session_message (
            id TEXT PRIMARY KEY,
            session_id TEXT,
            type TEXT,
            data TEXT,
            time_created INTEGER
        )
    """)
    # Inserir uma mensagem de assistente de teste
    import time
    agora_ms = int(time.time() * 1000)
    dados = json.dumps({
        "time": {"created": agora_ms},
        "model": {"providerID": "nvidia", "id": "modelo-teste"},
        "tokens": {"input": 100, "output": 50, "reasoning": 10, "cache": {"read": 0, "write": 0}},
        "cost": 0.001,
    })
    con.execute(
        "INSERT INTO session_message (id, session_id, type, data, time_created) VALUES (?, ?, ?, ?, ?)",
        ("msg-1", "ses-1", "assistant", dados, agora_ms),
    )
    con.commit()
    con.close()


class TestAgregarOpencode:
    """Testes do agregador."""

    def test_erro_base_em_falta(self, tmp_path):
        """Se a base não existir, deve devolver erro claro."""
        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(tmp_path / "nao_existe.db")],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode != 0
        assert "ERRO" in resultado.stderr or "nao encontrada" in resultado.stderr

    def test_agrega_base_teste(self, tmp_path):
        """Deve conseguir agregar uma base SQLite de teste."""
        db = tmp_path / "teste.db"
        criar_db_teste(db)
        saida = tmp_path / "dados.json"

        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(db), "--saida", str(saida), "--dias", "2"],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 0, resultado.stderr
        assert saida.is_file()

        dados = json.loads(saida.read_text(encoding="utf-8"))
        assert "janelas" in dados
        assert "modelos" in dados
        assert "atividade" in dados
        assert "quota" in dados
        assert dados["versao"] == 1

    def test_estrutura_janelas(self, tmp_path):
        """As janelas devem ter as chaves esperadas."""
        db = tmp_path / "teste.db"
        criar_db_teste(db)
        saida = tmp_path / "dados.json"

        subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(db), "--saida", str(saida), "--dias", "2"],
            capture_output=True, text=True, cwd=PROJ, check=True,
        )
        dados = json.loads(saida.read_text(encoding="utf-8"))
        for janela in ("5h", "dia", "semana", "mes"):
            assert janela in dados["janelas"]
            assert "tokens" in dados["janelas"][janela]
            assert "pedidos" in dados["janelas"][janela]
            assert "go" in dados["janelas"][janela]

    def test_modelo_aparece_nos_resultados(self, tmp_path):
        """O modelo da mensagem de teste deve aparecer nos modelos."""
        db = tmp_path / "teste.db"
        criar_db_teste(db)
        saida = tmp_path / "dados.json"

        subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(db), "--saida", str(saida), "--dias", "2"],
            capture_output=True, text=True, cwd=PROJ, check=True,
        )
        dados = json.loads(saida.read_text(encoding="utf-8"))
        nomes = [m["nome"] for m in dados["modelos"]]
        assert any("modelo-teste" in n for n in nomes)

    def test_quota_neutra(self, tmp_path):
        """A quota deve ficar neutra (modo normal) porque não está na base local."""
        db = tmp_path / "teste.db"
        criar_db_teste(db)
        saida = tmp_path / "dados.json"

        subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(db), "--saida", str(saida), "--dias", "2"],
            capture_output=True, text=True, cwd=PROJ, check=True,
        )
        dados = json.loads(saida.read_text(encoding="utf-8"))
        assert dados["quota"]["modo"] == "normal"
        assert "nao estao na base local" in " ".join(dados["quota"]["motivos"])

    def test_saida_stdout(self, tmp_path):
        """Sem --saida deve imprimir JSON no stdout."""
        db = tmp_path / "teste.db"
        criar_db_teste(db)

        resultado = subprocess.run(
            [sys.executable, str(SCRIPT), "--db", str(db), "--dias", "2"],
            capture_output=True, text=True, cwd=PROJ,
        )
        assert resultado.returncode == 0
        dados = json.loads(resultado.stdout)
        assert "janelas" in dados
