#!/usr/bin/env python3
"""Cross-engine DuckDB x Polars sobre metricas.json."""

import json
from pathlib import Path
import duckdb
import polars as pl

RAIZ = Path(__file__).resolve().parents[1]
m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
df = pl.DataFrame(m["projecoes"])
con = duckdb.connect(":memory:")
con.register("proj", df.to_arrow())
top = con.execute(
    "SELECT rotulo, saldo_ajuste_sem_pgbl FROM proj ORDER BY saldo_ajuste_sem_pgbl DESC LIMIT 3"
).fetchall()
print("Maiores saldos (DuckDB):", top)
print("Mediana do saldo (Polars):", df["saldo_ajuste_sem_pgbl"].median())
assert top[0][1] == m["agregados"]["maior_saldo_sem_pgbl"]
print("cross-engine OK")
