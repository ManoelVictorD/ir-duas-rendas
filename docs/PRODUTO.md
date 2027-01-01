# Produto: IR Duas Rendas

## Persona
Quem sente a dor que este projeto resolve, no contexto de uso real
descrito no README. Sem persona inventada além do uso documentado.

## Métrica de sucesso
A tarefa principal conclui sem erro e sem vazamento: suíte verde,
console limpo, demonstração abrindo e fluxo principal executável de
ponta a ponta por um usuário novo seguindo o "Como usar".

## Critérios de aceite
- Fluxo principal funciona como documentado, com estados de erro claros.
- Nenhum dado sai do dispositivo/serviço sem necessidade declarada
  (ver PRIVACY.md quando aplicável).
- Acessível por teclado, com foco visível e movimento reduzido.
- Regressão coberta por teste automatizado no CI.

## ESP-01 Produto: feature toggles com ciclo de vida (2026-12-25)

Nenhum toggle de experimento ativo hoje, sem hipótese ligada nem métrica de guarda coletada. Todo toggle novo nasce registrado com tipo (release, experimento, operação com kill switch ou permissão), dono, prazo de remoção e teste nos dois estados antes de ligar; experimento só liga com hipótese e métrica escritas antes. Fonte: Hodgson e Fowler, Feature Toggles, martinfowler.com.

Toggle candidato: regra nova de faixas ou isenção, tipo release, dono mantenedor, remoção após virar parâmetro padrão datado, teste nos dois estados (anterior e novo). Kill switch de operação: voltar ao parâmetro editável se a regra for revogada.

## ESP-01 Produto: árvore de oportunidade e solução (OST)

North Star (sem telemetria coletada hoje; medição apenas local, quando houver): projeções de ajuste anual somando as fontes, concluídas antes de 31/12, com o efeito do aporte PGBL entendido.

Oportunidades a partir da dor real:
- isenção até R$ 5 mil é por fonte pagadora e quem tem duas rendas acha que está isento
- imposto aparece de uma vez no ajuste anual, depois do prazo do aporte PGBL dedutível
- retenção por fonte não mostra o saldo do ajuste somando emprego, freela, aluguel ou segundo emprego
- contador recebe números soltos sem a memória da projeção

Soluções comparadas:

| Solução | Decisão | Motivo |
|---|---|---|
| projeção interativa somando as fontes, com retenção contra ajuste, efeito do PGBL com trava de prazo e exportação para o contador | adotada | mostra a armadilha antes de 31/12, quando ainda dá para agir |
| calculadora de imposto mensal de uma fonte só | descartada | reproduz justamente a ilusão da isenção por fonte |
| consulta automática a dados da Receita Federal | descartada | exigiria credencial e dado pessoal para projeção que o aparelho faz |
| planilha genérica de faixas sem trava de prazo do PGBL | descartada | esconde a data que torna a decisão urgente |

Hipótese: ver a retenção por fonte ao lado do imposto do ajuste faz entender a armadilha antes do prazo do PGBL. Teste: pessoa com duas rendas de exemplo explica por que deve no ajuste, citando a soma das fontes sem ajuda. Sem amostra coletada.

## ESP-01 Produto: Kano (hipótese, sem amostra)

Classificação hipotética, sem questionário aplicado, sem par funcional e disfuncional coletado e sem coeficiente inventado. Regra de decisão: funcionalidade obrigatória incompleta reprova o lançamento; item indiferente ou reverso só permanece ou é recusado com justificativa registrada na tabela. Fonte: Kano, Seraku, Takahashi e Tsuji, Attractive Quality and Must-Be Quality, 1984.

| Funcionalidade | Classe Kano | Justificativa |
|---|---|---|
| soma das fontes no ajuste separada da retenção por fonte | obrigatória | é a armadilha que o produto existe para mostrar |
| trava de prazo do aporte PGBL até 31/12/2026 | obrigatória | aporte fora do prazo não pode parecer dedutível |
| faixas marginais e isenção editáveis e rotuladas | desempenho | parâmetro visível gera projeção mais fiel ao caso |
| cenários sintéticos declarados com marca da armadilha | desempenho | mais casos comparáveis, decisão mais rápida |
| exportação para o contador em CSV, JSON e texto | atrativa | entrega a memória pronta para quem declara |
| tudo no navegador, sem coleta de renda | atrativa | projeta sem entregar salário a servidor |
| neutralização de injeção de fórmula no CSV | indiferente | invisível para quem usa; mantida por segurança da exportação |
| deduções anuais informadas pela pessoa | indiferente | refina o número sem decidir uso; justificada como parâmetro |
| promessa de imposto exato da declaração | reversa | projeção viraria certeza falsa; recusada |
| envio automático da declaração | reversa | exigiria credencial e responsabilidade que o produto não tem; recusado |

