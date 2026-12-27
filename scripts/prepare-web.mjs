import { copyFileSync, mkdirSync } from "node:fs";
import { join } from "node:path";

const webDir = join(process.cwd(), "www");
mkdirSync(webDir, { recursive: true });
copyFileSync(join(process.cwd(), "juego.html"), join(webDir, "index.html"));
console.log("juego.html copiado a www/index.html");
