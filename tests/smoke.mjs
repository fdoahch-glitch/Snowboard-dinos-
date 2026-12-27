// Abre el juego empaquetado, arranca las 15 pistas y avanza unos segundos cada una.
// Uso: npm run prepare:web && npm run test:game
import { readFileSync, writeFileSync, rmSync } from "node:fs";
import { resolve } from "node:path";
import { pathToFileURL } from "node:url";
import { chromium, devices } from "playwright";

const source = readFileSync("www/index.html", "utf8");
const end = source.lastIndexOf("})();");
// acceso de prueba al estado interno; solo existe en esta copia temporal
const hook = "window.__t={engine,TRACKS,state:()=>gameState,start(i){mode='story';trackIndex=i;playerCount=1;startRace()},tick(){frameUpdate(1/30)},racers:()=>racers};";
const temp = resolve("www/smoke.html");
writeFileSync(temp, source.slice(0, end) + hook + source.slice(end));

const failures = [];
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const context = await browser.newContext({ ...devices["Pixel 7"] });
  const page = await context.newPage();
  page.on("pageerror", (e) => failures.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" || /^(buildWorld|world3|merge|ranges4|sky4)/.test(m.text())) failures.push(m.text()); });
  page.on("request", (r) => { if (/^https?:/.test(r.url())) failures.push("El juego pidió un recurso de internet: " + r.url()); });
  await page.goto(pathToFileURL(temp).href);
  await page.waitForFunction(() => window.__t, null, { timeout: 120000 });
  const total = await page.evaluate(() => { __t.engine.stopRenderLoop(); return __t.TRACKS.length; });
  if (total !== 15) failures.push(`Se esperaban 15 pistas y hay ${total}`);
  for (let i = 0; i < total; i++) {
    const r = await page.evaluate((i) => {
      __t.start(i);
      for (let n = 0; n < 240; n++) __t.tick();
      return { name: __t.TRACKS[i].name, state: __t.state(), advanced: __t.racers()[0].s };
    }, i);
    console.log(`${i + 1}. ${r.name}: ${Math.round(r.advanced)} m`);
    if (r.state !== "race" || !(r.advanced > 50)) failures.push(`La pista ${r.name} no avanza`);
  }
} finally {
  await browser?.close();
  rmSync(temp, { force: true });
}
if (failures.length) { console.error([...new Set(failures)].join("\n")); process.exit(1); }
console.log("OK: las 15 pistas arrancan sin errores.");