## ESP-01 Produto: CD3 (custo de atraso dividido pela duração)

Custo de atraso por semana em ordem de grandeza declarada como estimativa (unidade relativa de 1 a 10), sem dado financeiro medido. Duração até resultado utilizável em semanas. Fila da maior para a menor razão, recalculada quando escopo ou prazo mudar. Fonte: Donald G. Reinertsen, The Principles of Product Development Flow, 2009.

| Item candidato | Custo de atraso por semana (estimativa) | Duração até utilizável (semanas) | CD3 |
|---|---:|---:|---:|
| alerta local de prazo do PGBL sem cadastro | 9 | 1 | 9,00 |
| exemplo guiado de duas rendas de R$ 4,800 | 8 | 1 | 8,00 |
| revisão de faixas e isenção a cada regra nova confirmada | 10 | 2 | 5,00 |
| comparativo de aporte PGBL em valores diferentes | 6 | 2 | 3,00 |
| terceira fonte de renda na projeção | 7 | 3 | 2,33 |

## ESP-01 Produto: pré-mortem

Premissa: daqui a um ano o produto fracassou de forma espetacular e pública. Causas plausíveis específicas, escritas antes da discussão e convertidas em mitigação, sinal de alerta precoce ou decisão registrada com dono. Fonte: Gary Klein, Performing a Project Premortem, Harvard Business Review, setembro de 2007.

- Causa: pessoa trata a projeção como imposto exato e é surpreendida na declaração. Resposta: mitigação: rótulo de projeção e parâmetros visíveis junto ao saldo; dono: mantenedor.
- Causa: faixa ou isenção muda e a base fica velha no ano seguinte. Resposta: sinal precoce: parâmetros editáveis e datados; decisão: revisar a cada regra nova; dono: mantenedor.
- Causa: aporte PGBL é feito depois de 31/12 achando que deduz no mesmo ano. Resposta: mitigação: trava de prazo com data do aporte na tela; dono: mantenedor.
- Causa: CSV exportado abre com fórmula executável na planilha do contador. Resposta: mitigação: neutralização de injeção de fórmula testada; dono: mantenedor.
- Causa: renda de aluguel é esquecida porque só emprego foi lançado. Resposta: mitigação: exemplos nomeando emprego, freela e aluguel; dono: mantenedor.

## ESP-01 Produto: mapeamento de suposições

Cada crença classificada em desejabilidade, viabilidade ou factibilidade, por importância e evidência observável. Opinião sem observação conta como ausência de evidência. O quadrante importante e sem evidência é testado primeiro; perseverar, pivotar ou encerrar fica registrado com o resultado, quando o teste rodar. Fonte: David J. Bland e Alexander Osterwalder, Testing Business Ideas, Strategyzer.

| Suposição | Tipo | Importância | Evidência observável | Teste | Decisão registrada |
|---|---|---|---|---|---|
| quem tem duas rendas quer saber do ajuste antes de dezembro acabar | desejabilidade | alta | sem evidência observável | teste do quadrante importante sem evidência: explicar a armadilha com o exemplo de duas rendas | perseverar se citar a soma das fontes; pivotar o exemplo se não citar |
| faixas e isenção vigentes são confirmáveis em fonte pública | factibilidade | alta | parcial, parâmetros editáveis e rotulados | revisar parâmetros a cada regra nova | perseverar sem prometer imposto exato |
| projeção gratuita no navegador sustenta manutenção sem receita | viabilidade | média | sem evidência observável | medir esforço de revisão anual dos parâmetros | perseverar enquanto couber em uma passada |
| exportação pronta faz o contador usar a projeção | desejabilidade | média | sem evidência observável | teste de leitura do resumo em texto | pivotar o formato se o resumo não for entendido |

## ESP-01 Produto: mapa de impacto

Objetivo mensurável: toda projeção somando as fontes, com retenção contra ajuste, trava de prazo do PGBL e exportação sem coleta, conferida nos cenários sintéticos declarados. Sem entrega órfã de objetivo, ator e impacto; replanejamento registrado se o impacto for atingido ou a entrega não mover o comportamento. Fonte: Gojko Adzic, Impact Mapping, gojko.net.

