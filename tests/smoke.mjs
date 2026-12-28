// Abre el juego empaquetado, arranca las 15 pistas y avanza unos segundos cada una.
// Uso: npm run prepare:web && npm run test:game
// Con FOTOS=carpeta guarda una captura de cada pista.
import { readFileSync, mkdirSync } from "node:fs";
import { createServer } from "node:http";
import { extname, join, normalize, resolve } from "node:path";
import { chromium, devices } from "playwright";

const web = resolve("www");
const source = readFileSync(join(web, "index.html"), "utf8");
const end = source.lastIndexOf("})();");
// acceso de prueba al estado interno; solo existe en la página que sirve esta prueba
const hook = "window.__t={engine,TRACKS,M3,SND,SFX,audio,state:()=>gameState,start(i,m='story',p=1){mode=m;trackIndex=i;playerCount=p;return startRace()},tick(){frameUpdate(1/30)},draw(){scene.render()},racers:()=>racers,scene:()=>scene};";
const page0 = source.slice(0, end) + hook + source.slice(end);
const types = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary" };
const server = createServer((req, res) => {
  const url = decodeURIComponent(req.url.split("?")[0]);
  if (url === "/favicon.ico") return void res.writeHead(204).end();
  try {
    const body = url === "/" ? page0 : readFileSync(join(web, normalize(url)));
    res.setHeader("content-type", types[extname(url)] || "text/html");
    res.end(body);
  } catch {
    res.statusCode = 404;
    res.end();
  }
});
await new Promise((ok) => server.listen(0, "127.0.0.1", ok));
const base = `http://127.0.0.1:${server.address().port}/`;
const shots = process.env.FOTOS;
if (shots) mkdirSync(shots, { recursive: true });

const failures = [];
let browser;
try {
  browser = await chromium.launch({ executablePath: process.env.CHROMIUM_PATH || undefined, args: ["--use-gl=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"] });
  const context = await browser.newContext({ ...devices["Pixel 7"], ...(shots ? { deviceScaleFactor: 1 } : {}) });
  const page = await context.newPage();
  page.on("pageerror", (e) => failures.push(e.message));
  page.on("console", (m) => { if (m.type() === "error" || /^(escena|merge|sky4)/.test(m.text())) failures.push(m.text()); });
  page.on("request", (r) => { if (/^https?:/.test(r.url()) && !r.url().startsWith(base)) failures.push("El juego pidió un recurso de internet: " + r.url()); });
  await page.goto(base);
  await page.waitForFunction(() => window.__t, null, { timeout: 120000 });
  const total = await page.evaluate(() => { __t.engine.stopRenderLoop(); return __t.TRACKS.length; });
  if (total !== 15) failures.push(`Se esperaban 15 pistas y hay ${total}`);
  // los sonidos se decodifican todos y la música arranca al tocar la pantalla
  await page.mouse.click(5, 5);
  const sound = await page.waitForFunction(() => __t.SFX.every((n) => __t.SND.buf[n]) && __t.SND.music && !__t.SND.music.paused && __t.SND.song, null, { timeout: 30000 }).then((h) => h.jsonValue(), () => null);
  if (sound !== "menu") failures.push("Los sonidos o la música del menú no cargaron");
  for (const song of ["menu", "carrera1", "carrera2", "noche", "jefe", "victoria"]) {
    const res = await page.request.head(`${base}assets/sonidos/musica_${song}.mp3`);
    if (!res.ok()) failures.push("Falta la música " + song);
  }
  for (let i = 0; i < total; i++) {
    const r = await page.evaluate(async (i) => {
      await __t.start(i);
      for (let n = 0; n < 240; n++) __t.tick();
      __t.draw();
      return { name: __t.TRACKS[i].name, state: __t.state(), advanced: __t.racers()[0]?.s ?? 0, meshes: __t.scene().meshes.length };
    }, i);
    console.log(`${i + 1}. ${r.name}: ${Math.round(r.advanced)} m, ${r.meshes} mallas`);
    if (r.state !== "race" || r.advanced < 50) failures.push(`${r.name}: no arrancó (${r.state}, ${r.advanced} m)`);
    if (shots) {
      await page.evaluate(() => { __t.draw(); __t.draw(); });
      await page.screenshot({ path: join(shots, `pista_${String(i).padStart(2, "0")}.png`) });
    }
  }
  // batalla de dos jugadores, y una carrera que llega hasta la meta
  const extra = await page.evaluate(async () => {
    await __t.start(0, "battle", 2);
    for (let n = 0; n < 240; n++) __t.tick();
    __t.draw();
    const battle = __t.state();
    await __t.start(0);
    for (let n = 0; n < 150; n++) __t.tick();
    for (const r of __t.racers()) r.s = __t.TRACKS[0].length - 20;
    for (let n = 0; n < 600 && __t.state() !== "results"; n++) __t.tick();
    return { battle, end: __t.state() };
  });
  if (extra.battle !== "race") failures.push(`La batalla de dos jugadores no arrancó (${extra.battle})`);
  if (extra.end !== "results") failures.push(`La carrera no llegó a los resultados (${extra.end})`);
} finally {
  await browser?.close();
  server.close();
}
if (failures.length) {
  console.error("\nFALLOS:\n" + [...new Set(failures)].slice(0, 30).join("\n"));
  process.exit(1);
}
console.log("\nLas 15 pistas arrancan sin errores.");
