"""Regressao CLS 2026-12-21 (AUD-04): skeleton em fluxo empurrava KPIs.

Erro real: .estado-carregando ocupava ~260px em fluxo antes dos KPIs
e era removido pelo app.js, deslocando main/KPIs: CLS local 0,077
(1440), 0,164 (768), 0,142 (390). Correcao: indicador flutuante fora
do fluxo (position:fixed) + reserva de altura dos blocos dinamicos
(retencao, resultado, grafico SVG 920x260), sem esconder conteudo.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def test_skeleton_fora_do_fluxo():
    css = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")
    assert ".estado-carregando{position:fixed;" in css


def test_blocos_dinamicos_reservam_altura():
    css = (RAIZ / "docs" / "styles.css").read_text(encoding="utf-8")
    assert ".mini{min-height:1.55em}" in css
    assert ".resultado{min-height:5.5rem}" in css
    assert ".grafico{min-height:calc((min(64rem,100vw) - 3.5rem - 2px)*260/920" in css
