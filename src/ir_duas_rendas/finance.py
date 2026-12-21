"""Cálculo da projeção: retenção por fonte × ajuste anual, PGBL e exportação.

Premissa da dor (lote aprovado): a isenção do IR até R$ 5.000/mês é
aplicada por fonte pagadora. Quem tem duas rendas abaixo do teto em
cada fonte pode não sofrer retenção nenhuma e, mesmo assim, ter imposto
no ajuste anual, quando as fontes são somadas.

Honestidade do modelo: as faixas/alíquotas aqui são PARÂMETROS
EDITÁVEIS de estimativa, declarados como tal em toda a interface.
Este projeto NÃO reproduz tabela oficial além da premissa acima:
quem usa informa (ou ajusta) as faixas marginais sobre o excedente
acima da isenção, o percentual-limite do PGBL e os valores das fontes.
Cenários do dataset são sintéticos e declarados.

Modelo marginal (transparente e reproduzível):
- imposto(base, isenção, faixas): zero até a isenção; acima dela, cada
  faixa (largura_mensal, alíquota_pct) incide só sobre a fatia do
  excedente dentro da faixa; a última faixa pode ter largura infinita
  (None).
- retenção por fonte: imposto(renda_mensal_da_fonte) × meses.
- ajuste anual: imposto(renda_anual_total / 12) × 12, ou seja, a soma
  das fontes é projetada como uma renda mensal média única — é a
  comparação que revela a armadilha. Deduções anuais informadas e o
  aporte PGBL dedutível reduzem a base anual antes do cálculo.
- PGBL: dedução limitada a percentual editável da renda anual
  tributável e só conta se o aporte ocorrer até 31/12/2026 (prazo da
  premissa); aporte depois do prazo entra com dedução zero e aviso.
"""

from __future__ import annotations

import csv
import io
import json
import math
from datetime import date

ISENCAO_MENSAL_PADRAO = 5000.0
PRAZO_PGBL = date(2026, 12, 31)
# Faixas marginais de ESTIMATIVA (editáveis na demo e via parâmetro).
# Não são tabela oficial: largura do excedente mensal x alíquota.
FAIXAS_ESTIMATIVA: list[dict] = [
    {"largura_mensal": 1000.0, "aliquota_pct": 7.5},
    {"largura_mensal": 1500.0, "aliquota_pct": 15.0},
    {"largura_mensal": 2500.0, "aliquota_pct": 22.5},
    {"largura_mensal": None, "aliquota_pct": 27.5},
]
LIMITE_PGBL_PCT_PADRAO = 12.0  # parâmetro editável, confirmar com contador


def _finito(nome: str, valor: float) -> float:
    """NaN/inf nunca viram número silencioso (NaN virava imposto 0,0)."""
    if not math.isfinite(valor):
        raise ValueError(f"{nome} não finito")
    return valor


def _validar_faixas(faixas: list[dict]) -> list[dict]:
    if not faixas:
        raise ValueError("faixas vazias")
    anterior = -1.0
    for i, faixa in enumerate(faixas):
        aliq = _finito("alíquota", float(faixa["aliquota_pct"]))
        if not 0 <= aliq < 100:
            raise ValueError("alíquota fora de [0, 100)")
        if aliq < anterior:
            raise ValueError("alíquotas devem ser não decrescentes")
        anterior = aliq
        largura = faixa.get("largura_mensal")
        if largura is None:
            if i != len(faixas) - 1:
                raise ValueError("faixa sem largura só pode ser a última")
        elif _finito("largura de faixa", float(largura)) <= 0:
            raise ValueError("largura de faixa deve ser positiva")
    return faixas


def imposto_mensal(
    renda_mensal: float,
    isencao_mensal: float = ISENCAO_MENSAL_PADRAO,
    faixas: list[dict] | None = None,
) -> float:
    """Imposto mensal estimado sobre uma renda, com isenção e faixas marginais."""
    _finito("renda mensal", renda_mensal)
    _finito("isenção mensal", isencao_mensal)
    if renda_mensal < 0:
        raise ValueError("renda negativa")
    if isencao_mensal < 0:
        raise ValueError("isenção negativa")
    faixas = _validar_faixas(FAIXAS_ESTIMATIVA if faixas is None else faixas)
    excedente = max(0.0, renda_mensal - isencao_mensal)
    imposto = 0.0
    restante = excedente
    for faixa in faixas:
        if restante <= 0:
            break
        largura = faixa.get("largura_mensal")
        fatia = restante if largura is None else min(restante, float(largura))
        imposto += fatia * float(faixa["aliquota_pct"]) / 100
        restante -= fatia
    return round(imposto, 2)


