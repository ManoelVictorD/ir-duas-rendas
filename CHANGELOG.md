# Changelog

## Não lançado

- Fechamento da auditoria quíntupla de 2026-12-25: o console-check passa a
  esperar o Chromium encerrar antes de remover o perfil temporário, com
  novas tentativas de remoção, corrigindo a falha ENOTEMPTY do CI sem
  afrouxar o gate de console silencioso. Texto de produto enxutado para
  voltar ao budget de performance vigente, sem elevar o teto.
- Hash de fontes.csv em metricas.json regenerado após a troca de
  pontuação na fonte, fechando a reprodutibilidade do build.

## 1.0.0 — 2026-12-15

- Projeção do ajuste anual somando fontes pagadoras: retenção por fonte
  (isenção até R$ 5 mil por pagador, premissa declarada) × imposto do
  ajuste, com faixas marginais editáveis de estimativa.
- Efeito do PGBL até 31/12/2026: teto percentual editável, trava de
  prazo e economia estimada.
- Exportação para o contador em CSV (anti-injeção de fórmula), JSON e
  texto, gerada no navegador sem coleta.
- 18 cenários sintéticos declarados (10 na armadilha), 4 itens a
  verificar fora da vitrine, demo Pages (dois holerites: bordô + creme
  + carimbo), relatório estático sem JS e notebook executável.
