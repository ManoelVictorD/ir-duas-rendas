"""Regressão do alerta CodeQL js/log-injection (#1 a #4 em
scripts/console-check.mjs).

Mensagem vinda da página do navegador era impressa crua no log: uma
quebra de linha embutida forjava uma segunda linha de log. A correção
troca quebras de linha por espaço e imprime via JSON.stringify, que
escapa qualquer resíduo antes de chegar ao log (onda H1, 19/12/2026:
o semQuebra sozinho não foi reconhecido como sanitizador pelo CodeQL).
"""

import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SCRIPT = RAIZ / "scripts" / "console-check.mjs"


def test_log_injection_valor_logado_sem_quebra_de_linha():
    codigo = SCRIPT.read_text(encoding="utf-8")
    assert "semQuebra" in codigo
    assert r"replace(/[\r\n" in codigo, "sanitizador de quebras presente"
    assert "JSON.stringify(semQuebra(" in codigo, "log escapado via JSON"
    # Nenhum console.log/error imprime variável crua da página, nem
    # só com semQuebra sem o escape do JSON.stringify.
    for linha in codigo.splitlines():
        if "console.log" in linha or "console.error" in linha:
            assert "${m." not in linha, linha
            assert "${m}" not in linha, linha
            assert "${state}" not in linha, linha
            assert "${text}" not in linha, linha
            assert "${semQuebra(" not in linha, linha
