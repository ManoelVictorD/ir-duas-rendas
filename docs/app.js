"use strict";
/* Frame-buster (baseline A7): Pages não permite X-Frame-Options. */
if (window.top !== window.self) {
  try {
    window.top.location = window.self.location.href;
  } catch (e) {
    document.documentElement.textContent = "";
  }
}
var D = window.DADOS;
var A = D.agregados;
function esc(v) {
  return String(v == null ? "" : v).replace(/&/g, "&amp;").replace(/</g, "&lt;")
    .replace(/>/g, "&gt;").replace(/"/g, "&quot;").replace(/'/g, "&#39;");
}
function brl(v) {
  if (v == null || !isFinite(v)) return "—";
  return Number(v).toLocaleString("pt-BR", { style: "currency", currency: "BRL" });
}
function el(id) { return document.getElementById(id); }
/* Renderizacao segura (ESP-04): DOM + textContent, zero innerHTML.
   Partes: string = texto; {b: texto} = negrito. */
function montar(no, partes) {
  no.textContent = "";
  partes.forEach(function (p) {
    if (typeof p === "string") { no.appendChild(document.createTextNode(p)); }
    else { var b = document.createElement("b"); b.textContent = p.b; no.appendChild(b); }
  });
}
function linhaTabela(celulas) {
  var tr = document.createElement("tr");
  celulas.forEach(function (c) {
    var td = document.createElement("td");
    if (c && typeof c === "object") { var s = document.createElement("strong");
      s.textContent = c.strong; td.appendChild(s); }
    else td.textContent = c;
    tr.appendChild(td);
  });
  return tr;
}

function num(id) { var v = Number(el(id).value); return isFinite(v) && v > 0 ? v : 0; }
function dataBr(iso) { var p = String(iso).split("-"); return p.length === 3 ? p[2] + "/" + p[1] + "/" + p[0] : iso; }

el("versao").textContent = "dataset v" + D.versao;
el("gerado").textContent = "gerado em " + dataBr(D.gerado_em);
el("kpi-cenarios").textContent = A.cenarios;
el("kpi-armadilha").textContent = A.cenarios_armadilha;
el("kpi-exemplo").textContent = brl(A.exemplo_duas_4800.saldo_ajuste_sem_pgbl);
el("kpi-pgbl").textContent = brl(A.exemplo_duas_4800.economia_pgbl);

/* Faixas editáveis (estimativa declarada) */
var faixasBox = el("faixas");
D.faixas_estimativa.forEach(function (f, i) {
  var lab = document.createElement("label");
  lab.textContent = "Faixa " + (i + 1) + " — largura (R$) / alíquota (%)";
  var larg = document.createElement("input");
  larg.type = "number"; larg.min = "0"; larg.step = "50";
  larg.id = "faixa-larg-" + i;
  larg.value = f.largura_mensal == null ? "" : f.largura_mensal;
  larg.placeholder = "sem teto";
  var aliq = document.createElement("input");
  aliq.type = "number"; aliq.min = "0"; aliq.max = "99"; aliq.step = "0.5";
  aliq.id = "faixa-aliq-" + i; aliq.value = f.aliquota_pct;
  lab.appendChild(larg); lab.appendChild(aliq);
  faixasBox.appendChild(lab);
});
function lerFaixas() {
  return D.faixas_estimativa.map(function (_, i) {
    var larg = el("faixa-larg-" + i).value;
    return {
      largura_mensal: larg === "" ? null : Math.max(0, Number(larg) || 0),
      aliquota_pct: Math.min(99, Math.max(0, Number(el("faixa-aliq-" + i).value) || 0))
    };
  });
}
function impostoMensal(renda, isencao, faixas) {
  var restante = Math.max(0, renda - isencao), imposto = 0;
  for (var i = 0; i < faixas.length && restante > 0; i++) {
    var fatia = faixas[i].largura_mensal == null ? restante
      : Math.min(restante, faixas[i].largura_mensal);
    imposto += fatia * faixas[i].aliquota_pct / 100;
    restante -= fatia;
  }
  return Math.round(imposto * 100) / 100;
}
var ultimo = null;
function projetar() {
  var isencao = num("isencao"), faixas = lerFaixas();
  var fontes = ["a", "b"].map(function (s) {
    var meses = Math.min(12, Math.max(1, Math.round(num("meses-" + s)) || 12));
    var renda = num("renda-" + s);
    var retMensal = impostoMensal(renda, isencao, faixas);
    return { nome: el("nome-" + s).value.trim() || ("Fonte " + s.toUpperCase()),
      renda_mensal: renda, meses: meses, renda_periodo: renda * meses,
      retencao_mensal: retMensal, retencao_periodo: retMensal * meses,
      isenta_na_fonte: renda <= isencao };
  });
  var rendaAnual = fontes.reduce(function (s, f) { return s + f.renda_periodo; }, 0);
  var retTotal = fontes.reduce(function (s, f) { return s + f.retencao_periodo; }, 0);
  var aporte = num("aporte"), limite = Math.min(100, num("limite-pgbl"));
  var dataAporte = el("data-aporte").value;
  var dentro = !dataAporte || dataAporte <= "2026-12-31";
  var teto = rendaAnual * limite / 100;
  var dedutivel = dentro ? Math.min(aporte, teto) : 0;
  function impostoAnual(base) {
    return Math.round(impostoMensal(Math.max(0, base) / 12, isencao, faixas) * 12 * 100) / 100;
  }
  var baseSem = Math.max(0, rendaAnual - num("deducoes"));
  var impSem = impostoAnual(baseSem);
  var impCom = impostoAnual(baseSem - dedutivel);
  ultimo = { fontes: fontes, isencao_mensal: isencao, faixas_estimativa: faixas,
    renda_anual_total: rendaAnual, retencao_total_fontes: retTotal,
    imposto_ajuste_sem_pgbl: impSem, saldo_ajuste_sem_pgbl: impSem - retTotal,
    pgbl: { aporte: aporte, limite_pct: limite, teto_dedutivel: teto,
      dedutivel: dedutivel, dentro_do_prazo: dentro, prazo: "2026-12-31" },
    economia_pgbl: impSem - impCom, saldo_ajuste_com_pgbl: impCom - retTotal,
    armadilha_duas_rendas: retTotal === 0 && impSem > 0,
    natureza: "estimativa com faixas editáveis; não é apuração oficial" };
  el("ret-a").textContent = "Retenção estimada: " + brl(fontes[0].retencao_periodo) +
    (fontes[0].isenta_na_fonte ? " (isenta nesta fonte)" : "");
  el("ret-b").textContent = "Retenção estimada: " + brl(fontes[1].retencao_periodo) +
    (fontes[1].isenta_na_fonte ? " (isenta nesta fonte)" : "");
  if (["a", "b"].some(function (sufixo) { return Number(el("renda-" + sufixo).value) < 0; })) {
    montar(el("resultado"), [{ b: "Valor inválido:" }, " renda mensal não pode ser negativa — corrija a fonte e a projeção volta."]);
    return;
  }
  if (rendaAnual === 0) {
    montar(el("resultado"), [{ b: "Nenhuma renda informada ainda:" }, " preencha ao menos uma fonte acima e a projeção do ajuste aparece aqui."]);
    return;
  }
  montar(el("resultado"), ["Renda anual somada: ", { b: brl(rendaAnual) },
    " · retenção nas fontes: ", { b: brl(retTotal) },
    " · imposto estimado do ajuste: ", { b: brl(impSem) },
    " · saldo: ", { b: brl(ultimo.saldo_ajuste_sem_pgbl) }]
    .concat(ultimo.armadilha_duas_rendas
      ? [" — ", { b: "armadilha das duas rendas" }, ": nada retido, imposto no ajuste."]
      : ["."]));
  montar(el("resultado-pgbl"), ["Aporte de ", { b: brl(aporte) },
    " · dedutível estimado: ", { b: brl(dedutivel) },
    " (teto de " + limite + "% = " + brl(teto) + ")"]
    .concat(dentro ? [] : [" — ", { b: "fora do prazo de 31/12/2026: dedução zero" }])
    .concat([" · economia estimada: ", { b: brl(ultimo.economia_pgbl) },
      " · saldo com PGBL: ", { b: brl(ultimo.saldo_ajuste_com_pgbl) }, "."]));
  grafico(el("grafico"), retTotal, impSem, impCom);
}
function grafico(no, ret, sem, com) {
  var NS = "http://www.w3.org/2000/svg";
  var itens = [["Retenção nas fontes", ret, "#30638e"],
    ["Imposto do ajuste", sem, "#b23a48"], ["Ajuste com PGBL", com, "#5b2333"]];
  var maximo = Math.max(ret, sem, com, 1), largura = 920, altura = 260, base = 210;
  var svg = document.createElementNS(NS, "svg");
  svg.setAttribute("viewBox", "0 0 " + largura + " " + altura);
  svg.setAttribute("width", "100%"); svg.setAttribute("role", "img");
  svg.setAttribute("aria-label", "Retenção nas fontes versus imposto do ajuste anual");
  function elem(nome, attrs, texto) {
    var e = document.createElementNS(NS, nome);
    Object.keys(attrs).forEach(function (k) { e.setAttribute(k, attrs[k]); });
    if (texto != null) e.textContent = texto;
    svg.appendChild(e);
  }
  itens.forEach(function (it, i) {
    var h = (base - 40) * it[1] / maximo, x = 110 + i * 270, y = base - h;
    elem("rect", { x: x, y: y, width: 170, height: h, fill: it[2] });
    elem("text", { x: x + 85, y: y - 8, "text-anchor": "middle",
      "font-size": 15, "font-weight": "bold" }, brl(it[1]));
    elem("text", { x: x + 85, y: base + 24, "text-anchor": "middle",
      "font-size": 14 }, it[0]);
  });
  elem("line", { x1: 60, y1: base, x2: largura - 40, y2: base,
    stroke: "#22223b", "stroke-width": 2 });
  no.textContent = ""; no.appendChild(svg);
}
/* Exportação local (Blob, sem rede) */
function baixar(nome, conteudo, tipo) {
  var url = URL.createObjectURL(new Blob([conteudo], { type: tipo }));
  var a = document.createElement("a");
  a.href = url; a.download = nome;
  document.body.appendChild(a); a.click(); a.remove();
  setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
}
function celula(v) {
  var t = String(v == null ? "" : v);
  return /^[ \t]*[=+\-@\t\r]/.test(t) ? "'" + t : t;
}
function csvExport() {
  var linhas = [["secao", "item", "valor_brl", "obs"]];
  ultimo.fontes.forEach(function (f) {
    linhas.push(["fonte", f.nome, f.renda_periodo.toFixed(2),
      "renda mensal " + f.renda_mensal.toFixed(2) + " x " + f.meses + " meses"]);
    linhas.push(["retencao", f.nome, f.retencao_periodo.toFixed(2),
      f.isenta_na_fonte ? "isenta na fonte" : "com retenção"]);
  });
  [["ajuste", "renda_anual_total", ultimo.renda_anual_total, ""],
   ["ajuste", "retencao_total_fontes", ultimo.retencao_total_fontes, ""],
   ["ajuste", "imposto_ajuste_sem_pgbl", ultimo.imposto_ajuste_sem_pgbl, "estimativa"],
   ["ajuste", "saldo_ajuste_sem_pgbl", ultimo.saldo_ajuste_sem_pgbl, "positivo = a pagar"],
   ["pgbl", "aporte", ultimo.pgbl.aporte, "prazo 2026-12-31"],
   ["pgbl", "dedutivel", ultimo.pgbl.dedutivel, "teto editável"],
   ["pgbl", "economia_estimada", ultimo.economia_pgbl, "estimativa"],
   ["ajuste", "saldo_ajuste_com_pgbl", ultimo.saldo_ajuste_com_pgbl, "estimativa"]
  ].forEach(function (l) { linhas.push([l[0], l[1], l[2].toFixed(2), l[3]]); });
  linhas.push(["ressalva", "natureza", "", ultimo.natureza]);
  return linhas.map(function (l) {
    return l.map(function (c) {
      var t = celula(c);
      return /[",\n]/.test(t) ? '"' + t.replace(/"/g, '""') + '"' : t;
    }).join(",");
  }).join("\n") + "\n";
}
function textoExport() {
  var linhas = ["IR Duas Rendas — projeção do ajuste anual (estimativa)", ""];
  ultimo.fontes.forEach(function (f) {
    linhas.push("- " + f.nome + ": " + brl(f.renda_mensal) + "/mês x " + f.meses +
      " = " + brl(f.renda_periodo) + "; retenção estimada " + brl(f.retencao_periodo));
  });
  linhas.push("", "Renda anual somada: " + brl(ultimo.renda_anual_total),
    "Retenção total nas fontes: " + brl(ultimo.retencao_total_fontes),
    "Saldo estimado sem PGBL: " + brl(ultimo.saldo_ajuste_sem_pgbl) + " (positivo = a pagar)",
    "PGBL dedutível: " + brl(ultimo.pgbl.dedutivel) + " até 31/12/2026; economia " +
      brl(ultimo.economia_pgbl),
    "Saldo estimado com PGBL: " + brl(ultimo.saldo_ajuste_com_pgbl), "",
    "Ressalva: " + ultimo.natureza + ". Confirmar com a contabilidade.");
  return linhas.join("\n") + "\n";
}
el("exp-csv").addEventListener("click", function () {
  baixar("ir-duas-rendas-contador.csv", csvExport(), "text/csv;charset=utf-8");
});
el("exp-json").addEventListener("click", function () {
  baixar("ir-duas-rendas-contador.json", JSON.stringify(ultimo, null, 2) + "\n",
    "application/json;charset=utf-8");
});
el("exp-txt").addEventListener("click", function () {
  baixar("ir-duas-rendas-contador.txt", textoExport(), "text/plain;charset=utf-8");
});
["nome-a", "renda-a", "meses-a", "nome-b", "renda-b", "meses-b", "isencao",
 "deducoes", "aporte", "limite-pgbl", "data-aporte"].forEach(function (id) {
  el(id).addEventListener("input", projetar);
});
faixasBox.addEventListener("input", projetar);
projetar();

(function () {
  var corpo = el("tabela-cenarios").querySelector("tbody");
  corpo.textContent = "";
  D.projecoes.forEach(function (p) {
    corpo.appendChild(linhaTabela([p.rotulo, brl(p.fonte_a_mensal),
      brl(p.fonte_b_mensal), brl(p.retencao_total_fontes),
      brl(p.imposto_ajuste_sem_pgbl), { strong: brl(p.saldo_ajuste_sem_pgbl) },
      p.armadilha_duas_rendas ? "sim" : "não"]));
  });
})();
(function () {
  var corpo = el("tabela-averificar").querySelector("tbody");
  corpo.textContent = "";
  D.a_verificar.forEach(function (l) {
    corpo.appendChild(linhaTabela([l.item.replace(/-/g, " "), l.status, l.motivo]));
  });
})();
document.querySelector?.("[data-estado=\"carregando\"]")?.remove();
