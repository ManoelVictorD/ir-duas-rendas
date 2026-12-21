"""E2E front↔back + erro + idempotência — varredura semanal 2026-12-21.

Auditor fullstack/contratos estava defasado. Exercício real do contrato
build (back) -> metricas.json -> docs/data.js (front), caminho de erro
fail-closed e idempotência. Regressão nomeada: renda NaN virava imposto
0,0 silencioso (e inf virava imposto inf; teto PGBL NaN) antes da
correção em finance.py nesta mesma passada.
"""

import hashlib
import json
import math
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from ir_duas_rendas.build import build
from ir_duas_rendas.finance import efeito_pgbl, imposto_mensal, projecao
from ir_duas_rendas.validate import ErroValidacao, validar_tudo

RAIZ = Path(__file__).resolve().parents[1]
CHAVES_FRONT = (
    "versao",
    "gerado_em",
    "agregados",
    "projecoes",
    "parametros",
    "fontes",
    "a_verificar",
    "faixas_estimativa",
    "premissa",
)


def _render() -> None:
    subprocess.run(
        [sys.executable, "scripts/render_dashboard.py"],
        cwd=RAIZ,
        check=True,
        capture_output=True,
        text=True,
    )


def test_e2e_back_para_front_contrato_exato():
    metricas = build()
    _render()
    texto = (RAIZ / "docs/data.js").read_text("utf-8")
    assert texto.startswith("window.DADOS = ")
    front = json.loads(texto.removeprefix("window.DADOS = ").rstrip().removesuffix(";"))
    assert set(front) == set(CHAVES_FRONT)
    for chave in CHAVES_FRONT:
        assert front[chave] == metricas[chave], chave
    app = (RAIZ / "docs/app.js").read_text("utf-8")
    assert "window.DADOS" in app
    index = (RAIZ / "docs/index.html").read_text("utf-8")
    assert index.index('src="data.js"') < index.index('src="app.js"')
    assert front["agregados"]["cenarios"] == len(front["projecoes"])


def test_e2e_erro_fail_closed_e_regressao_nan_inf(tmp_path):
    # Regressão 2026-12-21: NaN/inf nunca viram número silencioso.
    for invalido in (math.nan, math.inf, -math.inf):
        with pytest.raises(ValueError):
            imposto_mensal(invalido)
        with pytest.raises(ValueError):
            imposto_mensal(9600, isencao_mensal=invalido)
        with pytest.raises(ValueError):
            efeito_pgbl(invalido, 100)
        with pytest.raises(ValueError):
            efeito_pgbl(100_000, invalido)
        with pytest.raises(ValueError):
            projecao(
                [{"nome": "A", "renda_mensal": invalido, "meses": 12}],
            )
        with pytest.raises(ValueError):
            projecao(
                [{"nome": "A", "renda_mensal": 4800, "meses": 12}],
                deducoes_anuais=invalido,
            )
    with pytest.raises(ValueError):
        imposto_mensal(-1)
    with pytest.raises(ValueError):
        projecao([])
    # CSV bruto adulterado reprova a validação inteira, sem saída parcial.
    raw = tmp_path / "raw"
    shutil.copytree(RAIZ / "data/raw", raw)
    cenarios = raw / "cenarios.csv"
    linhas = cenarios.read_text("utf-8").splitlines()
    linhas[1] = linhas[1].replace(",4800,", ",-4800,", 1)
    cenarios.write_text("\n".join(linhas) + "\n", "utf-8")
    with pytest.raises(ErroValidacao):
        validar_tudo(raw)


def test_e2e_idempotencia_build_e_render():
    def hashes() -> dict:
        return {
            nome: hashlib.sha256((RAIZ / nome).read_bytes()).hexdigest()
            for nome in ("data/processed/metricas.json", "docs/data.js")
        }

    build()
    _render()
    antes = hashes()
    build()
    _render()
    assert hashes() == antes
