# Matriz de testes (A65) — ir-duas-rendas

Camadas com evidência ou N/A por superfície inexistente.

| Camada | Estado |
|---|---|
| Unidade | pytest: finance/validate/build/dashboard/fuzz (40+) |
| Componente/integração | build completo + cross-engine DuckDB×Polars no CI |
| Contrato/API | N/A — sem API/backend |
| Sistema/E2E/UI | demo Pages verificada (200, CSP, console 0 local) |
| Acessibilidade | HTML semântico, labels, aria-live no resultado |
| Visual/responsivo | CSS próprio, grade adaptativa, teste de presença |
| Performance/carga | N/A — estático + cálculo local trivial |
| Segurança SAST/DAST/SCA/secret/fuzz | CodeQL, ZAP, pip-audit, Gitleaks A51, TruffleHog, Socket, fuzz CSV |
| Mutação/property | fuzz com entradas hostis; invariantes nos testes de finance |
| Snapshot/regressão | metricas.json reconstruído e comparado no CI |
| Compatibilidade/offline | HTML/CSS/JS puro, sem requisição externa |
| Migração/backup/caos | N/A — sem banco de produção; dataset reproduzível |
| Observabilidade | uptime workflow + Scorecard |
| Aceitação/usabilidade/i18n | pt-BR, exportação CSV/JSON/texto testada |
| LGPD | sem coleta, sem dado pessoal, cálculo no navegador |
| Firmware/HIL | N/A — sem hardware |
