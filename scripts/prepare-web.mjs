import { copyFileSync, cpSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const source = join(root, "Snowboard_Kids_2_Babylon_WebGL2_OFFLINE (2)(1).html");
const webDir = join(root, "www");
const destination = join(webDir, "index.html");
const assetsSource = join(root, "assets");
const assetsDestination = join(webDir, "assets");

if (!existsSync(source)) {
  console.error("No se encontró el HTML original en la raíz del repositorio.");
  process.exit(1);
}
if (!existsSync(join(assetsSource, "models/raw/mundo_01_cordillera.glb")) ||
    !existsSync(join(assetsSource, "tracks/mundo_01_cordillera.json")) ||
    !existsSync(join(assetsSource, "models/raw/mundo_02_valle_jurasico.glb")) ||
    !existsSync(join(assetsSource, "tracks/mundo_02_valle_jurasico.json"))) {
  console.error("Faltan los modelos GLB o los JSON de Cordillera Austral y Valle Jurásico.");
  process.exit(1);
}

const size = statSync(source).size;
if (size < 1_000_000) {
  console.error(`El HTML original parece incompleto: ${size} bytes.`);
  process.exit(1);
}

mkdirSync(webDir, { recursive: true });
copyFileSync(source, destination);
cpSync(assetsSource, assetsDestination, { recursive: true, force: true });
console.log(`HTML original copiado sin modificaciones: www/index.html (${size} bytes).`);
console.log("Assets Blender copiados a www/assets para ejecución offline en Capacitor.");
