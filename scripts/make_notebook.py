#!/usr/bin/env python3
"""Gera notebooks/ir-duas-rendas.ipynb executável (stdlib + pacote)."""

import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def md(s):
    return {"cell_type": "markdown", "metadata": {}, "source": s}


def code(s):
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": s,
    }


nb = {
    "cells": [
        md(
            "# IR Duas Rendas — projeção reproduzível\n\nIsenção até R$ 5 mil por fonte pagadora × ajuste anual somando as fontes, com efeito do PGBL até 31/12/2026. Faixas são estimativa editável, cenários sintéticos declarados."
        ),
        code(
            "import sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path.cwd().parent / 'src'))\nfrom ir_duas_rendas.finance import projecao, exportar_texto\nr = projecao([{'nome':'Emprego','renda_mensal':4800},{'nome':'Freela','renda_mensal':4800}], aporte_pgbl=6000)\nprint(exportar_texto(r))"
        ),
        md(
            "## Grade de cenários sintéticos\n\nReconstrói o dataset e mostra quantos cenários caem na armadilha (retenção zero nas fontes, saldo positivo no ajuste)."
        ),
        code("from ir_duas_rendas.build import build\nm = build()\nprint(m['agregados'])"),
        md(
            "## Limites\n\nNão é apuração oficial: confirme tabela vigente, deduções e enquadramento do PGBL com a contabilidade."
        ),
    ],
    "metadata": {
        "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
        "language_info": {"name": "python", "version": "3.12"},
    },
    "nbformat": 4,
    "nbformat_minor": 5,
}
(RAIZ / "notebooks/ir-duas-rendas.ipynb").write_text(
    json.dumps(nb, ensure_ascii=False, indent=1) + "\n", encoding="utf-8"
)
print("notebook gerado")
