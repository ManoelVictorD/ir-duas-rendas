// console-check.mjs — A39: console do navegador totalmente silencioso.
//
// Auditoria quíntupla 15/12/2026: o CI só fazia grep estático, que não
// prova console silencioso. Este script abre a demo (docs/, servida
// localmente) num Chromium headless via DevTools Protocol — sem nenhuma
// dependência nova (WebSocket global do Node ≥24) — captura TODAS as
// mensagens do console, exceções não tratadas e entradas de log de erro
// durante o carregamento + interação real (preencher rendas, aporte,
// exportar CSV) e FALHA (exit 1) se houver qualquer mensagem.
//
// Uso: node scripts/console-check.mjs [--url http://127.0.0.1:4173/]
//                                     [--chrome /caminho/do/chrome]
// O binário pode vir de CHROME_PATH. Sem navegador, aborta com exit 2.
import { execSync, spawn } from "node:child_process";
import { existsSync, mkdtempSync, readdirSync } from "node:fs";
import { tmpdir } from "node:os";
import { homedir } from "node:os";
import { join } from "node:path";

const args = process.argv.slice(2);
let url = "http://127.0.0.1:4173/";
let chromeArg = null;
for (let i = 0; i < args.length; i += 1) {
  if (args[i] === "--url") url = args[++i];
  else if (args[i] === "--chrome") chromeArg = args[++i];
  else throw new Error(`argumento desconhecido: ${args[i]}`);
}

function findChrome() {
  if (chromeArg && existsSync(chromeArg)) return chromeArg;
  if (process.env.CHROME_PATH && existsSync(process.env.CHROME_PATH)) {
    return process.env.CHROME_PATH;
  }
  const cache = join(homedir(), ".cache", "ms-playwright");
  try {
    for (const entry of readdirSync(cache)) {
      if (entry.startsWith("chromium_headless_shell-")) {
        const p = join(cache, entry, "chrome-headless-shell-linux64", "chrome-headless-shell");
        if (existsSync(p)) return p;
      }
      if (entry.startsWith("chromium-")) {
        const p = join(cache, entry, "chrome-linux", "chrome");
        if (existsSync(p)) return p;
      }
    }
  } catch {
    // cache ausente — cai para o Chrome do sistema
  }
  for (const name of ["google-chrome-stable", "google-chrome", "chromium", "chromium-browser"]) {
    try {
      const found = execSync(`command -v ${name}`, {
        encoding: "utf8",
        stdio: ["ignore", "pipe", "ignore"],
      }).trim();
      if (found) return found;
    } catch {
      // próximo nome
    }
  }
  return null;
}

const executable = findChrome();
if (!executable) {
  console.error("ERRO: nenhum Chromium/Chrome encontrado (CHROME_PATH, cache do Playwright ou sistema).");
  process.exit(2);
}

const port = 9333;
const proc = spawn(
  executable,
  [
    "--headless",
    "--disable-gpu",
    "--no-sandbox",
    `--remote-debugging-port=${port}`,
    `--user-data-dir=${mkdtempSync(join(tmpdir(), "console-check-"))}`,
    "--remote-debugging-address=127.0.0.1",
    "about:blank",
  ],
  { stdio: "ignore" },
);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function waitJson(pathname) {
  for (let i = 0; i < 50; i += 1) {
    try {
      const res = await fetch(`http://127.0.0.1:${port}${pathname}`);
      if (res.ok) return await res.json();
    } catch {
      // ainda subindo
    }
    await sleep(200);
  }
  throw new Error("Chromium não respondeu no DevTools Protocol");
}

// Ruído do AMBIENTE (não do site): renderização por software do Chromium.
const AMBIENT_NOISE = [/SwiftShader/i, /GL Driver/i, /GPU process/i];
const messages = [];
const ignored = [];
function record(text) {
  if (AMBIENT_NOISE.some((re) => re.test(text))) ignored.push(text);
  else messages.push(text);
}

try {
  const targets = await waitJson("/json/list");
  const page = targets.find((t) => t.type === "page") ?? targets[0];
  const ws = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    ws.addEventListener("open", resolve, { once: true });
    ws.addEventListener("error", reject, { once: true });
  });
  let nextId = 1;
  const pending = new Map();
  ws.addEventListener("message", (event) => {
    const msg = JSON.parse(event.data);
    if (msg.id && pending.has(msg.id)) {
      pending.get(msg.id)(msg);
      pending.delete(msg.id);
      return;
    }
    if (msg.method === "Runtime.consoleAPICalled") {
      const text = (msg.params.args ?? [])
        .map((a) => a.value ?? a.description ?? "")
        .join(" ");
      record(`${msg.params.type}: ${text}`);
    } else if (msg.method === "Runtime.exceptionThrown") {
      record(`exception: ${msg.params.exceptionDetails?.text ?? "desconhecida"}`);
    } else if (msg.method === "Log.entryAdded" && msg.params.entry.level === "error") {
      record(`log: ${msg.params.entry.text}`);
    }
  });
  const send = (method, params = {}) =>
    new Promise((resolve) => {
      const id = nextId++;
      pending.set(id, resolve);
      ws.send(JSON.stringify({ id, method, params }));
    });

  await send("Runtime.enable");
  await send("Log.enable");
  await send("Page.enable");
  await send("Page.navigate", { url });
  await sleep(3000);

  // A demo tem que renderizar de verdade (não só HTTP 200) e a interação
  // real (rendas, aporte, exportação) tem que manter o console silencioso.
  const evalJs = async (expression) => {
    const res = await send("Runtime.evaluate", {
      expression,
      returnByValue: true,
      awaitPromise: true,
    });
    if (res.result?.exceptionDetails) {
      throw new Error(`evaluate falhou: ${expression.slice(0, 80)}`);
    }
    return res.result?.result?.value;
  };
  const versao = await evalJs("document.getElementById('versao')?.textContent ?? ''");
  if (!String(versao).includes("dataset")) {
    throw new Error(`demo não renderizou (versao: ${JSON.stringify(versao)})`);
  }
  await evalJs(`(() => {
    const set = (id, v) => {
      const el = document.getElementById(id);
      el.value = v;
      el.dispatchEvent(new Event('input', { bubbles: true }));
    };
    set('renda-a', '6000'); set('renda-b', '3500');
    set('aporte', '8000'); set('nome-a', 'Emprego <b>novo</b>');
    return document.getElementById('resultado').textContent.length;
  })()`);
  await sleep(500);
  const resultado = await evalJs(
    "document.getElementById('resultado')?.textContent ?? ''",
  );
  if (!String(resultado).trim()) throw new Error("resultado não calculou após interação");
  await evalJs("document.getElementById('exp-csv').click(); true");
  await sleep(1500);
  ws.close();
} finally {
  proc.kill("SIGTERM");
}

for (const text of ignored) console.log(`ignorado (ruído do ambiente): ${text}`);
if (messages.length > 0) {
  console.error(`FALHA A39: ${messages.length} mensagem(ns) no console:`);
  for (const text of messages) console.error(`  - ${text}`);
  process.exit(1);
}
console.log("OK A39: console totalmente silencioso (0 mensagens) no carregamento e na interação.");
