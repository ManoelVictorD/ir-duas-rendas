from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
HTML = (RAIZ / "docs/index.html").read_text("utf-8")
JS = (RAIZ / "docs/app.js").read_text("utf-8")
CSS = (RAIZ / "docs/styles.css").read_text("utf-8")


def test_csp_sem_frame_ancestors():
    assert "Content-Security-Policy" in HTML
    assert "frame-ancestors" not in HTML


def test_sem_http_e_sem_console():
    assert "http://" not in HTML
    assert "http://" not in JS.replace("http://www.w3.org/2000/svg", "")  # namespace SVG, nao rede
    assert "console." not in JS


def test_frame_buster():
    assert "window.top !== window.self" in JS


def test_controles_principais():
    for id_ in (
        "renda-a",
        "renda-b",
        "isencao",
        "aporte",
        "data-aporte",
        "exp-csv",
        "exp-json",
        "exp-txt",
        "faixas",
    ):
        assert f'id="{id_}"' in HTML


def test_exportacao_e_formula():
    assert "csvExport" in JS and "celula" in JS and "Blob" in JS


def test_identidade_propria():
    assert "#5b2333" in CSS
    assert "#0A1628" not in CSS and "#00D4B8" not in CSS


def test_estimativa_declarada_na_demo():
    assert "estimativa editável" in HTML
    assert "não são tabela oficial" in HTML


def test_security_txt():
    txt = (RAIZ / "docs/.well-known/security.txt").read_text("utf-8")
    assert "ir-duas-rendas" in txt and "Expires:" in txt


def test_relatorio_sem_script():
    rel = (RAIZ / "report/index.html").read_text("utf-8")
    assert "<script" not in rel
    assert "Content-Security-Policy" in rel
    assert "http://" not in rel


def test_matriz_testes_linkada():
    assert (RAIZ / "docs/MATRIZ-TESTES.md").exists()
