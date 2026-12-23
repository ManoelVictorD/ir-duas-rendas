"""Regressao CLS 2026-12-23 (AUD-04): estado inicial so no JavaScript.

Erro real: o cabecalho trazia "dataset" e data vazia; ao preencher
"dataset v1.0.0" e "gerado em 15/12/2026", a linha meta quebrava para
mais uma linha e empurrava main e KPIs 21,06 px: CLS local 0,102 em
430 px e 0,067 em 320 px, acima do orcamento de 0,1. Correcao:
estado inicial pre-renderizado no HTML (meta, KPIs, retencoes e
resultados com os valores padrao), identico ao que o app.js escreve;
o conteudo existe sem JavaScript e nada muda de altura na montagem.
"""

from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs" / "index.html").read_text(encoding="utf-8")


def test_meta_pre_renderizada():
    assert '<span id="versao">dataset v1.0.0</span>' in HTML
    assert '<span id="gerado">gerado em 15/12/2026</span>' in HTML


def test_kpis_pre_renderizados():
    assert '<div class="n" id="kpi-cenarios">18</div>' in HTML
    assert '<div class="n" id="kpi-armadilha">10</div>' in HTML
    assert 'id="kpi-exemplo">R$&nbsp;9.270,00</div>' in HTML
    assert 'id="kpi-pgbl">R$&nbsp;1.350,00</div>' in HTML


def test_resultados_pre_renderizados():
    assert 'id="ret-a">Retenção estimada: R$&nbsp;0,00' in HTML
    assert 'id="ret-b">Retenção estimada: R$&nbsp;0,00' in HTML
    assert 'id="resultado" class="resultado" aria-live="polite">Renda anual' in HTML
    assert 'id="resultado-pgbl" class="resultado">Aporte de' in HTML
