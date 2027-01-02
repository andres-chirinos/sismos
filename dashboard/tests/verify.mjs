import http from "node:http";
import fs from "node:fs";
import path from "node:path";
import { chromium } from "playwright";

const DIST_DIR = path.resolve(process.cwd(), "dist");
const BASE_PATH = (process.env.BASE_PATH || "/").replace(/\/?$/, "/");
const SCREENSHOT_DIR = process.env.SCREENSHOT_DIR || "";

const MIME = {
  ".html": "text/html; charset=utf-8",
  ".js": "application/javascript; charset=utf-8",
  ".mjs": "application/javascript; charset=utf-8",
  ".css": "text/css; charset=utf-8",
  ".json": "application/json; charset=utf-8",
  ".geojson": "application/json; charset=utf-8",
  ".csv": "text/csv; charset=utf-8",
  ".svg": "image/svg+xml",
  ".woff2": "font/woff2",
  ".woff": "font/woff",
  ".png": "image/png",
  ".ico": "image/x-icon",
};

const FORBIDDEN_RE =
  /\b(ODKN|OKF|ODCS|Plane\s*0|Drift|XKOS|Crosswalk|DuckDB|SQL|Tier\s*[12]|st\/v1|ine-dpa|SHA-256|RFC-4180|cuarentena|parquet|datapackage|tableschema|fdsnws|fecha_hora_utc|evento_consolidado_id|n_fuentes|magnitud_preferida|agencia_codigo|ConnectTimeoutError|sync_status|network_timeout|http_5xx|stale_since|consecutive_failures)\b/i;

function startServer() {
  return new Promise((resolve) => {
    const server = http.createServer((req, res) => {
      const urlPath = new URL(req.url, "http://127.0.0.1").pathname;
      if (!urlPath.startsWith(BASE_PATH)) {
        res.writeHead(404);
        res.end("Not Found");
        return;
      }
      let rel = urlPath.slice(BASE_PATH.length);
      if (!rel || rel.endsWith("/")) rel += "index.html";
      const filePath = path.join(DIST_DIR, rel);
      if (!filePath.startsWith(DIST_DIR) || !fs.existsSync(filePath) || fs.statSync(filePath).isDirectory()) {
        res.writeHead(404);
        res.end("Not Found");
        return;
      }
      const ext = path.extname(filePath).toLowerCase();
      res.writeHead(200, { "Content-Type": MIME[ext] || "application/octet-stream" });
      fs.createReadStream(filePath).pipe(res);
    });
    server.listen(0, "127.0.0.1", () => {
      const addr = server.address();
      resolve({ server, port: addr.port });
    });
  });
}

