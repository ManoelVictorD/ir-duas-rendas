"""Relatório estático (report/index.html) gerado das métricas, sem JS."""

from __future__ import annotations

import html
import json
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]


def _brl(v) -> str:
    if v is None:
        return "—"
    return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def render() -> Path:
    m = json.loads((RAIZ / "data/processed/metricas.json").read_text("utf-8"))
    a = m["agregados"]
    ex = a["exemplo_duas_4800"]
    linhas = "".join(
        "<tr>"
        f"<td>{html.escape(p['rotulo'])}</td>"
        f"<td>{_brl(p['fonte_a_mensal'])}</td><td>{_brl(p['fonte_b_mensal'])}</td>"
        f"<td>{_brl(p['retencao_total_fontes'])}</td>"
        f"<td>{_brl(p['imposto_ajuste_sem_pgbl'])}</td>"
        f"<td><strong>{_brl(p['saldo_ajuste_sem_pgbl'])}</strong></td>"
        f"<td>{'sim' if p['armadilha_duas_rendas'] else 'não'}</td></tr>"
        for p in m["projecoes"]
    )
    doc = f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src 'self' data:; base-uri 'none'; form-action 'none'">
<title>IR Duas Rendas — relatório</title>
<style>
body{{font-family:Georgia,serif;background:#f4f1de;color:#22223b;margin:0}}
header{{background:#5b2333;color:#f4f1de;padding:2.5rem 1.25rem}}
header h1{{margin:0;font-size:2.2rem}} header h1 span{{color:#e0a458}}
main{{max-width:64rem;margin:0 auto;padding:1.5rem 1.25rem 3rem}}
table{{border-collapse:collapse;width:100%;font-size:.9rem;margin:1rem 0;background:#fffdf4}}
th{{background:#5b2333;color:#fff;text-align:left;padding:.5rem}}
td{{border-bottom:1px solid #d8cfb8;padding:.45rem .5rem}}
.kpis{{display:flex;gap:1rem;flex-wrap:wrap}}
.kpi{{border:2px solid #5b2333;padding:1rem;min-width:10rem;background:#fffdf4}}
.kpi b{{font-size:1.7rem;display:block}}
.aviso{{border-left:6px solid #b23a48;background:#fdf0ec;padding:1rem}}
</style>
</head>
<body>
<header><h1>IR <span>Duas Rendas</span></h1>
<p>A isenção até R$ 5 mil é por fonte pagadora. Somando as fontes no
ajuste anual, quem parecia isento pode ter imposto a pagar — e o prazo
do PGBL fecha em 31/12/2026. Foto de {html.escape(m["gerado_em"])},
cenários sintéticos e faixas de estimativa editáveis.</p></header>
<main>
<section class="kpis">
<div class="kpi"><b>{a["cenarios"]}</b>cenários sintéticos projetados</div>
<div class="kpi"><b>{a["cenarios_armadilha"]}</b>na armadilha (retenção zero, ajuste positivo)</div>
<div class="kpi"><b>{_brl(ex["saldo_ajuste_sem_pgbl"])}</b>saldo estimado do exemplo 2× R$ 4.800 sem PGBL</div>
<div class="kpi"><b>{_brl(ex["economia_pgbl"])}</b>economia estimada do PGBL nesse exemplo</div>
</section>
<h2>Grade de cenários sintéticos</h2>
<table><thead><tr><th>Cenário</th><th>Fonte A/mês</th><th>Fonte B/mês</th>
<th>Retenção nas fontes</th><th>Imposto do ajuste</th><th>Saldo</th>
<th>Armadilha</th></tr></thead><tbody>{linhas}</tbody></table>
<div class="aviso"><h3>Leitura honesta</h3>
<p>As faixas são parâmetros de estimativa editáveis, não tabela oficial
reproduzida. Deduções, dependentes, 13º e enquadramento do PGBL mudam
o resultado: confirme com a sua contabilidade antes de decidir.</p></div>
<p>Dataset v{html.escape(m["versao"])} · gerado em
{html.escape(m["gerado_em"])} · reproduzível com
<code>python scripts/build_dataset.py</code>.</p>
</main>
</body>
</html>
"""
    destino = RAIZ / "report" / "index.html"
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(doc, encoding="utf-8")
    return destino
