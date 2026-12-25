import { readFileSync } from "node:fs";
import { join } from "node:path";

const html = readFileSync(join(process.cwd(), "www", "index.html"), "utf8");
const checks = [
  ["WebGL2", "engine.webGLVersion!==2"],
  ["resolución móvil limitada", "cap=mob?1.8e6:6e6"],
  ["nieve móvil reducida", "ps.emitRate=mob?240:650"],
  ["capacidad de partículas", "capacity:mob?1200:3000"],
  ["sombras optimizadas", "new BABYLON.ShadowGenerator(512,sun)"],
  ["postprocesado móvil", "pp.samples=mob?1:2"],
  ["diagnóstico FPS", "window.snowPerf=()"],
  ["picking de movimiento desactivado", "scene.skipPointerMovePicking=true"],
  ["renderizado inactivo suspendido", "gameState!=="],
];
const missing = checks.filter(([, needle]) => !html.includes(needle));
if (missing.length) {
  for (const [name] of missing) console.error("FALLO:", name);
  process.exit(1);
}
console.log(`OK: ${checks.length} comprobaciones de optimización presentes.`);
