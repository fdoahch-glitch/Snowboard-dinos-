/**
 * Auditoria simple con Playwright Snowboard Dinos.
 * - Abre Chromium visible.
 - Navega a http://localhost:8082.
 - Espera a que cargue y Babylon.js inicialice.
 - Toma capturas en hitos.
 - Lee consola y errores JS.
 - Guarda un informe markdown.
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
const REPORT_PATH = path.resolve(__dirname, 'INFORME_AUDITORIA_SIMPLE.md');

// Asegurar carpetas
if (!fs.existsSync(SCREENSHOT_DIR)) {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

// Inicializar registro en consola y archivo
const logLines = [];
function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  logLines.push(`${t} ${msg}`);
  console.log(`${t} ${msg}`);
}

// ------------------------------------------------------------
// Main audit function
// ------------------------------------------------------------
(async () => {
  record('=== INICIO AUDITORIA SIMPLE PLAYWRIGHT ===');
  record(`Servidor: ${BASE_URL}`);

  const browser = await chromium.launch({ headless: false, slowMo: 0 });
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await context.newPage();

  // 1. Ir a la página
  record(`Navegando a ${BASE_URL}`);
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });

  // 2. Esperar a que aparezca el canvas (indicator of Babylon start)
  record('Esperando canvas #renderCanvas...');
  try {
    await page.waitForSelector('canvas#if_renderCanvas', { timeout: 15000 });
    record('Canvas encontrado rapidamente.');
  } catch (e) {
    record(`Timeout o error al encontrar canvas: ${e.message}`);
    // intentar cualquier canvas
    try {
      await page.waitForSelector('canvas', { timeout: 10000 });
      record('Canvas encontrado (selector generico).');
    } catch (e2) {
      record(`No se encontró ningún canvas: ${e2.message}`);
    }
  }

  // 3. Captura de consola y errores JS
  const consoleMessages = [];
  const jsErrors = [];

  page.on('console', msg => {
    const entry = msg.text();
    consoleMessages.push(entry);
    record(`[CONSOLE] ${entry}`);
  });

  page.on('pageerror', err => {
    jsErrors.push(err.message);
    record(`[JS ERROR] ${err.message}`);
  });

  // 4. Verificar WebGL2
  const webglInfo = await page.evaluate(() => {
    // window.engine creado en initEngine; engine.webGLVersion debería ser 2
    const engine = window.engine;
    if (!engine) return 'engine no definido';
    const version = engine.webGLVersion;
    // Además checar contexto del canvas
    const canvas = document.querySelector('canvas#if_renderCanvas');
    let ctx = 'desconocido';
    if (canvas) {
      ctx = canvas.getContext('webgl2') ? 'webgl2' : canvas.getContext('webgl') ? 'webgl1' : 'ningun contexto';
    }
    return { engineVersion: version, canvasContext: ctx };
  });
  record(`Información WebGL: ${JSON.stringify(webglInfo)}`);

  // 5. Capturas en hitos
  // Hito A: Menú principal
  record('Capturando menú principal...');
  try {
    await page.waitForSelector('#menu', { timeout: 10000 });
    await page.screenshot({ path: path.join(SCREENSHOT_DIR, 'menu-principal.png'), fullPage: true });
    record('Captura menu-principalGuardada.');
  } catch (e) {
    record(`No se mostró el menú #menu a tiempo: ${e.message}`);
  }

  // Hito B: Botón de iniciar juego (Play)
  record('Buscando botón de iniciar...');
  const startBtn = await page.$('button.action');
  if (startBtn) {
    const box = await startBtn.boundingBox();
    record(`Botón Start localizado, boundingBox: ${box ? `${box.x},${box.y}${box.width}x${box.height}` : 'null'}`);
    // No hacer clic aún, solo identificar.
  } else {
    record('No se encontró botón .action; la UI puede usar otra clase.');
  }

  // Hito C: HUD durante carrera (intento después de iniciar, lo haremos en la siguiente fase)
  // Por ahora, solo capturamos el estado inicial.

  // 6. Mostrar resumen de consola/ errores
  record(`--- Consola (${consoleMessages.length} mensajes) ---`);
  consoleMessages.slice(0, 20).forEach(m => record(`  ${m}`));
  if (consoleMessages.length > 20) record(`  ... y más (total ${consoleMessages.length})`);
  record(`--- Errores JS (${jsErrors.length}) ---`);
  jsErrors.forEach(e => record(`  ${e}`));

  // 7. Cerrar
  record('Cerrando navegador.');
  await browser.close();

  // 8. Guardar informe markdown simple
  const informe = [
    '# Informe Simple Auditoría Playwright – Snowboard Dinos',
    '',
    '## Configuración',
    `- Servidor: ${BASE_URL}`,
    `- Browser: Chromium (Playwright ${require('playwright').version})`,
    `- Modo: headless=false (visible)`,
    `- Resolución viewport: 1280x720`,
    '',
    '## Resultados claves',
    `- Canvas encontrado: ${page.$('canvas#if_renderCanvas') ? 'sí' : 'no (o fallback)'}`,
    `- WebGL info: ${JSON.stringify(webglInfo)}`,
    `- Mensajes consola capturados: ${consoleMessages.length}`,
    `- Errores JS capturados: ${jsErrors.length}`,
    `- Capturas guardadas en: ${SCREENSHOT_DIR}`,
    '',
    '## Registros completos',
    '```',
    logLines.join('\n'),
    '```',
    '',
    '## Próximos pasos',
    '- Navegar por los 15 circuitos.',
    '- Medir FPS y tiempos de carga.',
    '- Capturas adicionales de gameplay.',
    '',
    '--- Fin del informe ---'
  ].join('\n');

  const informePath = path.join(__dirname, 'INFORME_AUDITORIA_SIMPLE.md');
  fs.writeFileSync(informePath, informe);
  record(`Informe guardado en ${informePath}`);

  record('=== AUDITORIA SIMPLE FINALIZADA ===');
})().catch(err => {
  record(`ERROR CRITICO: ${err.message}`);
  record(err.stack);
  try { browser.close(); } catch (_) {}
});