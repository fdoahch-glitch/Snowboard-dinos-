import assert from "node:assert/strict";
import { existsSync, readFileSync, statSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync("www/index.html", "utf8");
const worlds = [
  { id: "mundo_01_cordillera", jumps: 3 },
  { id: "mundo_02_valle_jurasico", jumps: 4 }
];
for (const world of worlds) {
  const routePath = `www/assets/tracks/${world.id}.json`;
  const glbPath = `www/assets/models/raw/${world.id}.glb`;
  assert.ok(existsSync(routePath), `No se copió el JSON de ${world.id}.`);
  assert.ok(existsSync(glbPath), `No se copió el GLB de ${world.id}.`);
  const route = JSON.parse(readFileSync(routePath, "utf8"));
  assert.equal(route.closed, false, `${world.id}: la pista debe ser abierta, nunca ovalada.`);
  assert.ok(route.centerline.length >= 50, `${world.id}: línea central incompleta.`);
  assert.equal(route.flightGaps.length, world.jumps, `${world.id}: número de saltos incorrecto.`);
  assert.ok(statSync(glbPath).size > 100_000, `${world.id}: GLB incompleto.`);
  assert.equal(readFileSync(glbPath).subarray(0, 4).toString("ascii"), "glTF", `${world.id}: cabecera GLB inválida.`);
  const pts = route.centerline;
  let arc = 0;
  for (let i=1;i<pts.length;i++) arc += Math.hypot(pts[i].x-pts[i-1].x,pts[i].y-pts[i-1].y,pts[i].z-pts[i-1].z);
  const chord = Math.hypot(pts.at(-1).x-pts[0].x,pts.at(-1).y-pts[0].y,pts.at(-1).z-pts[0].z);
  assert.ok(chord < arc*.72, `${world.id}: el recorrido no presenta suficiente desarrollo abierto.`);
}

for (const token of [
  "function routePoint(",
  "mundo_01_cordillera.json",
  "mundo_01_cordillera.glb",
  "mundo_02_valle_jurasico.json",
  "mundo_02_valle_jurasico.glb",
  "Valle Jurásico",
  "mundo_02_valle_jurasico",
  "async function startRace(",
  "trackData._gapRanges",
  "r._gapFall",
  "DESCENSO",
  "Cordillera Austral"
]) assert.ok(html.includes(token), `Falta integración runtime: ${token}`);

const start = html.indexOf("(()=>{'use strict';");
assert.ok(start >= 0, "No se encontró el script principal del juego.");
const end = html.indexOf("</script>", start);
assert.ok(end > start, "No se encontró el cierre del script principal.");
new vm.Script(html.slice(start, end), { filename: "www/index.html:inline-game" });

console.log(`WORLD_INTEGRATION_OK: ${route.centerline.length} puntos, 3 huecos, GLB ${statSync(glbPath).size} bytes, JavaScript válido.`);
