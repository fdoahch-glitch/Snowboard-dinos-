import { copyFileSync, cpSync, mkdirSync, rmSync } from "node:fs";
import { join } from "node:path";

const webDir = join(process.cwd(), "www");
mkdirSync(webDir, { recursive: true });
copyFileSync(join(process.cwd(), "juego.html"), join(webDir, "index.html"));
// modelos de Blender y lector de GLB
rmSync(join(webDir, "assets"), { recursive: true, force: true });
cpSync(join(process.cwd(), "assets"), join(webDir, "assets"), { recursive: true });
console.log("juego.html y assets copiados a www/");
