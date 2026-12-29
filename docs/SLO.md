# SLO e recuperação — IR Duas Rendas

- **Objetivo:** demonstração/serviço disponível e íntegro; orçamento
  de erro mensal de 1% das verificações de uptime (quando há uptime).
- **Detecção:** workflow de uptime/console do CI; falha abre alerta e
  só fecha com recuperação verificada, nunca por silêncio.
- **Recuperação:** rollback pela release anterior (docs/ROLLBACK.md);
  dado local do usuário não é tocado pela recuperação.
- **Revisão:** SLO e orçamento revistos a cada rotação de especialistas.

## Encerramento gracioso (ESP-10, A187 em 28/12/2026)

Decisão fundamentada de ausência: este repo é pipeline de cálculo de execução curta e demonstração estática, sem back-end residente. Números
próprios conferidos nesta passada: 0 processos servidor de longa duração,
0 conexões aceitas para drenar, 5 arquivos em src/ e
12 workflows. Sem processo residente não há SIGTERM para
tratar nem conexão em andamento para concluir, por isso handler seria
código morto. Gatilho de revisão: ao nascer servidor, daemon, worker ou
transporte residente, o encerramento gracioso com parada de aceite,
drenagem e prazo declarado entra no mesmo commit que cria o processo,
com teste executável do sinal.

## Quando chamar uma pessoa (ESP-20, 2026-12-29)

Pessoa é chamada somente com urgência, ação possível e impacto
visível juntos. Aqui, isso acontece se a conta de quem recebe de duas
fontes sair errada a ponto de a pessoa declarar imposto a pagar ou
restituição que não existem, caindo em malha fina por confiar no
número; se uma tabela ou faixa for atualizada na fonte e o painel
continuar calculando pela antiga em plena temporada de declaração; ou
se dado de um contribuinte de exemplo vazar para a página pública.
Atraso de atualização fora da temporada, captura instável e aviso de
dependência sem exploração conhecida ficam em registro para revisão
normal, porque chamado sem decisão possível só cansa quem atende.
