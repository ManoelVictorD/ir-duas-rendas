# Matriz de camadas de testes — ir-duas-rendas (baseline A65)

Auditoria quíntupla 15/12/2026. Todas as camadas da matriz canônica
consideradas: evidência automatizada localizada no repo/CI, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou
GAP nomeado com dono e prazo. Camada com GAP não é conformidade
declarada (revisão cética A54: auditoria quíntupla 15/12/2026); evidência sem artefato localizável vira GAP (honestidade A65).

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | pytest em tests/ (finance/validate/build/dashboard) no CI |
| Componente | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Integração | evidência | build completo + cross-engine DuckDB×Polars e reprodutibilidade comparada no CI |
| Contrato/API | N/A | sem API/backend |
| Sistema | evidência | pipeline CSV → dataset/dashboard/relatório reconstruído no CI |
| E2E/UI | evidência | console silencioso A39 real (scripts/console-check.mjs, Chromium headless com interação) no CI |
| Acessibilidade | evidência | axe-core 4.14.1 + jsdom 27.4.0 no job `axe-elevacao` do CI (`node scripts/axe-check.mjs`, 0 critical/serious) + a11y estática em tests/test_elevacao.py |
| Visual/regressão | evidência | snapshot estrutural versionado (tests/snapshot_estrutura.json) conferido em tests/test_elevacao.py; screenshot de navegador segue GAP registrado abaixo |
| Performance | evidência | orçamento de bytes do dashboard (≤24146) em tests/test_elevacao.py (ratchet +15% sobre o medido) |
| Carga | N/A | estático + cálculo local trivial, sem servidor |
| Estresse | N/A | estático + cálculo local trivial, sem servidor |
| Soak | N/A | estático + cálculo local trivial, sem servidor |
| Spike | N/A | estático + cálculo local trivial, sem servidor |
| Segurança SAST | evidência | CodeQL security-extended no CI |
| Segurança DAST | evidência | OWASP ZAP baseline no CI |
| Segurança IAST | N/A | sem runtime instrumentável em produção |
| SCA | evidência | pip-audit + Dependabot + SBOM CycloneDX no CI |
| Secret scan | evidência | Gitleaks (trava A51) + TruffleHog no CI |
| Fuzz | evidência | tests/test_fuzz.py (CSV hostil) na suíte |
| Pentest | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Mutação | evidência | mutmut 3.10.0 em src/ir_duas_rendas/finance.py (workflow mutacao.yml semanal + manual, `mutmut run`) |
| Property-based | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Snapshot | evidência | metricas.json reconstruído e comparado no CI (reprodutibilidade) |
| Compatibilidade | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Dispositivo | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Responsivo | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Offline/PWA | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Migração/dados | N/A | sem banco de produção; dataset reproduzível a partir dos CSVs |
| Backup/restore | N/A | sem dados persistentes do usuário; dataset reproduzível |
| Caos/resiliência | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Observabilidade | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Aceitação/UAT | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | uptime workflow + Scorecard |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 15/12/2026 |
| i18n | GAP | aplicável sem evidência automatizada localizada — dono Pôti, prazo 2026-12-21, re-verificação na auditoria seguinte (regra 23) |
| Usabilidade | evidência | demo testável; exportação CSV/JSON/texto para o contador |
| Conformidade LGPD | evidência | sem coleta; rendas ficam no navegador; THREAT-MODEL |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: Componente, Acessibilidade, Visual/regressão, Performance, Pentest, Mutação, Property-based, Compatibilidade, Dispositivo, Responsivo, Offline/PWA, Caos/resiliência, Observabilidade, Aceitação/UAT, i18n.


## Elevação onda 1 — 16/12/2026

- Coverage: coverage.py 7.18.0 no CI (`python -m coverage run -m pytest -q && python -m coverage report`),
  medido 85% em src/ir_duas_rendas, threshold ratchet 82% em
  pyproject `[tool.coverage.report] fail_under` (margem de ambiente; meta ≥90 em subida).
- Frescor: `gerado_em` em data/processed/metricas.json com validade de 180 dias
  conferida em tests/test_elevacao.py — CI falha quando vence.
- innerHTML: ocorrências confirmadas com `esc()` em todo dado interpolado;
  prova executável de payload no job axe; guarda estática na suíte.
- Restante honesto: screenshot visual de navegador, pentest, dispositivo,
  responsivo, i18n e demais GAPs da tabela seguem abertos com dono/prazo.