| Ator | Impacto (mudança de comportamento observável) | Entregável | Suposição testável |
|---|---|---|---|
| pessoa com duas rendas | descobre o imposto do ajuste antes de 31/12 e decide o aporte a tempo | projeção somando fontes com efeito do PGBL | suposição testável: ela explica a armadilha sem ajuda |
| contador | recebe memória da projeção em vez de números soltos | exportação em CSV, JSON e texto | suposição testável: o resumo é lido sem pedir os dados de novo |
| mantenedor | revisa faixas e isenção quando a regra muda | parâmetros editáveis e datados | suposição testável: parâmetro velho nunca aparece como regra vigente |
| fonte pagadora | não muda a retenção, e a pessoa para de esperar isenção total | comparação retenção por fonte contra ajuste | suposição testável: a diferença entre os dois lados é citada na explicação |

## ESP-01 Produto: teste de porta falsa e sensibilidade de preço de Van Westendorp (passada de 28/12/2026)

Registro de produto sem número inventado: hipótese aparece como hipótese, sem exposição feita, sem amostra coletada e sem demanda, clique ou preço afirmado como fato. As duas práticas desta passada completam as nove do catálogo ESP-01 neste repo.

### Teste de porta falsa

Candidata ainda sem demanda provada: aviso de prazo do aporte PGBL com a data limite e o efeito estimado na projeção das duas fontes. Ponto de entrada real na projeção interativa, junto ao campo do aporte PGBL e da trava de prazo de 31/12/2026, sugerindo disponibilidade sem cobrar por algo inexistente. Fonte: Testing Business Ideas, seção 2.5 Fake Door.

- Hipótese declarada antes da exposição: quem descobre a armadilha das duas fontes quer ser avisado antes de o prazo do aporte dedutível fechar, e não na declaração.
- Limiar de decisão definido antes da exposição: construir só se, na janela registrada, os pedidos de aviso forem a maioria dos cliques e vierem de projeções com saldo a pagar no ajuste; expostos, cliques e pedidos anotados antes de decidir, sem renda digitada sair do aparelho.
- Clique leva a aviso honesto de que ainda não existe, com pedido de aviso opcional, sem cobrança e sem coleta além do pedido.
- Registro do resultado: hipótese, limiar, expostos, cliques e pedidos anotados nesta seção ao fim da janela; sem exposição feita até 28/12/2026, nenhum número é afirmado e a decisão fica pendente da janela.
- Retirada do artefato: a porta sai do ar ao fim da janela do teste, construída ou não a candidata, sem manter promessa no lugar onde a necessidade aparece.

### Sensibilidade de preço de Van Westendorp

Decisão de preço ainda sem faixa provada. Conceito precificado declarado antes da coleta: relatório anual das duas rendas para o contador, com projeção do ajuste, efeito do PGBL dentro do prazo e exportação comentada em CSV, JSON e texto. Unidade de cobrança declarada: reais por declaração anual projetada. Perfil e tamanho da amostra: profissional com emprego e freela, dois empregos ou salário e aluguel, perto dos R$ 5 mil por fonte; amostra alvo declarada como estimativa de coleta: 30 respondentes desse perfil, sem amostra coletada até 28/12/2026. Fonte: CRAN, pacote pricesensitivitymeter, Van Westendorp Price Sensitivity Meter Analysis.

Quatro perguntas abertas, nesta ordem, sem valor sugerido na pergunta:
1. Barato demais a ponto de duvidar da qualidade: abaixo de que valor por projeção você duvidaria que a soma das fontes e o efeito do PGBL foram calculados com as faixas certas?
2. Barato: a partir de que valor o relatório pareceria barato diante do imposto que aparece de uma vez no ajuste anual?
3. Caro: a partir de que valor ele começaria a parecer caro, mas ainda cogitável antes de fechar o aporte de dezembro?
4. Caro demais para considerar: acima de que valor você nem cogitaria pagar e levaria só a planilha crua para o contador?

- Respostas fora da ordem crescente entre as quatro perguntas são contadas como inválidas, registradas com a contagem e excluídas das curvas por critério declarado antes da coleta, sem correção silenciosa do valor respondido.
- Leitura: curvas acumuladas das quatro respostas sobre a mesma escala de preço; faixa aceitável entre o ponto de barateza marginal e o ponto de encarecimento marginal; ponto de indiferença e ponto ótimo lidos só como referência de percepção, nunca como demanda provada.
- Decisão final cruzada com custo de manter o conceito, margem necessária e teste real de compra antes de qualquer preço virar oferta; percepção de preço sozinha não autoriza cobrar.
- Registro do resultado: conceito, unidade, perfil, tamanho da amostra, respostas inválidas, curvas, os quatro pontos e a decisão tomada anotados nesta seção quando a coleta rodar; sem coleta feita até 28/12/2026, nenhuma faixa é afirmada.

