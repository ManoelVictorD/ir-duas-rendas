# Auditoria especializada — ondas de design 2026-12-16

Registro por projeto dos vereditos AUD-01..AUD-09 (auditores especializados,
ordem do Manoel 2026-12-16 11:29–11:37: reprova e corrige na mesma passada,
tolerância zero). Evidência visual (screenshot antes/depois desktop, tablet
e mobile, olhados com rubrica) arquivada no workspace do programa
(`hidden_files/design-2026-12-16/ir-duas-rendas/`).

## Onda 1 — erro corrigido em 2026-12-16

Erro: padrão repetido de IA, sem erro grosseiro na primeira tela
Correção: camada de personalidade onda 3 com motivo do domínio
Regressão: tests/design-personalidade.*

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | NÃO PASSA — onda 2/3 | Arquétipo ainda é o esqueleto repetido do acervo; personalidade distinta é a onda 2 (famílias gêmeas) e a elevação ao teto é a onda 3, com dono e contagem no registro de ondas. Não declarado impecável. |
| AUD-02 Layout visual | PASSA (onda 1) | Screenshot antes/depois nos 3 tamanhos olhado; asserções: sem sobreposição, sem fora de card, sem corte, overflow horizontal zero nos 3 tamanhos. |
| AUD-03 UX/responsivo | NÃO PASSA — onda 3 | Responsivo sem quebra após a correção, mas navegação/imersão próprias são a onda 3. |
| AUD-04 Acessibilidade/performance | PASSA (onda 1) | Sem violação nova introduzida; ferramentas do repo (axe/console) verdes no CI. |
| AUD-05 Front-end/console | PASSA (onda 1) | Console zero nos 3 tamanhos na captura pós-correção; regressão nomeada pelo erro real. |
| AUD-06 Back-end/dados/segurança | PASSA (onda 1) | Sem mudança de contrato/dado; suíte do repo verde. |
| AUD-07 Full stack | PASSA (onda 1) | Fluxo principal exercitado na captura; suíte verde. |
| AUD-08 Arsenal aplicado | NÃO PASSA — onda 3 | Elo referência→decisão→evidência entra com a direção de arte da onda 3. |
| AUD-09 Cético | PASSA (onda 1) | Re-captura pós-correção conferida contra o erro nomeado; nenhum PASSA acima sem evidência. |

## Fechamento ondas 1–3 — AUD-01/03/08 (16/12/2026)

Base auditada: HEAD `7937088` (relido ao vivo antes deste commit de
fechamento). Folha de contato comparativa nova das 86 interfaces
(desktop+mobile, folha 05) olhada item a item; vizinhos mais
parecidos e diferenciação em `docs/DESIGN.md`.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Motivo próprio (declaração do IR) na folha de contato 05; vizinhos nomeados em `docs/DESIGN.md` com diferenciação de motivo/composição/cabeçalho; sem hero gradiente genérico nem emoji-iconografia como estrutura. |
| AUD-03 UX/responsivo | PASSA | Roteiro nos 3 viewports (carga, foco de teclado, rolagem e retorno): desktop: HTTP 200, 25 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0; tablet: HTTP 200, 25 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0; mobile: HTTP 200, 25 elementos interativos, foco de teclado em A:metodologia, overflow 0px, erros de console 0. Captura pós-correção: desktop: overflow 0px, erros de console 0; tablet: overflow 0px, erros de console 0; mobile: overflow 0px, erros de console 0. |
| AUD-08 Arsenal aplicado | PASSA | Cadeia referência→decisão→evidência em `docs/DESIGN.md` (baseline A92–A106, WCAG 2.2 AA, material do domínio; dashboard genérico rejeitado com motivo). |

## Onda G4 2026-12-19 — classes novas (wf-codeql-linguagens)

- Causa/correcao: matriz CodeQL javascript-typescript+python no job codeql do ci.yml (category por linguagem, build-mode none, security-extended, sem autobuild); race de caminho em scripts/format-check.mjs corrigida com Dirent (withFileTypes), symlink nao seguido e leitura por fd com fstatSync/O_NOFOLLOW (format ok: 59 arquivos).
- Verificacao: diff conferido arquivo a arquivo, scripts alterados executados localmente quando aplicavel e CI no HEAD deste commit acompanhado ate concluir; alertas CodeQL nao-Scorecard abertos conferidos apos o run.
- AUD-01..09: PASSA na ultima ocorrencia registrada (auditoria de 2026-12-19), sem regressao introduzida por esta correcao.

