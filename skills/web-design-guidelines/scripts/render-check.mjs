#!/usr/bin/env node
/**
 * render-check.mjs — render measurement for web-design-guidelines.
 *
 * Loads a local HTML file (or URL) in headless Chrome over CDP and measures,
 * at each pinned viewport width: horizontal overflow, tap-target sizes,
 * computed WCAG contrast ratios, and Bengali-text facts. Saves one
 * screenshot per viewport plus a JSON report. The render wins over source
 * arithmetic wherever the two disagree.
 *
 * Zero npm dependencies. Needs Node 22+ (global WebSocket) and a Chrome
 * binary. Install one with:
 *   npx -y @puppeteer/browsers install chrome@stable
 * (free, no account; lands in ~/.cache/puppeteer, which this script searches).
 * Or pass --chrome <path> / set CHROME_PATH.
 *
 * Usage:
 *   node render-check.mjs --file page.html --widths 360,768,1280 --out ./run
 *   node render-check.mjs --url https://example.com --widths 360,1280 --out ./run
 *
 * Exit code: 0 = run completed (findings, if any, are in the JSON report);
 * 1 = usage error; 2 = no Chrome binary found; 3 = Chrome/CDP failure.
 */
import { spawn } from "node:child_process";
import { access, mkdir, writeFile } from "node:fs/promises";
import { constants as fsConstants } from "node:fs";
import { tmpdir } from "node:os";
import { join, resolve, dirname, basename } from "node:path";
import { fileURLToPath, pathToFileURL } from "node:url";

const HOME = process.env.HOME || "";
const DEFAULT_WIDTHS = [360, 768, 1280];
const HEIGHT = 900;

function parseArgs(argv) {
  const args = { widths: [...DEFAULT_WIDTHS], out: null, file: null, url: null, chrome: null };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    const next = () => argv[++i];
    if (a === "--file") args.file = next();
    else if (a === "--url") args.url = next();
    else if (a === "--out") args.out = next();
    else if (a === "--chrome") args.chrome = next();
    else if (a === "--widths") args.widths = next().split(",").map((w) => parseInt(w, 10)).filter(Number.isFinite);
    else if (a === "--height") args.height = parseInt(next(), 10);
    else if (a === "--help" || a === "-h") { printHelp(); process.exit(0); }
    else { console.error(`Unknown argument: ${a}`); printHelp(); process.exit(1); }
  }
  if (!args.file && !args.url) { console.error("Need --file <path.html> or --url <url>."); process.exit(1); }
  if (args.file && args.url) { console.error("Pass only one of --file and --url."); process.exit(1); }
  if (!args.widths.length) { console.error("No valid --widths given."); process.exit(1); }
  args.height = args.height || HEIGHT;
  return args;
}

function printHelp() {
  console.log("Usage: node render-check.mjs --file page.html [--widths 360,768,1280] [--out dir] [--chrome path]");
  console.log("       node render-check.mjs --url https://example.com [--widths ...] [--out dir]");
}

async function exists(p) {
  try { await access(p, fsConstants.X_OK); return true; } catch { return false; }
}

async function findChrome(explicit) {
  const candidates = [];
  if (explicit) candidates.push(explicit);
  if (process.env.CHROME_PATH) candidates.push(process.env.CHROME_PATH);
  if (HOME) {
    const { readdir } = await import("node:fs/promises");
    for (const kind of ["chrome-headless-shell", "chrome"]) {
      const base = join(HOME, ".cache", "puppeteer", kind);
      try {
        for (const ver of await readdir(base)) {
          const dir = join(base, ver);
          try {
            for (const sub of await readdir(dir)) {
              candidates.push(join(dir, sub, "chrome-headless-shell"));
              candidates.push(join(dir, sub, "chrome"));
            }
          } catch { /* not a version dir */ }
        }
      } catch { /* no puppeteer cache */ }
    }
  }
  candidates.push("/usr/bin/chromium", "/usr/bin/chromium-browser", "/usr/bin/google-chrome", "/usr/bin/google-chrome-stable");
  for (const c of candidates) if (await exists(c)) return c;
  return null;
}