## ESP-01 Produto: análise conjunta de escolha (passada de 30/12/2026)

Decisão que a análise precisa sustentar: escolher o formato da projeção de imposto de quem tem duas fontes pagadoras, para descobrir a soma antes da declaração e ainda dentro do prazo do aporte PGBL. Registro sem número inventado: atributo e nível abaixo são do produto real já descrito neste documento, hipótese aparece como hipótese e nenhum respondente, escolha, demanda ou preço é afirmado como fato. Fonte: Stanford Graduate School of Business, Conjoint Analysis in Marketing Research: A Review of New Developments, Working Paper 1070.

Atributos poucos e independentes, com níveis realistas e concretos:
- projeção das fontes: soma das duas rendas com a isenção por fonte explicada; soma mais efeito do aporte PGBL até 31/12/2026; os dois mais cenário com e sem aporte lado a lado.
- entrega ao contador: sem exportação; resumo exportável para o contador; resumo mais memória das premissas usadas na projeção.
- aviso de prazo: sem aviso; aviso antes de fechar o prazo do aporte dedutível; aviso mais lembrete da declaração com os documentos das duas fontes.
- preço: três níveis em reais por ano de declaração, fixados antes da coleta a partir da faixa de percepção quando ela existir, sem valor afirmado nesta seção.

Combinações impossíveis ou proibidas declaradas antes da coleta: perfil que afirme isenção sobre a soma das fontes é proibido, assim como nível que guarde renda digitada fora do aparelho sem consentimento declarado. Perfil combinado fora dessas proibições é montado só com os níveis acima, sem nível novo criado na hora da tarefa.

Tarefa de escolha repetida: em cada tarefa, escolher entre três perfis completos da projeção ou nenhum deles, imaginando receber de duas fontes e decidir o aporte em dezembro. A opção de nenhum fica sempre visível, porque recusar todos os perfis é resposta real e não erro de coleta. A ordem dos perfis e das tarefas varia entre respondentes para a posição não virar atributo escondido.

- Hipótese declarada antes da coleta: quem tem duas rendas troca exportação elaborada por enxergar o efeito do aporte antes do prazo e por aviso que chegue enquanto ainda dá para agir.
- Perfil e tamanho da amostra: pessoa com duas fontes pagadoras que achava estar isenta pela regra por fonte; amostra alvo declarada como estimativa de coleta: 30 respondentes desse perfil, sem coleta até 30/12/2026.
- Leitura só após a coleta: utilidades parciais estimadas por nível e importância relativa de cada atributo lida pela amplitude entre seus níveis, com a contagem de escolhas de nenhum relatada junto, sem transformar preferência declarada em demanda provada.
- Simulação de preferência só dentro dos níveis testados, nunca extrapolada para nível, preço ou combinação fora da tarefa, e nunca lida como receita ou venda provada.
- Decisão final cruzada com o custo de entregar cada nível escolhido e com teste real de compra ou uso antes de qualquer perfil virar oferta, plano ou preço público.
- Registro do resultado: NÃO executado e sem coleta até 30/12/2026. Quando rodar, atributos, níveis, proibições, tarefas, perfil, tamanho da amostra, utilidades parciais, importâncias relativas, simulações dentro dos níveis testados e decisão tomada serão anotados nesta seção; até lá nenhuma utilidade, importância ou preferência é afirmada.

## ESP-01 Produto: priorização MoSCoW por prazo fixo (passada de 31/12/2026)

Prazo que manda nesta classificação: a entrega tem data fechada no fechamento do prazo do aporte dedutível ao PGBL em 31 de dezembro do ano da renda, marco já tratado neste documento, porque depois dele o aporte não reduz a base daquele ano e a projeção chega tarde. A data é o marco declarado do produto, não promessa a cliente nomeado, e nenhum requisito abaixo inventa usuário, demanda, métrica ou preço. Fonte: Agile Business Consortium, What is MoSCoW Prioritization.

Must Have, só o que sem ele a entrega perde o sentido ou fica ilegal, insegura ou inviável, somando no máximo sessenta por cento do esforço da janela:
- soma das duas fontes pagadoras com a isenção por fonte explicada em linguagem comum, porque sem enxergar a soma a pessoa segue achando que está isenta e a projeção perde o sentido.
- efeito do aporte ao PGBL até o limite dedutível mostrado antes do prazo fechar, porque é a única alavanca ainda aberta em dezembro; omitir torna a entrega inútil no marco.
- renda digitada fica no aparelho, sem envio para servidor, porque dado de renda fora do aparelho sem necessidade criaria risco que o produto não precisa correr.

