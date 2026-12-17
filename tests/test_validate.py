from pathlib import Path
import pytest
from ir_duas_rendas.validate import (
    ErroValidacao,
    ler_csv,
    validar_cenarios,
    validar_parametros,
    validar_tudo,
)

RAIZ = Path(__file__).resolve().parents[1]


def test_dataset_valido():
    dados = validar_tudo(RAIZ / "data/raw")
    assert len(dados["cenarios.csv"]) >= 12


def test_parametro_oficial_proibido():
    fontes = {"f1": {}}
    linhas = [
        {
            "parametro": "isencao_mensal_por_fonte",
            "valor": "5000",
            "natureza": "oficial",
            "fonte_id": "f1",
            "obs": "x",
        }
    ]
    with pytest.raises(ErroValidacao):
        validar_parametros(linhas, fontes)


def test_cenario_sem_declaracao_sintetico():
    linhas = [
        {
            "rotulo": f"c{i}",
            "fonte_a_mensal": "1",
            "fonte_b_mensal": "1",
            "meses": "12",
            "aporte_pgbl": "0",
            "natureza": "real",
        }
        for i in range(12)
    ]
    with pytest.raises(ErroValidacao):
        validar_cenarios(linhas)


def test_cabecalho_errado(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a,b\n1,2\n")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a", "c"])


def test_formula_rejeitada(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a\n=2+2\n")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a"])


def test_nul_rejeitado(tmp_path):
    p = tmp_path / "x.csv"
    p.write_bytes(b"a\n1\x002\n")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a"])


def test_utf8_invalido(tmp_path):
    p = tmp_path / "x.csv"
    p.write_bytes(b"a\n\xff\xfe\n")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a"])


def test_colunas_excedentes(tmp_path):
    p = tmp_path / "x.csv"
    p.write_text("a\n1,2\n")
    with pytest.raises(ErroValidacao):
        ler_csv(p, ["a"])