const sleep = (ms) => new Promise((r) => setTimeout(r, ms));

async function waitForHttp(url, tries = 30) {
  for (let i = 0; i < tries; i++) {
    try {
      const res = await fetch(url);
      if (res.ok) return await res.json();
    } catch { /* not up yet */ }
    await sleep(500);
  }
  return null;
}

class Cdp {
  constructor(wsUrl) { this.ws = new WebSocket(wsUrl); this.nextId = 1; this.pending = new Map(); this.eventWaiters = []; }
  async connect() {
    await new Promise((resolve, reject) => {
      this.ws.onopen = resolve;
      this.ws.onerror = (e) => reject(new Error(`WebSocket error: ${e.message || "connect failed"}`));
    });
    this.ws.onmessage = (ev) => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(`CDP error: ${JSON.stringify(msg.error)}`));
        else resolve(msg.result);
      } else if (msg.method) {
        for (const w of this.eventWaiters) if (w.method === msg.method) w.resolve(msg.params);
        this.eventWaiters = this.eventWaiters.filter((w) => w.method !== msg.method);
      }
    };
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  waitEvent(method, timeoutMs = 20000) {
    return new Promise((resolve, reject) => {
      const timer = setTimeout(() => reject(new Error(`Timed out waiting for ${method}`)), timeoutMs);
      this.eventWaiters.push({ method, resolve: (p) => { clearTimeout(timer); resolve(p); } });
    });
  }
  close() { try { this.ws.close(); } catch { /* already closed */ } }
}

