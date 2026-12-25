import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const source = join(root, "Snowboard_Kids_2_Babylon_WebGL2_OFFLINE (2)(1).html");
const webDir = join(root, "www");
const destination = join(webDir, "index.html");

if (!existsSync(source)) {
  console.error("No se encontró el HTML original en la raíz del repositorio.");
  process.exit(1);
}

const size = statSync(source).size;
if (size < 1_000_000) {
  console.error(`El HTML original parece incompleto: ${size} bytes.`);
  process.exit(1);
}

mkdirSync(webDir, { recursive: true });
copyFileSync(source, destination);
console.log(`HTML original copiado sin modificaciones: www/index.html (${size} bytes).`);
