from datetime import date
import pytest
from ir_duas_rendas.finance import (
    efeito_pgbl,
    exportar_csv,
    exportar_json,
    exportar_texto,
    imposto_mensal,
    projecao,
    retencao_fonte,
)


def duas(a=4800, b=4800, **kw):
    return projecao([{"nome": "A", "renda_mensal": a}, {"nome": "B", "renda_mensal": b}], **kw)


def test_isento_ate_5000():
    assert imposto_mensal(5000) == 0
    assert imposto_mensal(4999.99) == 0


def test_acima_da_isencao_marginal():
    # excedente 1000 na 1ª faixa de estimativa (7,5%)
    assert imposto_mensal(6000) == 75.0


def test_faixas_marginais_somam_fatias():
    # 1000*7,5% + 1500*15% + 500*22,5% = 75+225+112,5
    assert imposto_mensal(8000) == 412.5


def test_faixa_final_sem_teto():
    assert imposto_mensal(20000) > imposto_mensal(10000)


def test_renda_negativa_rejeitada():
    with pytest.raises(ValueError):
        imposto_mensal(-1)


def test_faixas_invalidas():
    with pytest.raises(ValueError):
        imposto_mensal(9000, faixas=[])
    with pytest.raises(ValueError):
        imposto_mensal(
            9000,
            faixas=[
                {"largura_mensal": None, "aliquota_pct": 10},
                {"largura_mensal": 100, "aliquota_pct": 20},
            ],
        )
    with pytest.raises(ValueError):
        imposto_mensal(
            9000,
            faixas=[
                {"largura_mensal": 100, "aliquota_pct": 20},
                {"largura_mensal": None, "aliquota_pct": 10},
            ],
        )


def test_retencao_fonte_isenta():
    r = retencao_fonte(4800)
    assert r["retencao_periodo"] == 0 and r["isenta_na_fonte"]


def test_retencao_fonte_meses():
    r = retencao_fonte(6000, meses=6)
    assert r["retencao_periodo"] == 450.0 and r["renda_periodo"] == 36000


def test_meses_invalidos():
    with pytest.raises(ValueError):
        retencao_fonte(6000, meses=13)


def test_armadilha_duas_rendas():
    r = duas()
    assert r["retencao_total_fontes"] == 0
    assert r["imposto_ajuste_sem_pgbl"] > 0
    assert r["armadilha_duas_rendas"] is True
    assert r["todas_isentas_na_fonte"] is True


def test_uma_fonte_isenta_sem_armadilha():
    r = projecao([{"nome": "A", "renda_mensal": 4800}])
    assert r["saldo_ajuste_sem_pgbl"] == 0
    assert r["armadilha_duas_rendas"] is False


def test_soma_das_fontes():
    r = duas(4000, 3000)
    assert r["renda_anual_total"] == 84000
    assert r["renda_mensal_media_somada"] == 7000


def test_fonte_alta_gera_restituicao_ou_saldo_menor():
    r = projecao([{"nome": "A", "renda_mensal": 9000}])
    assert r["retencao_total_fontes"] == r["imposto_ajuste_sem_pgbl"]
    assert r["saldo_ajuste_sem_pgbl"] == 0


def test_deducoes_reduzem_base():
    sem = duas()
    com = duas(deducoes_anuais=12000)
    assert com["imposto_ajuste_sem_pgbl"] < sem["imposto_ajuste_sem_pgbl"]


def test_pgbl_dentro_do_prazo_economia():
    r = duas(aporte_pgbl=6000, data_aporte=date(2026, 12, 31))
    assert r["pgbl"]["dedutivel"] == 6000
    assert r["economia_pgbl"] > 0
    assert r["saldo_ajuste_com_pgbl"] < r["saldo_ajuste_sem_pgbl"]


def test_pgbl_fora_do_prazo_zero():
    r = duas(aporte_pgbl=6000, data_aporte=date(2027, 1, 1))
    assert r["pgbl"]["dedutivel"] == 0
    assert r["pgbl"]["dentro_do_prazo"] is False
    assert r["economia_pgbl"] == 0


def test_pgbl_teto_percentual():
    e = efeito_pgbl(115200, 50000, limite_pct=12)
    assert e["teto_dedutivel"] == 13824.0
    assert e["dedutivel"] == 13824.0
    assert e["excedente_nao_dedutivel"] == 36176.0


def test_pgbl_limite_editavel():
    assert efeito_pgbl(100000, 50000, limite_pct=0)["dedutivel"] == 0
    assert efeito_pgbl(100000, 50000, limite_pct=50)["dedutivel"] == 50000


def test_pgbl_dias_ate_prazo():
    e = efeito_pgbl(100000, 1000, data_aporte=date(2026, 12, 15))
    assert e["dias_ate_prazo"] == 16


def test_pgbl_invalido():
    with pytest.raises(ValueError):
        efeito_pgbl(-1, 100)
    with pytest.raises(ValueError):
        efeito_pgbl(1000, 100, limite_pct=101)


def test_projecao_sem_fonte():
    with pytest.raises(ValueError):
        projecao([])


def test_projecao_fonte_sem_nome():
    with pytest.raises(ValueError):
        projecao([{"nome": " ", "renda_mensal": 1000}])


def test_isencao_editavel():
    r = duas(isencao_mensal=10000)
    assert r["imposto_ajuste_sem_pgbl"] == 0


def test_exportar_csv_conteudo_e_ressalva():
    csv_txt = exportar_csv(duas(aporte_pgbl=6000))
    assert "renda_anual_total" in csv_txt
    assert "estimativa" in csv_txt
    assert "2026-12-31" in csv_txt


def test_exportar_csv_neutraliza_formula():
    r = projecao([{"nome": "=2+2", "renda_mensal": 4800}, {"nome": "@soma", "renda_mensal": 4800}])
    csv_txt = exportar_csv(r)
    assert "'=2+2" in csv_txt and "'@soma" in csv_txt


def test_exportar_json_valido():
    import json

    dados = json.loads(exportar_json(duas()))
    assert dados["armadilha_duas_rendas"] is True


def test_exportar_texto_ptbr():
    txt = exportar_texto(duas(aporte_pgbl=6000))
    assert "R$" in txt and "contador" in txt and "Ressalva" in txt


def test_natureza_declarada():
    assert "não é apuração oficial" in duas()["natureza"]
