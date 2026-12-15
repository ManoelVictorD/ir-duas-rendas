# Arquitetura

```
data/raw/*.csv ──► validate.py (schema, natureza declarada, fuzz-friendly)
                ──► finance.py (retenção por fonte × ajuste, PGBL, exportação)
                ──► build.py (DuckDB + Polars cross-check)
                ──► data/processed/metricas.json + projecoes.csv + irduas.duckdb
                ──► docs/data.js (render_dashboard.py) ──► GitHub Pages
                ──► report/index.html (render_report.py, sem JS)
```

- Sem backend, sem coleta: a demo calcula e exporta no navegador.
- CSP `default-src 'none'`; dados gerados, nunca digitados na demo.
- CI reconstrói o dataset e exige igualdade com o `metricas.json`.