// Runs inside the page. Returns plain JSON: overflow, tap targets, contrast, Bengali facts.
const MEASURE_FN = `(() => {
  const out = { overflow: {}, tapTargets: [], contrast: [], bengali: {} };
  const vw = window.innerWidth;
  const docEl = document.documentElement;
  out.overflow = {
    viewportWidth: vw,
    scrollWidth: docEl.scrollWidth,
    hasHorizontalOverflow: docEl.scrollWidth > vw + 1,
    overflowingElements: []
  };
  for (const el of document.querySelectorAll("body *")) {
    const r = el.getBoundingClientRect();
    if (r.width > 0 && r.right > vw + 1 && r.top < window.innerHeight * 3) {
      const tag = el.tagName.toLowerCase();
      const cls = (el.className && el.className.baseVal !== undefined ? el.className.baseVal : el.className || "").toString().split(" ")[0];
      out.overflow.overflowingElements.push({ tag, cls, right: Math.round(r.right), width: Math.round(r.width), text: (el.textContent || "").trim().slice(0, 40) });
      if (out.overflow.overflowingElements.length >= 10) break;
    }
  }
  // Tap targets: visible interactive elements.
  const seen = new Set();
  for (const el of document.querySelectorAll("a, button, input, select, textarea, [role='button']")) {
    const r = el.getBoundingClientRect();
    const cs = getComputedStyle(el);
    if (r.width === 0 || r.height === 0 || cs.visibility === "hidden" || cs.display === "none") continue;
    const key = el.tagName + "|" + Math.round(r.x) + "," + Math.round(r.y);
    if (seen.has(key)) continue;
    seen.add(key);
    const label = (el.getAttribute("aria-label") || el.textContent || el.value || el.placeholder || el.tagName).trim().slice(0, 40);
    out.tapTargets.push({
      tag: el.tagName.toLowerCase(), label,
      width: Math.round(r.width * 10) / 10, height: Math.round(r.height * 10) / 10,
      pass44: r.width >= 44 && r.height >= 44
    });
  }
  // Contrast: visible text nodes, computed fg vs effective bg.
  function lum(rgb) {
    const [r, g, b] = rgb;
    const f = (c) => { c /= 255; return c <= 0.03928 ? c / 12.92 : Math.pow((c + 0.055) / 1.055, 2.4); };
    return 0.2126 * f(r) + 0.7152 * f(g) + 0.0722 * f(b);
  }
  function parseRgb(s) {
    const m = s.match(/rgba?\\(([^)]+)\\)/);
    if (!m) return null;
    const parts = m[1].split(",").map((x) => parseFloat(x));
    return { rgb: parts.slice(0, 3), alpha: parts.length > 3 ? parts[3] : 1 };
  }
  function effectiveBg(el) {
    let node = el;
    while (node && node !== document.documentElement) {
      const bg = parseRgb(getComputedStyle(node).backgroundColor);
      if (bg && bg.alpha > 0) return bg.rgb;
      node = node.parentElement;
    }
    return [255, 255, 255];
  }
  const pairs = new Map();
  const walker = document.createTreeWalker(document.body || document.documentElement, NodeFilter.SHOW_TEXT);
  let node;
  while ((node = walker.nextNode())) {
    const text = node.textContent.trim();
    if (!text) continue;
    const el = node.parentElement;
    if (!el) continue;
    const cs = getComputedStyle(el);
    if (cs.visibility === "hidden" || cs.display === "none") continue;
    const r = el.getBoundingClientRect();
    if (r.width === 0 || r.height === 0) continue;
    const fg = parseRgb(cs.color);
    if (!fg || fg.alpha === 0) continue;
    const bg = effectiveBg(el);
    const ratio = (Math.max(lum(fg.rgb), lum(bg)) + 0.05) / (Math.min(lum(fg.rgb), lum(bg)) + 0.05);
    const size = parseFloat(cs.fontSize);
    const weight = parseInt(cs.fontWeight, 10) || 400;
    const large = size >= 24 || (size >= 18.66 && weight >= 700);
    const bar = large ? 3 : 4.5;
    const key = fg.rgb.join(",") + "|" + bg.join(",") + "|" + size + "|" + weight;
    if (!pairs.has(key)) {
      pairs.set(key, {
        fg: "rgb(" + fg.rgb.map((v) => Math.round(v)).join(", ") + ")",
        bg: "rgb(" + bg.map((v) => Math.round(v)).join(", ") + ")",
        fontSizePx: size, fontWeight: weight, largeText: large, bar,
        ratio: Math.round(ratio * 100) / 100,
        pass: ratio >= bar,
        sample: text.slice(0, 50)
      });
    }
  }
  out.contrast = [...pairs.values()].sort((a, b) => a.ratio - b.ratio);
  // Bengali facts (rule group N).
  const bodyText = document.body ? document.body.innerText || "" : "";
  const bnChars = (bodyText.match(/[\\u0980-\\u09FF]/g) || []).length;
  out.bengali = {
    htmlLang: document.documentElement.getAttribute("lang") || "",
    bengaliChars: bnChars,
    truncatedBengali: [...document.querySelectorAll("[class*='truncate'], [class*='line-clamp']")].filter((el) => /[\\u0980-\\u09FF]/.test(el.textContent || "")).length
  };
  return out;
})()`;