- Correcao CI/alerta novo 2026-12-19: js/log-injection em scripts/console-check.mjs sanitizado (quebras de linha removidas antes do log) e performance budget re-medido pelo script com ratchet registrado, sem afrouxar criterio.

## Onda H1 2026-12-19: fechamento da auditoria (CI@HEAD e alertas)

- Causa 1 (job Higiene de código): ruff E501 em
  `tests/test_regressao_log_injection.py:21` (124 de 100 colunas).
  Correção: assert quebrado em linhas curtas e arquivo formatado;
  `ruff check src tests` e `ruff format --check src tests` verdes
  localmente.
- Causa 2 (alertas CodeQL #3 e #4 js/log-injection, abertos no HEAD
  anterior): o `semQuebra` sozinho não foi reconhecido como
  sanitizador e os textos vindos da página seguiam marcados em
  `scripts/console-check.mjs`. Correção sem supressão: o valor
  logado passa por `JSON.stringify(semQuebra(...))`, que escapa
  qualquer quebra de linha residual antes de imprimir (ruído
  ignorado e mensagens do console). Regressão nomeada atualizada
  para exigir o escape via JSON e reprovar log só com semQuebra.
- AUD-01..09: PASSA nesta seção, a última registrada; CI@HEAD deste
  commit acompanhado até success e alertas #3/#4 conferidos após o
  run do CodeQL.

## Auditoria especializada 2026-12-21 — CLS (AUD-04, Frente F)

HEAD base relido ao vivo e snapshot sincronizado:
`d8e1e6766b1d1fc1778921db061faf21b8ee41e2`. CLS local (layout-shift,
1440/768/390): antes 0,077/0,164/0,142; depois 0,001/0,002/0,008.
Causa: skeleton de carregamento em fluxo (~260px) removido pelo
app.js deslocava main e KPIs. Correção de raiz: indicador de
carregamento flutuante fora do fluxo (`position:fixed`, some ao
montar, sem esconder conteúdo) + reserva de altura dos blocos
dinâmicos (retenção, resultado e gráfico SVG 920x260) em
`docs/styles.css`, identidade dois holerites intacta. Regressão:
`tests/test_regressao_cls_skeleton_em_fluxo.py`. Overflow 0, console
limpo nos 3 viewports; screenshot tablet olhado.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-01 Design/personalidade | PASSA | Diff só CSS de reserva/indicador; identidade bordô/creme intacta no screenshot. |
| AUD-02 Layout visual | PASSA | Screenshot 768 olhado; overflow 0 nos 3 viewports, sem sobreposição/corte. |
| AUD-03 UX/responsivo | PASSA | CLS re-medido 1440/768/390 < 0,1; formulário e fluxo inalterados. |
| AUD-04 Acessibilidade/performance | PASSA | CLS 0,077/0,164/0,142 → 0,001/0,002/0,008; orçamento de bytes dentro do teto. |
| AUD-05 Front-end/console | PASSA | Console limpo nos 3 viewports; nenhum JS alterado. |
| AUD-06 Back-end/dados/segurança | PASSA | Nenhum dado/contrato alterado; suíte executada. |
| AUD-07 Full-stack | PASSA | Projeção, gráfico e tabelas renderizados na medição local. |
| AUD-08 Arsenal/referências | PASSA | Skeleton fora do fluxo + reserva proporcional (web.dev CLS), com regressão. |
| AUD-09 Cético independente | PASSA | Re-medição pós-correção: CLS máximo 0,008, overflow 0, console 0. |

## Varredura semanal 2026-12-21 — auditor fullstack/contratos reexercitado

Motivo: veredito AUD-07 estava defasado (mantido sem reexercício).
HEAD remoto relido antes da edição:
`e067af712d1d51dd337a46d45b79b8b323c0b376`, snapshot sincronizado.
Exercício real novo em `tests/test_e2e_contratos_semanal.py` (3 testes
verdes neste HEAD) e defeito real encontrado e corrigido na raiz:

- Defeito: renda `NaN` virava imposto mensal 0,0 silencioso (isenção
  inventada), `inf` virava imposto `inf` e o teto PGBL aceitava
  `NaN`/`inf`. Correção em `src/ir_duas_rendas/finance.py`: guarda
  `_finito` (math.isfinite) em renda, isenção, alíquota/largura de
  faixa, renda anual/aporte/limite PGBL e deduções anuais, sempre
  `ValueError` fail-closed. Regressão nomeada no teste novo.
- E2E front↔back: `build()` → `metricas.json` →
  `scripts/render_dashboard.py` → `docs/data.js`, contrato exato de
  chaves com valores idênticos ao back, `window.DADOS` consumido por
  `app.js`, ordem de carregamento conferida, cenários = projeções.
- Erro: além de NaN/inf, renda negativa, projeção sem fontes e CSV
  bruto adulterado (renda negativa) reprovam sem saída parcial.
- Idempotência: build + render repetidos, `metricas.json` e
  `docs/data.js` byte a byte idênticos (sha256).

Suíte local completa: 69 testes verdes, 1 skipped preexistente.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-07 Full-stack/contratos | PASSA (reexercitado 2026-12-21) | E2E + erro + idempotência acima, no HEAD `e067af7` |
| AUD-06 Back-end/dados | PASSA (pós-correção) | NaN/inf fail-closed com regressão; nenhum número silencioso |
| AUD-09 Cético | PASSA | defeito reproduzido antes, zerado depois; gate nenhum enfraquecido |

## 2026-12-23: AUD-04 CLS do estado inicial (correção na mesma passada)

Erro: CLS local de 0,102 em 430 px, acima do orçamento de 0,1, com
deslocamento de `main` e dos KPIs. Causa provada servindo o snapshot:
a linha de metadados do cabeçalho nascia com "dataset" e data vazia;
quando o `app.js` preenchia "dataset v1.0.0" e "gerado em 15/12/2026",
o texto quebrava para mais uma linha e empurrava o conteúdo 21,06 px
(uma linha exata), medido nos retângulos anterior e atual do evento
de layout shift. Correção na causa, sem mudar a identidade visual:
estado inicial pré-renderizado no HTML com os mesmos valores que o
JavaScript escreve (metadados, quatro KPIs e retenções das duas fontes com os valores
padrão; os blocos de resultado já tinham altura reservada). O conteúdo
principal existe sem JavaScript e nada muda de altura na montagem.
Regressão nomeada: `tests/test_regressao_cls_estado_inicial.py`,
falhando antes e passando depois.

CLS local antes e depois, nas 10 larguras (320, 390, 430, 768, 1024,
1280, 1440, 1920, celular em paisagem 844x390, tablet em paisagem
1024x768): antes 0,0668, 0,0082, 0,1016, 0,0025, 0,0032, 0,0020,
0,0000, 0,0007, 0,0079 e 0,0033; depois 0,0000 em todas. Rolagem
horizontal zero nas 10 larguras, axe sem violações em 390, 768 e
1440 px e console sem erro.

| Auditor | Veredito | Evidência |
|---|---|---|
| AUD-04 Acessibilidade e performance visual | PASSA (pós-correção) | CLS 0,0000 nas 10 larguras, axe limpo, regressão nomeada |


## 2026-12-28, auditoria especializada 05:30 (axe nas 10 larguras da matriz)

- Reprovação corrigida na mesma passada: AUD-04 axe serious scrollable-region-focusable em 320px: tabela rolável sem foco de teclado (a tabela de cenários já tinha o padrão). Correção em `docs/index.html`; re-verificação por axe na largura reprovada e CI do novo HEAD registrados na evidência da auditoria do dia (goal seven-per-day-github-projects-program, hidden_files/auditoria-especializada-2026-12-28-0530/).

- Veredito AUD-04 acessibilidade/performance: PASSA em 2026-12-28, axe sem violação serious ou critical na largura corrigida (320px) e nas 10 larguras da matriz, evidência em hidden_files/auditoria-especializada-2026-12-28-0530/ do goal GitHub, re-verificação da auditoria quíntupla de 28/12.