Should Have, importante e esperado, mas a entrega ainda se sustenta sem ele se a janela apertar:
- cenário com e sem aporte lado a lado, porque clareia a escolha, embora o efeito isolado do aporte já oriente.
- resumo exportável para levar ao contador, porque encurta a conversa com o contador, sem bloquear quem decide sozinho.

Could Have, desejável e primeiro a sair, reservado em torno de vinte por cento do esforço como contingência da janela:
- aviso antecipado do fechamento do prazo do aporte, porque chega enquanto ainda dá para agir, entra se a janela permitir.
- memória das premissas usadas na projeção, porque ajuda a auditar a conta meses depois, na declaração.

Won't Have this time, fora desta entrega com exclusão registrada para não voltar de forma informal:
- preenchimento ou envio da declaração pelo produto: exclusão registrada: declarar é ato do contribuinte ou do contador, fora desta entrega.
- recomendação de fundo ou instituição para o aporte: exclusão registrada: indicar investimento mudaria a natureza do produto e criaria conflito.

Se dezembro apertar, exportação e aviso cedem antes da soma das fontes e do efeito do aporte: o prazo do PGBL não negocia, o escopo sim. Qualquer troca de categoria fica registrada nesta seção, com data e razão, para não voltar pela porta dos fundos.

## ESP-01 Produto: pontuação RICE e OKR (passada de 01/01/2027)

Pontuação RICE das iniciativas reais deste produto, na fórmula Reach vezes Impact vezes Confidence dividido por Effort. Reach é alcance estimado por trimestre, Impact segue a escala de 0,25 a 3, Confidence é percentual de confiança na estimativa e Effort é semanas-pessoa. Todos os números são estimativa de planejamento declarada para ordenar o trabalho, nunca métrica de usuário coletada, porque nenhuma telemetria de uso existe hoje neste produto. Fonte do método: Intercom, RICE scoring model.

| Iniciativa | Reach | Impact | Confidence | Effort | RICE | Leitura |
|---|---|---|---|---|---|---|
| cenário com e sem aporte ao PGBL lado a lado | 700 | 3 | 80% | 2 | 840 | a comparação direta é o que transforma susto de dezembro em decisão |
| resumo exportável para levar ao contador | 500 | 1 | 90% | 1 | 450 | contador recebe a memória da projeção em vez de números soltos |
| aviso antecipado do fechamento do prazo do aporte | 600 | 2 | 70% | 2 | 420 | aviso em novembro ainda permite agir; em janeiro só resta o ajuste |
| memória das premissas usadas na projeção | 300 | 1 | 90% | 1 | 270 | meses depois, na declaração, dá para auditar o que foi assumido |
| simulação de segundo emprego entrando no meio do ano | 400 | 2 | 50% | 3 | 133,3 | renda nova no meio do ano muda a soma e hoje exige refazer tudo |

Ordenação resultante: 1º cenário com e sem aporte ao PGBL lado a lado (840); 2º resumo exportável para levar ao contador (450); 3º aviso antecipado do fechamento do prazo do aporte (420); 4º memória das premissas usadas na projeção (270); 5º simulação de segundo emprego entrando no meio do ano (133,3). Limiar de corte deste ciclo: RICE de pelo menos 345; acima dele a iniciativa entra na fila do ciclo, abaixo espera a próxima rodada de pontuação, sem entrar por entusiasmo informal. Recalcular qualquer número pede registro nesta seção com motivo, para a ordenação não mudar em silêncio.

OKR do ciclo. Objetivo: Ninguém com duas rendas ser pego de surpresa no ajuste anual: a soma das fontes e a alavanca do aporte visíveis enquanto ainda dá para agir.
Resultados-chave: (1) linha de base hoje, projeção somando as fontes entregue, sem cenário com e sem aporte lado a lado; meta, comparação entregue com a trava de prazo do PGBL e teste cobrindo o limite dedutível. (2) linha de base hoje, nenhuma exportação para o contador; meta, resumo exportável gerado no aparelho, sem renda digitada saindo dele, provado por teste. (3) linha de base hoje, zero iniciativas acima do corte RICE entregues; meta, as duas primeiras da ordenação entregues com CI verde e nenhuma recomendação de fundo ou instituição no produto.
Meta de adoção não entra porque não há coleta de uso: mede-se o que o produto entrega e o que ele se recusa a fazer, ambos conferíveis no código.
