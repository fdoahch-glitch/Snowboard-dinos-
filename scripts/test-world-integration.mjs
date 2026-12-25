import assert from "node:assert/strict";
import { existsSync, readFileSync, statSync } from "node:fs";
import vm from "node:vm";

const html = readFileSync("www/index.html", "utf8");
const routePath = "www/assets/tracks/mundo_01_cordillera.json";
const glbPath = "www/assets/models/raw/mundo_01_cordillera.glb";
assert.ok(existsSync(routePath), "No se copió el JSON de Cordillera Austral.");
assert.ok(existsSync(glbPath), "No se copió el GLB de Cordillera Austral.");
const route = JSON.parse(readFileSync(routePath, "utf8"));
assert.equal(route.closed, false, "La pista debe ser abierta.");
assert.ok(route.centerline.length >= 50, "La línea central está incompleta.");
assert.equal(route.flightGaps.length, 3, "Deben existir exactamente tres huecos de salto.");
assert.ok(statSync(glbPath).size > 100_000, "El GLB parece incompleto.");
assert.equal(readFileSync(glbPath).subarray(0, 4).toString("ascii"), "glTF", "El archivo no tiene cabecera GLB válida.");

for (const token of [
  "function routePoint(",
  "mundo_01_cordillera.json",
  "mundo_01_cordillera.glb",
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
