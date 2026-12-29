import random
from ir_duas_rendas.validate import ErroValidacao, ler_csv


def test_fuzz_bytes_aleatorios(tmp_path):
    rng = random.Random(42)
    for i in range(200):
        dados = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 300)))
        p = tmp_path / f"f{i}.csv"
        p.write_bytes(dados)
        try:
            ler_csv(p, ["a", "b"])
        except (ErroValidacao, UnicodeDecodeError):
            # ESP-17: byte aleatório recusado é o resultado esperado;
            # outra exceção reprova o teste.
            pass


def test_fuzz_campos_hostis(tmp_path):
    hostis = ["=cmd", "+cmd", "@cmd", "-cmd", "a" * 5000, "'; DROP", "<script>"]
    for i, valor in enumerate(hostis):
        p = tmp_path / f"h{i}.csv"
        p.write_text("a\n" + valor.replace("\n", " ") + "\n", encoding="utf-8")
        try:
            linhas = ler_csv(p, ["a"])
            assert linhas[0]["a"] == valor
        except ErroValidacao:
            # ESP-17: campo hostil recusado é o resultado esperado;
            # outra exceção reprova o teste.
            pass