async function main() {
  const args = parseArgs(process.argv);
  const chrome = await findChrome(args.chrome);
  if (!chrome) {
    console.error("No Chrome binary found. Install one (free, no account):");
    console.error("  npx -y @puppeteer/browsers install chrome@stable");
    console.error("Or pass --chrome <path> / set CHROME_PATH.");
    process.exit(2);
  }

  const targetUrl = args.file
    ? pathToFileURL(resolve(args.file)).href
    : args.url;
  const outDir = args.out
    ? resolve(args.out)
    : join(args.file ? dirname(resolve(args.file)) : process.cwd(), `render-check-${Date.now()}`);
  await mkdir(outDir, { recursive: true });

  const port = 9333 + Math.floor(Math.random() * 500);
  const profileDir = join(tmpdir(), `render-check-profile-${process.pid}`);
  const chromeProc = spawn(chrome, [
    "--headless", "--no-sandbox", "--disable-gpu", "--hide-scrollbars",
    `--remote-debugging-port=${port}`, `--user-data-dir=${profileDir}`,
    "about:blank",
  ], { stdio: "ignore" });

  const report = { target: targetUrl, chrome, widths: args.widths, height: args.height, viewports: [] };
  let cdp = null;
  try {
    const version = await waitForHttp(`http://127.0.0.1:${port}/json/version`);
    if (!version) throw new Error("Chrome did not expose its DevTools endpoint.");
    const res = await fetch(`http://127.0.0.1:${port}/json/new?${encodeURIComponent(targetUrl)}`, { method: "PUT" });
    if (!res.ok) throw new Error(`Could not open target tab (HTTP ${res.status}).`);
    const target = await res.json();
    cdp = new Cdp(target.webSocketDebuggerUrl);
    await cdp.connect();
    await cdp.send("Page.enable");
    await cdp.send("Runtime.enable");
    const loadPromise = cdp.waitEvent("Page.loadEventFired", 30000);
    await cdp.send("Page.navigate", { url: targetUrl });
    await loadPromise.catch(() => { /* pages without a load event still settle below */ });
    await sleep(800);

    for (const width of args.widths) {
      // mobile:false on purpose: mobile emulation auto-fits overflowing content
      // (it expands the layout viewport to the content width), which hides the
      // exact horizontal overflow this audit must catch. A 360 CSS px viewport
      // without mobile emulation keeps innerWidth at 360, so scrollWidth > 360
      // is a real, measurable overflow.
      await cdp.send("Emulation.setDeviceMetricsOverride", {
        width, height: args.height, deviceScaleFactor: 1, mobile: false,
      });
      await sleep(400);
      const evalRes = await cdp.send("Runtime.evaluate", {
        expression: MEASURE_FN, returnByValue: true, awaitPromise: false,
      });
      if (evalRes.exceptionDetails) throw new Error(`Measure failed at ${width}px: ${JSON.stringify(evalRes.exceptionDetails).slice(0, 300)}`);
      const m = evalRes.result.value;
      const shot = await cdp.send("Page.captureScreenshot", { format: "png" });
      const shotPath = join(outDir, `viewport-${width}.png`);
      await writeFile(shotPath, Buffer.from(shot.data, "base64"));
      const failingContrast = m.contrast.filter((p) => !p.pass);
      const failingTargets = m.tapTargets.filter((t) => !t.pass44);
      report.viewports.push({
        width, height: args.height, screenshot: shotPath,
        overflow: m.overflow,
        tapTargets: { total: m.tapTargets.length, failing: failingTargets.length, failingList: failingTargets },
        contrast: { pairs: m.contrast.length, failing: failingContrast.length, failingList: failingContrast, all: m.contrast },
        bengali: m.bengali,
      });
      console.log(`[${width}px] overflow=${m.overflow.hasHorizontalOverflow ? "YES scrollWidth=" + m.overflow.scrollWidth : "no"} | tap targets failing <44px: ${failingTargets.length}/${m.tapTargets.length} | contrast failing: ${failingContrast.length}/${m.contrast.length} | screenshot: ${basename(shotPath)}`);
    }
  } catch (err) {
    console.error(`render-check failed: ${err.message}`);
    process.exitCode = 3;
  } finally {
    if (cdp) cdp.close();
    chromeProc.kill("SIGKILL");
  }

  const reportPath = join(outDir, "render-check.json");
  await writeFile(reportPath, JSON.stringify(report, null, 2));
  console.log(`Report: ${reportPath}`);
  const totalFailContrast = report.viewports.reduce((n, v) => n + v.contrast.failing, 0);
  const totalFailTargets = report.viewports.reduce((n, v) => n + v.tapTargets.failing, 0);
  const anyOverflow = report.viewports.some((v) => v.overflow.hasHorizontalOverflow);
  console.log(`Summary: overflow=${anyOverflow ? "FAIL" : "pass"} | tap targets <44px: ${totalFailTargets} | contrast pairs failing: ${totalFailContrast}`);
}

main();
