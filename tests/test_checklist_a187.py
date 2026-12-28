"""ESP-14 QA (A187, 28/12/2026): teste baseado em lista de verificação.

ISTQB CTFL v4.0, seção 4.4.3. Regra central: soma das duas fontes.
Lista: renda até 5 mil isenta na fonte; duas rendas de 4800 retêm zero;
a soma de 9600 gera imposto no ajuste; fonte única de 9600 retém antes;
renda negativa é recusada; projeção sem fonte é recusada.
Cobertura declarada: 6 itens da lista, todos exercitados abaixo.
"""

import pytest

from ir_duas_rendas.finance import imposto_mensal, projecao


def test_lista_de_verificacao_das_duas_rendas():
    duas = projecao([{"nome": "A", "renda_mensal": 4800}, {"nome": "B", "renda_mensal": 4800}])
    uma = projecao([{"nome": "A", "renda_mensal": 9600}])
    assert imposto_mensal(5000) == 0
    assert duas["retencao_total_fontes"] == 0
    assert duas["saldo_ajuste_sem_pgbl"] > 0
    assert uma["retencao_total_fontes"] > 0
    with pytest.raises(ValueError):
        imposto_mensal(-1)
    with pytest.raises(ValueError):
        projecao([])