def retencao_fonte(
    renda_mensal: float,
    meses: int = 12,
    isencao_mensal: float = ISENCAO_MENSAL_PADRAO,
    faixas: list[dict] | None = None,
) -> dict:
    """Retenção estimada de UMA fonte pagadora no período."""
    if not 1 <= meses <= 12:
        raise ValueError("meses fora de [1, 12]")
    mensal = imposto_mensal(renda_mensal, isencao_mensal, faixas)
    return {
        "renda_mensal": round(renda_mensal, 2),
        "meses": meses,
        "renda_periodo": round(renda_mensal * meses, 2),
        "retencao_mensal": mensal,
        "retencao_periodo": round(mensal * meses, 2),
        "isenta_na_fonte": renda_mensal <= isencao_mensal,
    }


def efeito_pgbl(
    renda_anual: float,
    aporte: float,
    limite_pct: float = LIMITE_PGBL_PCT_PADRAO,
    data_aporte: date | None = None,
    prazo: date = PRAZO_PGBL,
) -> dict:
    """Dedução estimada do aporte PGBL, com teto percentual e prazo 31/12."""
    _finito("renda anual", renda_anual)
    _finito("aporte", aporte)
    _finito("limite percentual", limite_pct)
    if renda_anual < 0 or aporte < 0:
        raise ValueError("renda/aporte negativo")
    if not 0 <= limite_pct <= 100:
        raise ValueError("limite percentual fora de [0, 100]")
    teto = round(renda_anual * limite_pct / 100, 2)
    dentro_do_prazo = data_aporte is None or data_aporte <= prazo
    dedutivel = round(min(aporte, teto), 2) if dentro_do_prazo else 0.0
    return {
        "aporte": round(aporte, 2),
        "limite_pct": limite_pct,
        "teto_dedutivel": teto,
        "dedutivel": dedutivel,
        "excedente_nao_dedutivel": round(max(0.0, aporte - dedutivel), 2),
        "dentro_do_prazo": dentro_do_prazo,
        "prazo": prazo.isoformat(),
        "dias_ate_prazo": (prazo - data_aporte).days if data_aporte else None,
    }


def projecao(
    fontes: list[dict],
    isencao_mensal: float = ISENCAO_MENSAL_PADRAO,
    faixas: list[dict] | None = None,
    deducoes_anuais: float = 0.0,
    aporte_pgbl: float = 0.0,
    limite_pgbl_pct: float = LIMITE_PGBL_PCT_PADRAO,
    data_aporte: date | None = None,
) -> dict:
    """Projeção completa: retenção somada por fonte × imposto do ajuste anual.

    fontes: [{"nome": str, "renda_mensal": float, "meses": int}, ...]
    saldo_ajuste > 0 = imposto estimado a pagar na declaração;
    saldo_ajuste < 0 = restituição estimada.
    """
    if not fontes:
        raise ValueError("nenhuma fonte informada")
    _finito("deduções anuais", deducoes_anuais)
    if deducoes_anuais < 0:
        raise ValueError("deduções negativas")
    faixas = _validar_faixas(FAIXAS_ESTIMATIVA if faixas is None else faixas)
    detalhes = []
    for fonte in fontes:
        nome = str(fonte.get("nome") or "").strip()
        if not nome:
            raise ValueError("fonte sem nome")
        d = retencao_fonte(
            float(fonte["renda_mensal"]),
            int(fonte.get("meses", 12)),
            isencao_mensal,
            faixas,
        )
        d["nome"] = nome
        detalhes.append(d)
    renda_anual = round(sum(d["renda_periodo"] for d in detalhes), 2)
    retencao_total = round(sum(d["retencao_periodo"] for d in detalhes), 2)
    pgbl = efeito_pgbl(renda_anual, aporte_pgbl, limite_pgbl_pct, data_aporte)

    def imposto_anual(base_anual: float) -> float:
        # Renda mensal média única x 12: a soma das fontes no ajuste.
        return round(imposto_mensal(base_anual / 12, isencao_mensal, faixas) * 12, 2)

    base_sem_pgbl = max(0.0, renda_anual - deducoes_anuais)
    base_com_pgbl = max(0.0, base_sem_pgbl - pgbl["dedutivel"])
    imposto_sem = imposto_anual(base_sem_pgbl)
    imposto_com = imposto_anual(base_com_pgbl)
    return {
        "fontes": detalhes,
        "isencao_mensal": isencao_mensal,
        "faixas_estimativa": faixas,
        "renda_anual_total": renda_anual,
        "renda_mensal_media_somada": round(renda_anual / 12, 2),
        "retencao_total_fontes": retencao_total,
        "todas_isentas_na_fonte": all(d["isenta_na_fonte"] for d in detalhes),
        "deducoes_anuais": round(deducoes_anuais, 2),
        "pgbl": pgbl,
        "base_anual_sem_pgbl": round(base_sem_pgbl, 2),
        "base_anual_com_pgbl": round(base_com_pgbl, 2),
        "imposto_ajuste_sem_pgbl": imposto_sem,
        "imposto_ajuste_com_pgbl": imposto_com,
        "economia_pgbl": round(imposto_sem - imposto_com, 2),
        "saldo_ajuste_sem_pgbl": round(imposto_sem - retencao_total, 2),
        "saldo_ajuste_com_pgbl": round(imposto_com - retencao_total, 2),
        "armadilha_duas_rendas": (retencao_total == 0 and imposto_sem > 0),
        "natureza": "estimativa com faixas editáveis; não é apuração oficial",
    }


