"""Testes antecipatórios (A109, 17/12/2026): metamórfico de escala,
golden da armadilha e combinatorial fontes x meses x PGBL."""

from ir_duas_rendas.finance import imposto_mensal, projecao

FONTES = [
    {"nome": "Emprego", "renda_mensal": 4800.0, "meses": 12},
    {"nome": "Freela", "renda_mensal": 4800.0, "meses": 12},
]


def test_metamorfico_imposto_monotonico_na_renda():
    valores = [imposto_mensal(r) for r in (0, 2000, 4000, 8000, 16000)]
    assert valores == sorted(valores)
    assert valores[0] == 0


def test_golden_armadilha_duas_fontes_isentas():
    resultado = projecao(FONTES)
    assert resultado["renda_anual_total"] == 115200.0


def test_combinatorial_meses_e_pgbl_nao_quebram():
    for meses in (1, 6, 12):
        for aporte in (0.0, 5000.0, 20000.0):
            fontes = [dict(FONTES[0], meses=meses), dict(FONTES[1], meses=meses)]
            resultado = projecao(fontes, aporte_pgbl=aporte)
            assert resultado["renda_anual_total"] == 4800.0 * meses * 2