async function main() {
  const { server, port } = await startServer();
  const origin = `http://127.0.0.1:${port}`;
  const routes = ["", "mapa/", "probabilidad/", "territorio/", "datos/"];
  const browser = await chromium.launch({ headless: true });

  const errors = [];
  try {
    for (const vp of [
      { name: "desktop", width: 1440, height: 900 },
      { name: "mobile", width: 390, height: 844 },
    ]) {
      const context = await browser.newContext({ viewport: { width: vp.width, height: vp.height } });
      const page = await context.newPage();

      const externalRequests = [];
      const consoleErrors = [];
      const pageErrors = [];

      page.on("request", (req) => {
        const u = req.url();
        if (!u.startsWith(origin) && !u.startsWith("data:") && !u.startsWith("blob:")) {
          externalRequests.push(u);
        }
      });
      page.on("console", (msg) => {
        if (msg.type() === "error") consoleErrors.push(msg.text());
      });
      page.on("pageerror", (err) => pageErrors.push(String(err)));

      for (const r of routes) {
        const url = `${origin}${BASE_PATH}${r}`;
        const resp = await page.goto(url, { waitUntil: "networkidle" });
        if (!resp || resp.status() !== 200) {
          errors.push(`[${vp.name}] ${url}: HTTP ${resp?.status()}`);
          continue;
        }
        await page.waitForTimeout(450);

        // 1. Check horizontal overflow
        const overflow = await page.evaluate(() => ({
          scrollWidth: document.documentElement.scrollWidth,
          clientWidth: document.documentElement.clientWidth,
        }));
        if (overflow.scrollWidth > overflow.clientWidth + 1) {
          errors.push(`[${vp.name}] ${url}: horizontal overflow (${overflow.scrollWidth} > ${overflow.clientWidth})`);
        }

        if (vp.name === "desktop") {
          // 2. Check single-word rule on nav links, h1, h2
          const titles = await page.evaluate(() => {
            const pick = (sel) =>
              [...document.querySelectorAll(sel)]
                .map((el) => el.textContent?.trim() || "")
                .filter(Boolean);
            return {
              nav: pick("header nav a"),
              h1: pick("h1"),
              h2: pick("h2"),
            };
          });
          for (const [kind, list] of Object.entries(titles)) {
            for (const txt of list) {
              if (/\s/.test(txt)) {
                errors.push(`[single-word] ${url} ${kind} has multiple words: "${txt}"`);
              }
            }
          }

          // 3. Check forbidden technical jargon
          const bodyText = await page.evaluate(() => document.body.innerText);
          const match = bodyText.match(FORBIDDEN_RE);
          if (match) {
            errors.push(`[jargon] ${url} matched forbidden term: "${match[0]}"`);
          }

          // 4. Route-specific interactive assertions & optional screenshots
          if (r === "mapa/") {
            const rows = await page.locator("#notable-list tr").count();
            if (rows < 5) errors.push(`[mapa] expected notable rows >= 5, got ${rows}`);
            await page.locator("#notable-list tr").first().click();
            const isOpen = await page.evaluate(() => document.getElementById("event-dialog")?.open);
            if (!isOpen) errors.push(`[mapa] clicking notable row did not open detail dialog`);
            await page.locator("#close-event-dialog").click();
          }
          if (r === "probabilidad/") {
            const cells = await page.locator("#prob-svg rect").count();
            if (cells < 50) errors.push(`[probabilidad] expected probability grid cells >= 50, got ${cells}`);
            await page.locator('[data-mag="m6"]').click();
            await page.locator('[data-horizon="30"]').click();
            const scen = await page.locator("#prob-kpi-scenario").textContent();
            if (!scen?.includes("6,0") || !scen?.includes("30")) {
              errors.push(`[probabilidad] scenario KPI did not update: "${scen}"`);
            }
            // Reset to default M>=5, 10a before screenshot
            await page.locator('[data-mag="m5"]').click();
            await page.locator('[data-horizon="10"]').click();
          }
          if (r === "datos/") {
            await page.locator('[data-tab="importantes"]').click();
            const rows = await page.locator("#explorer-tbody tr").count();
            if (rows < 10) errors.push(`[datos] expected importantes rows >= 10, got ${rows}`);

            const fuHeaders = await page.locator("#tbody-fuentes").locator("xpath=ancestor::table//thead//th").allTextContents();
            if (!fuHeaders.some((h) => h.trim() === "Último dato")) {
              errors.push(`[datos] Fuentes table missing "Último dato" header: ${JSON.stringify(fuHeaders)}`);
            }
            const fuDates = await page.locator("#tbody-fuentes tr td:nth-child(5)").allTextContents();
            const validFuDates = fuDates.filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d.trim()));
            if (fuDates.length < 5 || validFuDates.length < 5 || !fuDates.every((d) => /^(\d{4}-\d{2}-\d{2}|—)$/.test(d.trim()))) {
              errors.push(`[datos] Fuentes "Último dato" cells invalid: ${JSON.stringify(fuDates)}`);
            }
            const hasDelayedFu = (await page.locator("#tbody-fuentes .pill-ochre", { hasText: "Con retraso" }).count()) > 0;
            const avisoFuVisible = await page.locator("#fuentes-aviso").isVisible();
            if (hasDelayedFu && !avisoFuVisible) {
              errors.push(`[datos] Delayed agency detected but #fuentes-aviso note-box is hidden`);
            } else if (!hasDelayedFu && avisoFuVisible) {
              errors.push(`[datos] No delayed agency but #fuentes-aviso note-box is visible`);
            }
          }
          if (r === "") {
            const agHeaders = await page.locator("#tbody-agencias").locator("xpath=ancestor::table//thead//th").allTextContents();
            if (!agHeaders.some((h) => h.trim() === "Último dato")) {
              errors.push(`[resumen] Agencias table missing "Último dato" header: ${JSON.stringify(agHeaders)}`);
            }
            const agDates = await page.locator("#tbody-agencias tr td:nth-child(3)").allTextContents();
            const validAgDates = agDates.filter((d) => /^\d{4}-\d{2}-\d{2}$/.test(d.trim()));
            if (agDates.length < 5 || validAgDates.length < 5 || !agDates.every((d) => /^(\d{4}-\d{2}-\d{2}|—)$/.test(d.trim()))) {
              errors.push(`[resumen] Agencias "Último dato" cells invalid: ${JSON.stringify(agDates)}`);
            }
            const hasDelayedAg = (await page.locator("#tbody-agencias .pill-ochre", { hasText: "Con retraso" }).count()) > 0;
            const avisoAgVisible = await page.locator("#agencias-aviso").isVisible();
            if (hasDelayedAg && !avisoAgVisible) {
              errors.push(`[resumen] Delayed agency detected but #agencias-aviso note-box is hidden`);
            } else if (!hasDelayedAg && avisoAgVisible) {
              errors.push(`[resumen] No delayed agency but #agencias-aviso note-box is visible`);
            }

            await page.locator("#open-search-btn").click();
            await page.fill("#global-search-input", "Boyuibe");
            await page.waitForTimeout(200);
            const resCount = await page.locator("#search-results li").count();
            if (resCount < 1) errors.push(`[search] expected >= 1 result for Boyuibe, got ${resCount}`);
            await page.locator("#close-search-btn").click();
          }

          if (SCREENSHOT_DIR) {
            fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
            const slug = r ? r.replace(/\/$/, "") : "resumen";
            await page.screenshot({ path: path.join(SCREENSHOT_DIR, `page_${slug}.png`), fullPage: true });
          }
        }
      }

      if (externalRequests.length > 0) {
        errors.push(`[${vp.name}] external network requests detected: ${externalRequests.join(", ")}`);
      }
      if (consoleErrors.length > 0) {
        errors.push(`[${vp.name}] console errors: ${consoleErrors.join(" | ")}`);
      }
      if (pageErrors.length > 0) {
        errors.push(`[${vp.name}] page errors: ${pageErrors.join(" | ")}`);
      }

      await context.close();
    }
  } finally {
    await browser.close();
    server.close();
  }

  if (errors.length > 0) {
    console.error("VERIFICATION FAILED:\n- " + errors.join("\n- "));
    process.exit(1);
  }
  console.log(`ALL PLAYWRIGHT CHECKS PASSED across ${routes.length} routes (desktop 1440x900 + mobile 390x844, 0 jargon, 0 external requests, 0 overflow)!`);
}

main();
