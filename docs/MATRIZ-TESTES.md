# Matriz de camadas de testes — ir-duas-rendas (baseline A65)

Auditoria quíntupla 15/12/2026. Todas as camadas da matriz canônica
consideradas: evidência automatizada localizada no repo/CI, ou N/A
justificado por superfície inexistente (nunca por improbabilidade), ou
GAP nomeado com dono e prazo. Camada com GAP não é conformidade
declarada (revisão cética A54: auditoria quíntupla 15/12/2026); evidência sem artefato localizável vira GAP (honestidade A65).

| Camada | Estado | Evidência / motivo do N/A / GAP |
|---|---|---|
| Unidade | evidência | pytest em tests/ (finance/validate/build/dashboard) no CI |
| Componente | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: componentes/módulos isolados exercitados pela suite ESP-14 |
| Integração | evidência | build completo + cross-engine DuckDB×Polars e reprodutibilidade comparada no CI |
| Contrato/API | N/A | sem API/backend |
| Sistema | evidência | pipeline CSV → dataset/dashboard/relatório reconstruído no CI |
| E2E/UI | evidência | console silencioso A39 real (scripts/console-check.mjs, Chromium headless com interação) no CI |
| Acessibilidade | evidência | axe-core 4.14.1 + jsdom 27.4.0 no job `axe-elevacao` do CI (`node scripts/axe-check.mjs`, 0 critical/serious) + a11y estática em tests/test_elevacao.py |
| Visual/regressão | evidência | job qa-visual em .github/workflows/ci.yml (check QA visual (axe + desktop/tablet/mobile + console-zero + regressão visual + estados) success no HEAD conferido em 2026-12-22) roda scripts/qa-visual.mjs, que captura desktop, tablet e mobile e compara o screenshot desktop por pixel com tests/visual/baseline-desktop.png, teto de diff de 4,5% em scripts/qa-visual.json; snapshot estrutural versionado segue como complemento |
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
| Pentest | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: pentest de superfície: CSP, sinks (eval/innerHTML), noopener, sub-recurso http e segredo em código |
| Mutação | evidência | mutmut 3.10.0 em src/ir_duas_rendas/finance.py (workflow mutacao.yml semanal + manual, `mutmut run`) |
| Property-based | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: propriedades com semente fixa: invariantes de dados, links internos, ids únicos e roundtrip de formatação pt-BR |
| Snapshot | evidência | metricas.json reconstruído e comparado no CI (reprodutibilidade) |
| Compatibilidade | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: versão declarada (engines/requires-python) conferida contra a versão que o CI realmente executa |
| Dispositivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Responsivo | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: viewport, breakpoints/fluid no CSS e alvo de toque da página principal |
| Offline/PWA | N/A | produto não é PWA instalável (sem manifest/service worker) e não promete uso offline; falha de rede tratada na camada de caos/resiliência quando há fetch |
| Migração/dados | N/A | sem banco de produção; dataset reproduzível a partir dos CSVs |
| Backup/restore | N/A | sem dados persistentes do usuário; dataset reproduzível |
| Caos/resiliência | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: injeção de falha: servidor que trava/recusa, timeout do cliente e recuperação na chamada seguinte |
| Observabilidade | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: SLO/rollback documentados e log sem segredo/PII conferidos por teste |
| Aceitação/UAT | evidência | critérios de aceite e demo no README; revisão do Manoel pós-publicação registrada |
| Regressão | evidência | suíte completa a cada push/PR no CI |
| Smoke/sanidade | evidência | uptime workflow + Scorecard |
| Exploratório | evidência | sessão exploratória da auditoria quíntupla 15/12/2026 |
| i18n | evidência | teste novo ESP-14 2026-12-21 em tests/test_esp14_qa.py rodando no CI: locale pt-BR (moeda/data/fuso America/Sao_Paulo), lang e charset da página |
| Usabilidade | evidência | demo testável; exportação CSV/JSON/texto para o contador |
| Conformidade LGPD | evidência | sem coleta; rendas ficam no navegador; THREAT-MODEL |
| Firmware/HIL | N/A | sem firmware/hardware |

GAPs abertos nesta data: nenhum (resolução ESP-14 2026-12-21; ver seção abaixo).


## Elevação onda 1 — 16/12/2026

- Coverage: coverage.py 7.18.0 no CI (`python -m coverage run -m pytest -q && python -m coverage report`),
  medido 85% em src/ir_duas_rendas, threshold ratchet 85% (= medido, A82) em
  pyproject `[tool.coverage.report] fail_under` (meta ≥90 em subida).
- Frescor: `gerado_em` em data/processed/metricas.json com validade de 180 dias
  conferida em tests/test_elevacao.py — CI falha quando vence.
- innerHTML: ocorrências confirmadas com `esc()` em todo dado interpolado;
  prova executável de payload no job axe; guarda estática na suíte.
- Restante honesto atualizado em 2026-12-22 (frente C1 visual): o texto anterior contradizia a tabela. Screenshot de navegador tem gate pixel real citado na linha Visual/regressão. Pentest, dispositivo, responsivo e i18n constam como evidência nas linhas próprias, sem GAP aberto nesta matriz.

## Resolução ESP-14 QA — 2026-12-21 (ordem do Manoel: tudo integral)

Linhas GAP fechadas nesta passada: 11 (9 com teste novo executando no CI, 1 com evidência real já existente citada na linha, 1 N/A justificado por superfície inexistente). Nenhuma linha virou evidência sem teste executando ou artefato/job citado.
