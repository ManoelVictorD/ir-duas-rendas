"""Validação estrita dos CSVs de entrada (fuzz-friendly).

Regra do projeto: cenário sintético é declarado sintético; parâmetro de
estimativa é declarado estimativa; item sem confirmação oficial fica em
a_verificar.csv, fora da vitrine. Nenhuma linha pode se declarar
"oficial" — a única premissa dada é a isenção até R$ 5 mil por fonte
pagadora e o prazo do PGBL em 31/12/2026.
"""

from __future__ import annotations

import csv
import re
from datetime import date
from pathlib import Path

MAX_LINHAS = 100_000
MAX_CAMPO = 2_000


class ErroValidacao(ValueError):
    pass


def ler_csv(caminho: Path, colunas: list[str]) -> list[dict]:
    texto = caminho.read_bytes()
    if len(texto) > 5_000_000:
        raise ErroValidacao(f"{caminho.name}: arquivo grande demais")
    try:
        decodificado = texto.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ErroValidacao(f"{caminho.name}: não é UTF-8") from exc
    if "\x00" in decodificado:
        raise ErroValidacao(f"{caminho.name}: contém NUL")
    leitor = csv.DictReader(decodificado.splitlines())
    if leitor.fieldnames != colunas:
        raise ErroValidacao(f"{caminho.name}: cabeçalho {leitor.fieldnames} != {colunas}")
    linhas = []
    for i, linha in enumerate(leitor, start=2):
        if i > MAX_LINHAS:
            raise ErroValidacao(f"{caminho.name}: linhas demais")
        if None in linha:
            raise ErroValidacao(f"{caminho.name}:{i}: colunas excedentes")
        for valor in linha.values():
            if not isinstance(valor, str) or len(valor) > MAX_CAMPO:
                raise ErroValidacao(f"{caminho.name}:{i}: campo inválido")
            if valor[:1] in ("=", "+", "@") or (
                valor[:1] == "-" and not re.fullmatch(r"-\d+(\.\d+)?", valor)
            ):
                raise ErroValidacao(f"{caminho.name}:{i}: fórmula suspeita")
        linhas.append({k: v.strip() for k, v in linha.items()})
    return linhas


def _data(valor: str, ctx: str) -> date:
    try:
        return date.fromisoformat(valor)
    except ValueError as exc:
        raise ErroValidacao(f"{ctx}: data inválida {valor!r}") from exc


def _numero(valor: str, ctx: str, minimo: float, maximo: float) -> float:
    try:
        numero = float(valor)
    except ValueError as exc:
        raise ErroValidacao(f"{ctx}: não numérico {valor!r}") from exc
    if not minimo <= numero <= maximo:
        raise ErroValidacao(f"{ctx}: fora de [{minimo}, {maximo}]: {numero}")
    return numero


def validar_fontes(linhas: list[dict]) -> dict[str, dict]:
    fontes = {}
    for linha in linhas:
        fid = linha["fonte_id"]
        if not re.fullmatch(r"[a-z0-9][a-z0-9-]{2,60}", fid):
            raise ErroValidacao(f"fonte_id inválido: {fid!r}")
        if fid in fontes:
            raise ErroValidacao(f"fonte duplicada: {fid}")
        if linha["url"] and not linha["url"].startswith("https://"):
            raise ErroValidacao(f"{fid}: URL não é https")
        _data(linha["data_acesso"], fid)
        if linha["tipo"] not in {"premissa_aprovada", "referencia_geral"}:
            raise ErroValidacao(f"{fid}: tipo inválido {linha['tipo']!r}")
        fontes[fid] = linha
    if not fontes:
        raise ErroValidacao("nenhuma fonte")
    return fontes


def validar_parametros(linhas: list[dict], fontes: dict) -> list[dict]:
    vistos = set()
    for linha in linhas:
        nome = linha["parametro"]
        if nome in vistos:
            raise ErroValidacao(f"parâmetro duplicado: {nome}")
        vistos.add(nome)
        # Trava central: nenhum parâmetro se declara oficial.
        if linha["natureza"] not in {"premissa", "estimativa_editavel"}:
            raise ErroValidacao(
                f"{nome}: natureza {linha['natureza']!r} proibida — "
                "parâmetro é premissa dada ou estimativa editável, nunca oficial"
            )
        if linha["fonte_id"] not in fontes:
            raise ErroValidacao(f"{nome}: fonte desconhecida")
        if not linha["obs"]:
            raise ErroValidacao(f"{nome}: sem observação")
    obrigatorios = {
        "isencao_mensal_por_fonte",
        "prazo_pgbl",
        "limite_pgbl_pct",
        "faixas_marginais",
    }
    if not obrigatorios <= vistos:
        raise ErroValidacao(f"parâmetros obrigatórios faltando: {obrigatorios - vistos}")
    return linhas


def validar_cenarios(linhas: list[dict]) -> list[dict]:
    rotulos = set()
    for linha in linhas:
        if linha["rotulo"] in rotulos:
            raise ErroValidacao(f"cenário duplicado: {linha['rotulo']}")
        rotulos.add(linha["rotulo"])
        if linha["natureza"] != "sintetico":
            raise ErroValidacao("cenário sem declaração de sintético")
        _numero(linha["fonte_a_mensal"], "cenario", 0, 1_000_000)
        _numero(linha["fonte_b_mensal"], "cenario", 0, 1_000_000)
        _numero(linha["aporte_pgbl"], "cenario", 0, 1_000_000)
        meses = _numero(linha["meses"], "cenario", 1, 12)
        if meses != int(meses):
            raise ErroValidacao("meses não inteiro")
    if len(linhas) < 12:
        raise ErroValidacao("grade de cenários pequena demais")
    return linhas


def validar_a_verificar(linhas: list[dict], fontes: dict) -> list[dict]:
    for linha in linhas:
        if linha["fonte_consultada"] not in fontes:
            raise ErroValidacao(f"{linha['item']}: fonte desconhecida")
        if not linha["motivo"] or not linha["status"]:
            raise ErroValidacao(f"{linha['item']}: sem motivo/status")
        _data(linha["data_consulta"], linha["item"])
    return linhas


COLUNAS = {
    "fontes.csv": ["fonte_id", "titulo", "editor", "url", "data_acesso", "tipo"],
    "parametros.csv": ["parametro", "valor", "natureza", "fonte_id", "obs"],
    "cenarios.csv": [
        "rotulo",
        "fonte_a_mensal",
        "fonte_b_mensal",
        "meses",
        "aporte_pgbl",
        "natureza",
    ],
    "a_verificar.csv": [
        "item",
        "status",
        "motivo",
        "fonte_consultada",
        "data_consulta",
    ],
}


def validar_tudo(raw: Path) -> dict:
    dados = {nome: ler_csv(raw / nome, cols) for nome, cols in COLUNAS.items()}
    fontes = validar_fontes(dados["fontes.csv"])
    validar_parametros(dados["parametros.csv"], fontes)
    validar_cenarios(dados["cenarios.csv"])
    validar_a_verificar(dados["a_verificar.csv"], fontes)
    resultado: dict = dict(dados)
    resultado["fontes_dict"] = fontes
    return resultado