def _celula_segura(valor) -> str:
    """Neutraliza injeção de fórmula em planilha na exportação CSV."""
    texto = "" if valor is None else str(valor)
    if texto[:1] in ("=", "+", "-", "@", "\t", "\r"):
        return "'" + texto
    return texto


def exportar_csv(resultado: dict) -> str:
    """CSV para o contador: fontes, retenção, ajuste e PGBL, com ressalvas."""
    buf = io.StringIO()
    w = csv.writer(buf, lineterminator="\n")
    w.writerow(["secao", "item", "valor_brl", "obs"])
    for f in resultado["fontes"]:
        w.writerow(
            [
                _celula_segura("fonte"),
                _celula_segura(f["nome"]),
                f"{f['renda_periodo']:.2f}",
                f"renda mensal {f['renda_mensal']:.2f} x {f['meses']} meses",
            ]
        )
        w.writerow(
            [
                _celula_segura("retencao"),
                _celula_segura(f["nome"]),
                f"{f['retencao_periodo']:.2f}",
                "isenta na fonte" if f["isenta_na_fonte"] else "com retenção",
            ]
        )
    linhas = [
        ("ajuste", "renda_anual_total", resultado["renda_anual_total"], ""),
        ("ajuste", "retencao_total_fontes", resultado["retencao_total_fontes"], ""),
        (
            "ajuste",
            "imposto_ajuste_sem_pgbl",
            resultado["imposto_ajuste_sem_pgbl"],
            "estimativa",
        ),
        (
            "ajuste",
            "saldo_ajuste_sem_pgbl",
            resultado["saldo_ajuste_sem_pgbl"],
            "positivo = a pagar; negativo = restituição estimada",
        ),
        (
            "pgbl",
            "aporte",
            resultado["pgbl"]["aporte"],
            f"prazo {resultado['pgbl']['prazo']}",
        ),
        (
            "pgbl",
            "dedutivel",
            resultado["pgbl"]["dedutivel"],
            f"teto {resultado['pgbl']['limite_pct']}% da renda anual (editável)",
        ),
        ("pgbl", "economia_estimada", resultado["economia_pgbl"], "estimativa"),
        (
            "ajuste",
            "saldo_ajuste_com_pgbl",
            resultado["saldo_ajuste_com_pgbl"],
            "estimativa",
        ),
    ]
    for secao, item, valor, obs in linhas:
        w.writerow(
            [
                _celula_segura(secao),
                _celula_segura(item),
                f"{valor:.2f}",
                _celula_segura(obs),
            ]
        )
    w.writerow(
        [
            _celula_segura("ressalva"),
            _celula_segura("natureza"),
            "",
            _celula_segura(resultado["natureza"]),
        ]
    )
    return buf.getvalue()


def exportar_json(resultado: dict) -> str:
    return json.dumps(resultado, ensure_ascii=False, indent=2, sort_keys=True) + "\n"


def exportar_texto(resultado: dict) -> str:
    """Resumo em texto puro para colar em e-mail/mensagem ao contador."""

    def brl(v: float) -> str:
        return "R$ " + f"{v:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    linhas = [
        "IR Duas Rendas — projeção do ajuste anual para o contador (estimativa)",
        "",
    ]
    for f in resultado["fontes"]:
        linhas.append(
            f"- {f['nome']}: {brl(f['renda_mensal'])}/mês x {f['meses']} "
            f"= {brl(f['renda_periodo'])}; retenção estimada "
            f"{brl(f['retencao_periodo'])}" + (" (isenta na fonte)" if f["isenta_na_fonte"] else "")
        )
    linhas += [
        "",
        f"Renda anual somada: {brl(resultado['renda_anual_total'])}",
        f"Retenção total nas fontes: {brl(resultado['retencao_total_fontes'])}",
        f"Imposto estimado do ajuste (sem PGBL): {brl(resultado['imposto_ajuste_sem_pgbl'])}",
        (
            f"Saldo estimado sem PGBL: {brl(resultado['saldo_ajuste_sem_pgbl'])} "
            "(positivo = a pagar)"
        ),
        (
            f"PGBL: aporte {brl(resultado['pgbl']['aporte'])}, dedutível "
            f"{brl(resultado['pgbl']['dedutivel'])} até {resultado['pgbl']['prazo']}; "
            f"economia estimada {brl(resultado['economia_pgbl'])}"
        ),
        f"Saldo estimado com PGBL: {brl(resultado['saldo_ajuste_com_pgbl'])}",
        "",
        "Ressalva: " + resultado["natureza"] + ". Confirmar tabela, "
        "deduções e enquadramento com a contabilidade.",
    ]
    return "\n".join(linhas) + "\n"
