import { copyFileSync, existsSync, mkdirSync, statSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const claudeSource = join(root, "index-claude-nuevo.html.html");
const webDir = join(root, "www");
const destination = join(webDir, "index.html");

// Se conserva una referencia al HTML original como copia de seguridad;
// el script ahora copia la versión oficial Claude.
if (!existsSync(claudeSource)) {
  console.error("No se encontró el HTML de Claude (index-claude-nuevo.html.html).");
  process.exit(1);
}

const size = statSync(claudeSource).size;
if (size < 1_000_000) {
  console.error(`El HTML de Claude parece incompleto: ${size} bytes.`);
  process.exit(1);
}

mkdirSync(webDir, { recursive: true });
copyFileSync(claudeSource, destination);
console.log(`HTML oficial Claude copiado: www/index.html (${size} bytes).`);
