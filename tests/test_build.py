import json
from pathlib import Path
from ir_duas_rendas.build import build

RAIZ = Path(__file__).resolve().parents[1]


def test_build_reproduzivel():
    m1 = build()
    texto1 = (RAIZ / "data/processed/metricas.json").read_text("utf-8")
    m2 = build()
    assert m1["agregados"] == m2["agregados"]
    assert texto1 == (RAIZ / "data/processed/metricas.json").read_text("utf-8")


def test_agregados_armadilha():
    m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
    assert m["agregados"]["cenarios"] == 18
    assert m["agregados"]["cenarios_armadilha"] >= 5
    ex = m["agregados"]["exemplo_duas_4800"]
    assert ex["retencao_total_fontes"] == 0
    assert ex["saldo_ajuste_sem_pgbl"] > 0
    assert ex["economia_pgbl"] > 0


def test_hashes_presentes():
    m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
    assert set(m["hashes_raw_sha256"]) >= {"cenarios.csv", "parametros.csv"}


def test_projecoes_csv_gerado():
    assert (RAIZ / "data/processed/projecoes.csv").exists()
