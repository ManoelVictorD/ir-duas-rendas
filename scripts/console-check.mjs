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
import { existsSync, mkdtempSync, readdirSync, readFileSync, rmSync } from "node:fs";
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
  for (const envName of ["CHROME_PATH", "CHROME_BIN", "PUPPETEER_EXECUTABLE_PATH"]) {
    const fromEnv = process.env[envName];
    if (fromEnv && existsSync(fromEnv)) return fromEnv;
  }
  // Caminhos conhecidos do runner ubuntu-latest (google-chrome pré-instalado)
  // e de instalações comuns — antes de depender do PATH.
  for (const known of [
    "/usr/bin/google-chrome-stable",
    "/usr/bin/google-chrome",
    "/opt/google/chrome/chrome",
    "/usr/bin/chromium-browser",
    "/usr/bin/chromium",
    "/snap/bin/chromium",
  ]) {
    if (existsSync(known)) return known;
  }
  const cache = join(homedir(), ".cache", "ms-playwright");
  try {
    for (const entry of readdirSync(cache)) {
      for (const rel of [
        join(entry, "chrome-headless-shell-linux64", "chrome-headless-shell"),
        join(entry, "chrome-linux64", "chrome"),
        join(entry, "chrome-linux", "chrome"),
      ]) {
        const candidate = join(cache, rel);
        if (existsSync(candidate)) return candidate;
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
console.log(`console-check: usando Chromium em ${executable}`);

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

// Encerra o Chromium e só então remove o perfil: remover com o processo
// ainda escrevendo no diretório falha com ENOTEMPTY (visto no CI em
// 2026-12-25). Espera a saída, força se demorar e repete a remoção.
async function encerrarChrome(proc, userDataDir) {
  if (proc.exitCode === null && proc.signalCode === null) {
    const saiu = new Promise((resolve) => proc.once("exit", resolve));
    proc.kill("SIGTERM");
    const forcou = await Promise.race([
      saiu.then(() => false),
      sleep(5000).then(() => true),
    ]);
    if (forcou) {
      proc.kill("SIGKILL");
      await Promise.race([saiu, sleep(5000)]);
    }
  }
  rmSync(userDataDir, { recursive: true, force: true, maxRetries: 10, retryDelay: 200 });
}

// Sobe o Chromium e espera o DevTools Protocol responder de verdade.
// Fechamento auditoria 15/12/2026: no runner o CDP não respondeu em 10s
// com stderr descartado (falha cega). Agora: flags de container/runner
// (--no-sandbox, --disable-dev-shm-usage), porta efêmera lida de
// DevToolsActivePort (sem colisão de porta fixa), stderr capturado para o
// diagnóstico, espera de até 60s por tentativa e até 3 tentativas com
// perfil limpo — sem nunca degradar para grep estático.
async function launchChrome(attempt) {
  const userDataDir = mkdtempSync(join(tmpdir(), "console-check-"));
  const headlessFlag = attempt === 2 ? "--headless" : "--headless=new";
  const proc = spawn(
    executable,
    [
      headlessFlag,
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--disable-dev-shm-usage",
      "--disable-gpu",
      "--disable-software-rasterizer",
      "--no-first-run",
      "--no-default-browser-check",
      "--disable-extensions",
      "--disable-background-networking",
      "--disable-sync",
      "--mute-audio",
      "--remote-debugging-address=127.0.0.1",
      "--remote-debugging-port=0",
      `--user-data-dir=${userDataDir}`,
      "about:blank",
    ],
    { stdio: ["ignore", "pipe", "pipe"] },
  );
  let stderrTail = "";
  proc.stderr.on("data", (chunk) => {
    stderrTail = (stderrTail + chunk.toString()).slice(-4000);
  });
  proc.stdout.on("data", () => {});
  let exitInfo = null;
  proc.on("error", (err) => {
    exitInfo = `erro ao executar: ${err.message}`;
  });
  proc.on("exit", (code, signal) => {
    exitInfo = `saiu com código ${code} sinal ${signal}`;
  });

  const deadline = Date.now() + 60_000;
  while (Date.now() < deadline) {
    if (exitInfo) break;
    try {
      const portFile = readFileSync(join(userDataDir, "DevToolsActivePort"), "utf8");
      const port = Number.parseInt(portFile.split("\n")[0], 10);
      if (port > 0) {
        const res = await fetch(`http://127.0.0.1:${port}/json/list`, {
          signal: AbortSignal.timeout(2000),
        });
        if (res.ok) {
          const targets = await res.json();
          if (Array.isArray(targets) && targets.length > 0) {
            return { proc, userDataDir, targets };
          }
        }
      }
    } catch {
      // ainda subindo (arquivo de porta ausente ou CDP sem responder)
    }
    await sleep(250);
  }
  await encerrarChrome(proc, userDataDir);
  throw new Error(
    `tentativa ${attempt}: Chromium não respondeu no DevTools Protocol` +
      (exitInfo ? ` (${exitInfo})` : " em 60s") +
      (stderrTail.trim() ? `\nstderr do Chromium:\n${stderrTail.trim()}` : ""),
  );
}

let launched = null;
let lastError = null;
for (let attempt = 1; attempt <= 3 && !launched; attempt += 1) {
  try {
    launched = await launchChrome(attempt);
  } catch (err) {
    lastError = err;
    console.error(err.message);
    if (attempt < 3) await sleep(1000 * attempt);
  }
}
if (!launched) throw lastError ?? new Error("Chromium não respondeu no DevTools Protocol");
const { proc, userDataDir, targets: cdpTargets } = launched;

// Ruído do AMBIENTE (não do site): renderização por software do Chromium.
const AMBIENT_NOISE = [/SwiftShader/i, /GL Driver/i, /GPU process/i];
const messages = [];
const ignored = [];
function record(text) {
  if (AMBIENT_NOISE.some((re) => re.test(text))) ignored.push(text);
  else messages.push(text);
}

try {
  const targets = cdpTargets;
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
      record(`log: ${msg.params.entry.text} (${msg.params.entry.url ?? "sem url"})`);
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
  let versao = "";
  for (let i = 0; i < 30; i += 1) {
    versao = await evalJs("document.getElementById('versao')?.textContent ?? ''");
    if (String(versao).includes("dataset")) break;
    await sleep(500);
  }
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
  await encerrarChrome(proc, userDataDir);
}

const semQuebra = (v) => String(v).replace(/[\r\n\u2028\u2029]+/g, " ");
for (const text of ignored) console.log(`ignorado (ruído do ambiente): ${JSON.stringify(semQuebra(text))}`);
if (messages.length > 0) {
  console.error(`FALHA A39: ${messages.length} mensagem(ns) no console:`);
  for (const text of messages) console.error(`  - ${JSON.stringify(semQuebra(text))}`);
  process.exit(1);
}
console.log("OK A39: console totalmente silencioso (0 mensagens) no carregamento e na interação.");
