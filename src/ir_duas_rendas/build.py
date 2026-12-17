"""Build reproduzível: valida CSVs, projeta cenários sintéticos com
DuckDB + Polars (cross-check que quebra o build) e gera
data/processed/ + metricas.json.

Um comando:  python scripts/build_dataset.py
"""

from __future__ import annotations

import csv
import hashlib
import json
from pathlib import Path

from . import __version__
from .finance import FAIXAS_ESTIMATIVA, projecao
from .validate import validar_tudo

RAIZ = Path(__file__).resolve().parents[2]
RAW = RAIZ / "data" / "raw"
PROCESSED = RAIZ / "data" / "processed"


def _projecoes(dados: dict) -> list[dict]:
    saida = []
    for c in dados["cenarios.csv"]:
        meses = int(float(c["meses"]))
        r = projecao(
            [
                {"nome": "Fonte A", "renda_mensal": float(c["fonte_a_mensal"]), "meses": meses},
                {"nome": "Fonte B", "renda_mensal": float(c["fonte_b_mensal"]), "meses": meses},
            ],
            aporte_pgbl=float(c["aporte_pgbl"]),
        )
        saida.append(
            {
                "rotulo": c["rotulo"],
                "natureza": c["natureza"],
                "fonte_a_mensal": float(c["fonte_a_mensal"]),
                "fonte_b_mensal": float(c["fonte_b_mensal"]),
                "meses": meses,
                "aporte_pgbl": float(c["aporte_pgbl"]),
                "renda_anual_total": r["renda_anual_total"],
                "retencao_total_fontes": r["retencao_total_fontes"],
                "imposto_ajuste_sem_pgbl": r["imposto_ajuste_sem_pgbl"],
                "saldo_ajuste_sem_pgbl": r["saldo_ajuste_sem_pgbl"],
                "dedutivel_pgbl": r["pgbl"]["dedutivel"],
                "economia_pgbl": r["economia_pgbl"],
                "saldo_ajuste_com_pgbl": r["saldo_ajuste_com_pgbl"],
                "armadilha_duas_rendas": r["armadilha_duas_rendas"],
                "todas_isentas_na_fonte": r["todas_isentas_na_fonte"],
            }
        )
    saida.sort(key=lambda s: s["rotulo"])
    return saida


def _cross_check(projecoes: list[dict], dados: dict) -> dict:
    import duckdb
    import polars as pl

    df = pl.DataFrame(projecoes)
    con = duckdb.connect(":memory:")
    con.register("proj", df.to_arrow())
    n_armadilha_duck, maior_saldo_duck, soma_economia_duck = con.execute(
        "SELECT (SELECT count(*) FROM proj WHERE armadilha_duas_rendas), "
        "(SELECT max(saldo_ajuste_sem_pgbl) FROM proj), "
        "(SELECT round(sum(economia_pgbl), 2) FROM proj)"
    ).fetchall()[0]
    n_armadilha_pl = int(df.filter(pl.col("armadilha_duas_rendas")).height)
    if n_armadilha_duck != n_armadilha_pl:
        raise RuntimeError("DuckDB e Polars divergem na contagem da armadilha")
    if abs(float(df["saldo_ajuste_sem_pgbl"].max()) - maior_saldo_duck) > 1e-9:
        raise RuntimeError("DuckDB e Polars divergem no maior saldo")
    exemplo = next(p for p in projecoes if p["rotulo"] == "duas-fontes-4800")
    return {
        "cenarios": len(projecoes),
        "cenarios_armadilha": n_armadilha_duck,
        "maior_saldo_sem_pgbl": maior_saldo_duck,
        "soma_economia_pgbl_grade": soma_economia_duck,
        "itens_a_verificar": len(dados["a_verificar.csv"]),
        "exemplo_duas_4800": {
            "retencao_total_fontes": exemplo["retencao_total_fontes"],
            "imposto_ajuste_sem_pgbl": exemplo["imposto_ajuste_sem_pgbl"],
            "saldo_ajuste_sem_pgbl": exemplo["saldo_ajuste_sem_pgbl"],
            "economia_pgbl": exemplo["economia_pgbl"],
            "saldo_ajuste_com_pgbl": exemplo["saldo_ajuste_com_pgbl"],
        },
    }


def build(gerado_em: str = "2026-12-15") -> dict:
    dados = validar_tudo(RAW)
    projecoes = _projecoes(dados)
    agregados = _cross_check(projecoes, dados)
    PROCESSED.mkdir(parents=True, exist_ok=True)

    import duckdb

    db_path = PROCESSED / "irduas.duckdb"
    if db_path.exists():
        db_path.unlink()
    con = duckdb.connect(str(db_path))
    for nome in ("cenarios", "parametros", "fontes", "a_verificar"):
        # nome vem de tupla fixa e o caminho é local do pipeline (sem
        # entrada externa): não há vetor de injeção aqui.
        con.execute(
            f"CREATE TABLE {nome} AS SELECT * FROM "  # noqa: S608
            f"read_csv_auto('{RAW / (nome + '.csv')}', header=true)"
        )
    con.close()

    with open(PROCESSED / "projecoes.csv", "w", newline="", encoding="utf-8") as fh:
        campos = list(projecoes[0].keys())
        w = csv.DictWriter(fh, fieldnames=campos, lineterminator="\n")
        w.writeheader()
        w.writerows(projecoes)

    hashes = {
        nome: hashlib.sha256((RAW / nome).read_bytes()).hexdigest()
        for nome in sorted(p.name for p in RAW.glob("*.csv"))
    }
    metricas = {
        "dataset": "ir-duas-rendas",
        "versao": __version__,
        "gerado_em": gerado_em,
        "premissa": "isenção até R$ 5.000/mês por fonte pagadora; prazo do PGBL em 31/12/2026",
        "faixas_estimativa": FAIXAS_ESTIMATIVA,
        "agregados": agregados,
        "projecoes": projecoes,
        "parametros": dados["parametros.csv"],
        "fontes": dados["fontes.csv"],
        "a_verificar": dados["a_verificar.csv"],
        "hashes_raw_sha256": hashes,
    }
    (PROCESSED / "metricas.json").write_text(
        json.dumps(metricas, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8"
    )
    return metricas
