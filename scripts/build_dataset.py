#!/usr/bin/env python3
"""Valida, projeta cenários e gera metricas.json + DuckDB."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from ir_duas_rendas.build import build

if __name__ == "__main__":
    m = build()
    print("build OK:", m["agregados"])
