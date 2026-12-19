#!/usr/bin/env python3
"""Gera docs/data.js a partir de metricas.json."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
payload = {
    k: m[k]
    for k in (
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
}
(RAIZ / "docs/data.js").write_text(
    "window.DADOS = " + json.dumps(payload, ensure_ascii=False) + ";\n", encoding="utf-8"
)
print("docs/data.js gerado")
