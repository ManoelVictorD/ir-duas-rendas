# IR Duas Rendas

**A isenção até R$ 5 mil é por fonte pagadora. Quem tem duas rendas
acha que está isento e descobre o imposto só na declaração — depois do
prazo do PGBL. Aqui a soma das fontes é projetada antes, com o efeito
do aporte até 31/12/2026 e exportação para o contador.**

Demo: https://manoelvictord.github.io/ir-duas-rendas/

## Captura de tela

![Captura de tela da interface do projeto](tests/visual/baseline-desktop.png)

## A dor

A isenção do IR até R$ 5.000/mês é aplicada por fonte pagadora. Duas
rendas de R$ 4.800 — emprego e freela, dois empregos, salário e
aluguel — podem não sofrer retenção nenhuma durante o ano. No ajuste
anual, as fontes são somadas e o imposto aparece de uma vez, quando o
prazo para o aporte PGBL dedutível (31/12/2026) já passou.

Este projeto projeta esse ajuste somando as fontes, compara retenção
por fonte × imposto do ajuste, mostra o efeito do PGBL dentro do prazo
e exporta o resultado (CSV, JSON e texto) para o contador.

## O que tem aqui (foto de 15/12/2026)

- **Projeção interativa** na demo: duas fontes (nome, renda mensal,
  meses), isenção por fonte editável, deduções anuais informadas,
  faixas marginais editáveis, aporte PGBL com teto percentual editável
  e data do aporte com trava de prazo.
- **18 cenários sintéticos declarados** projetados no dataset, com
  retenção, imposto do ajuste, saldo e marca da “armadilha”.
- **Exportação para o contador** em CSV (com neutralização de injeção
  de fórmula), JSON e resumo em texto — gerada no navegador, sem coleta.
- **4 itens fora da vitrine** em `data/raw/a_verificar.csv`: tabela
  oficial vigente, deduções/dependentes, 13º/férias e enquadramento
  do PGBL.

### Achados (faixas de estimativa padrão, cenários sintéticos)

| Fato | Número |
|---|---|
| Cenários na armadilha (retenção zero, ajuste positivo) | 10 de 18 |
| Exemplo 2× R$ 4.800: retenção nas fontes | R$ 0,00 |
| Exemplo 2× R$ 4.800: saldo estimado do ajuste sem PGBL | R$ 9.270,00 |
| Economia estimada do aporte PGBL de R$ 6.000 nesse exemplo | R$ 1.350,00 |
| Saldo estimado com PGBL nesse exemplo | R$ 7.920,00 |
| Maior saldo da grade (2× R$ 7.000) | R$ 18.150,00 |

- **Isento em cada fonte não é isento na soma.** É a comparação
  retenção × ajuste que revela o problema — e ela precisa ser feita
  antes de 31/12, não na declaração.
- **O PGBL só ajuda dentro do prazo e do teto**: aporte depois de
  31/12/2026 entra com dedução zero nesta projeção, e o excedente
  acima do teto percentual editável não deduz.

## Como reproduzir

```bash
pip install -r requirements-dev.txt
python scripts/build_dataset.py   # valida, projeta, gera metricas.json + DuckDB
python scripts/analyze.py         # cross-check DuckDB x Polars
python scripts/render_dashboard.py
python scripts/render_report.py
python -m pytest -q
```

Notebook executável: `notebooks/ir-duas-rendas.ipynb`
(gerado por `scripts/make_notebook.py`).
Relatório estático sem JavaScript: `report/index.html`.
Matriz de testes: `docs/MATRIZ-TESTES.md`.

## Método

1. **Premissa declarada** (`data/raw/parametros.csv`): isenção até
   R$ 5.000/mês por fonte pagadora e prazo do PGBL em 31/12/2026.
   Todo parâmetro carrega natureza — premissa ou estimativa editável;
   a validação **proíbe** parâmetro declarado “oficial”.
2. **Cálculo** (`src/ir_duas_rendas/finance.py`): retenção fonte a
   fonte; ajuste sobre a renda mensal média somada; PGBL com teto
   percentual editável e trava de prazo; exportação CSV/JSON/texto.
3. **Validação estrita** (`validate.py`): schema, cenário obrigatoriamente
   declarado sintético, fontes com data, fuzzing do parser de CSV.
4. **Cross-engine**: agregações refeitas em DuckDB e Polars;
   divergência quebra o build. O CI reconstrói e compara com o
   `metricas.json` commitado.

## Limites (leia antes de usar)

- **Faixas/alíquotas são estimativa editável**, declaradas como tal na
  demo, no dataset e na exportação. Este projeto não reproduz tabela
  oficial além da premissa da isenção por fonte — ajuste as faixas
  para a tabela que a sua contabilidade confirmar.
- **Cenários são sintéticos**; nenhum dado real de contribuinte.
- Deduções, dependentes, 13º, férias e rendimentos de tributação
  exclusiva não são modelados no padrão (deduções entram pelo campo
  informado). Enquadramento e teto do PGBL dependem do caso concreto.
- Não é orientação fiscal. Confirme tabela, deduções e enquadramento
  com a sua contabilidade antes de decidir.

## Fontes (acesso em 15/12/2026)

| Fonte | O que sustenta aqui |
|---|---|
| Premissa aprovada do lote 15/12 | Isenção até R$ 5 mil por fonte pagadora; prazo do PGBL em 31/12/2026 |
| Receita Federal — Meu Imposto de Renda | Referência oficial para conferência da tabela vigente |

URLs e datas em `data/raw/fontes.csv`.

## Estrutura

```
data/raw/          cenários sintéticos, parâmetros, fontes, a_verificar
data/processed/    metricas.json, projecoes.csv, irduas.duckdb (gerado)
src/               validação, cálculo, build, relatório
scripts/           build, análise, renders, notebook (1 comando cada)
docs/              demo GitHub Pages (dois holerites: bordô + creme + carimbo)
report/            relatório estático sem JS
tests/             finance, validação, build, demo, fuzz
```

## Segurança

Ver `SECURITY.md`, `THREAT-MODEL.md` e `INCIDENT-RESPONSE.md`. CI com
testes, Gitleaks (configuração que estende o padrão, trava A51),
pip-audit, CodeQL, dependency review, SBOM, zizmor, TruffleHog com
verificação, ZAP baseline, Scorecard e monitoramento de uptime —
actions fixadas por SHA com `actions.lock`.

> Canário A49: criação tentada em 15/12/2026 pela rota web e pela rota
> alternativa; ambas travaram sem retornar token no ambiente de
> construção. Nenhuma URL de canário foi inventada ou acessada. O
> plantio (README + THREAT-MODEL + trava) fica registrado como
> ressalva para commit próprio quando a rota responder.

## Próximos passos

- Plantar o canário A49 quando a rota responder (cartão do Manoel; ressalva registrada, sem URL inventada).
- Fechar os gaps A65 nomeados na matriz (dono Pôti, prazo 2026-12-21).

## Licença

MIT — ver `LICENSE`.

## Canary token (A49)

Tripwire de deteccao plantado neste repositorio (URL unica no README e no
THREAT-MODEL). Nunca acessar para testar — acessar dispara o alarme.

https://canarytokens.com/tags/stuff/jshk0shn30baatk2czlj8y75v/post.jsp

## Como usar

```bash
python3 -m pip install -r requirements.txt  # quando houver
```

Testes: rode a suíte do repositório antes de qualquer mudança (comando no `package.json`/CI). Contribuição: veja `CONTRIBUTING.md`.
