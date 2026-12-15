# Política de Segurança

## Reportar vulnerabilidade

Use o canal privado do GitHub:
https://github.com/ManoelVictorD/ir-duas-rendas/security/advisories/new
(Private Vulnerability Reporting habilitado). Não abra issue pública com
detalhes de exploração antes da correção.

## Escopo

- Demo estática no GitHub Pages (HTML/CSS/JS, sem backend, sem coleta;
  cálculo e exportação acontecem no navegador do visitante).
- Pipeline de dados em Python (validação de CSV, cálculo, build).
- Workflows do GitHub Actions.

## Práticas

- Nenhum segredo no repositório; Gitleaks (histórico completo, config que
  estende o padrão — baseline A51) e TruffleHog com verificação de
  validade no CI; secret scanning + push protection habilitados.
- Dependências auditadas (pip-audit bloqueante), Dependabot alerts +
  security updates com cooldown, dependency review em PRs, SBOM
  CycloneDX, Socket Firewall e OSSF Scorecard.
- SAST com CodeQL (security-extended); workflows auditados com zizmor;
  actions de terceiros fixadas por SHA com `actions.lock`; permissões
  mínimas e `persist-credentials: false`.
- DAST com ZAP baseline (falha em HIGH).
- CSP via meta sem `frame-ancestors` (console silencioso, A39) e
  frame-buster em JS, já que o Pages não permite headers.
- `security.txt` publicado em `/.well-known/security.txt` (A50).
- Parser de CSV endurecido contra entrada hostil, com fuzzing em CI (A46);
  exportação CSV neutraliza injeção de fórmula.
- Resposta a incidentes em `INCIDENT-RESPONSE.md`; matriz de testes em
  `docs/MATRIZ-TESTES.md` (A65).
