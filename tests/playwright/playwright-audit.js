/**
 * Auditoria tecnica de Snowboard Dinos usando Playwright + Chromium.
 * Objetivo: validar funcionamiento real, capturas, consola, WebGL2, navegacion de circuitos, FPS.
 * 
 * Ejecutar: node tests/playwright/playwright-audit.js
 * 
 * Requisitos previos:
 *   - Servidor http-server sirviendo la carpeta www en el puerto 8082.
 *   - Playwright instalado con Chromium: npm i -D playwright
 *   - El archivo HTML oficial Claude en www/index.html (sustituyo al original).
 */

const { chromium, devices } = require('playwright');
const fs = require('fs');
const path = require('path');

// --- Configuración ---
const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
const REPORT_PATH = path.resolve(__dirname, 'INFORME_AUDITORIA.md');

// Asegurar carpetas
if (!fs.existsSync(SCREENSHOT_DIR)) {
  fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });
}

// Inicializar registro
const log = [];
function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  log.push(`${t} ${msg}`);
  console.log(`${t} ${msg}`);
}

// ------------------------------------------------------------
// Helper: esperar a que Babylon.js termine su initEngine
// ------------------------------------------------------------
async function waitForBabylon(page) {
  // Esperar a que exista window.BABYLON y el engine con webGLVersion 2
  await page.waitForFunction(
    () => {
      const win = window;
      return (
        !!win.BABYLON &&
        !!win.BABYLON.Engine &&
        // La version de WebGL2 la fijamos al final de initEngine con un throw si falla,
        // pero comprobamos que el canvas exista y que se haya creado el engine.
        !!win.engine // variable global que crea initEngine
      );
    },
    { timeout: 20000 }
  );
  // Pequeña pausa para que los shaders y recursos terminen de compilar
  await page.waitForTimeout(1000);
}

// ------------------------------------------------------------
// Capturar consola y errores de JS
// ------------------------------------------------------------
async function captureConsole(page) {
  const consoleMessages = [];
  const jsErrors = [];

  page.on('console', msg => {
    const entry = `{type: "${msg.type()}", text: "${msg.text()}"}`;
    consoleMessages.push(entry);
    record(`[CONSOLE] ${entry}`);
  });

  page.on('pageerror', err => {
    const entry = `Error: ${err.message}`;
    jsErrors.push(entry);
    record(`[JS ERROR] ${entry}`);
  });

  return { consoleMessages, jsErrors };
}

// ------------------------------------------------------------
// Main
// ------------------------------------------------------------
(async () => {
  record('=== INICIO AUDITORIA PLAYWRIGHT SNOWBOARD DINOS ===');
  record(`Servidor BASE_URL: ${BASE_URL}`);

  // 1. Lanzar Chromium visible (headless: false)
  record('Lanzando Chromium visible...');
  const browser = await chromium.launch({
    headless: false,
    //args: ['--start-maximized'] // quito para que se vea el tamaño por defecto
  });
  const context = await browser.newContext();
  const page = await context.newPage();

  // 2. Abrir http://localhost:8082
  record(`Navegando a ${BASE_URL}`);
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });

  // 3. Esperar a que Babylon.js inicialice
  record('Esperando inicialización de Babylon.js...');
  await waitForBabylon(page);

  // 4. Capturar consola y errores
  const { consoleMessages, jsErrors } = await captureConsole(page);

  // 5. Identificar canvas y verificar WebGL2
  const canvas = await page.$('canvas#if_renderCanvas');
  if (canvas) {
    record('Canvas #renderCanvas encontrado.');
    // Verificar que Babylon.js seteo webGLVersion = 2
    const webglVersion = await page.evaluate(() => {
      // engine es global creado en initEngine; su propiedad webGLVersion
      return (window.engine && window.engine.webGLVersion) || 'unknown';
    });
    record(`Versión WebGL reportada por engine: ${webglVersion}`);

    // Additional: intentar obtener el contexto real del canvas
    const contextInfo = await page.evaluate((c) => {
      const gl = c.getContext('webgl2') || c.getContext('webgl') || null;
      return gl ? 'webgl2 available' : (gl ? 'webgl1 available' : 'no webgl context');
    }, canvas);
    record(`Información contexto WebGL del canvas: ${contextInfo}`);
  } else {
    record('ADVERTENCIA: No se encontró el canvas #renderCanvas inmediatamente. Intentando localizarlo después...');
    // esperar un poco y volver a intentar
    await page.waitForTimeout(3000);
    const canvas2 = await page.$('canvas');
    if (canvas2) {
      record('Canvas encontrado (selector genérico).');
    } else {
      record('No se encontró ningún canvas en la página.');
    }
  }

  // 6. Captura del menú principal (primer hito)
  record('Capturando menú principal...');
  await page.waitForSelector('#menu', { timeout: 10000 });
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, 'menu-principal.png'), fullPage: true });
  record('Captura menú-principalGuardada.');

  // 7. Intentar identificar botón de inicio / jugar
  const startButton = await page.$('button.action:has-text("Start")') ||
                      await page.$('button.action:has-text("Jugar")') ||
                      await page.$('button.start-cta .action');
  if (startButton) {
    record('Botón de inicio encontrado.');
    // No hacer clic aún; sólo identificar.
    record('Botón de inicio identificado (se guardará captura posterior después del clic en la Fase 3).');
  } else {
    record('No se localizó un botón Start visible; el menú puede tener otra estructura.');
  }

  // 8. Mostrar resumen de consola/JS errores
  record(`--- Consola capturada (${consoleMessages.length} mensajes) ---`);
  consoleMessages.forEach(m => record(`  ${m}`));
  record(`--- Errores JS capturados (${jsErrors.length}) ---`);
  jsErrors.forEach(e => record(`  ${e}`));

  // 9. Cerrar navegador (para ahora; la auditoría completa continuará con navegación de circuitos)
  record('Cerrando navegador (temporal) para reanudar flujo automatizado.');
  await browser.close();

  // 10. Guardar informe parcial en markdown
  const parcial = `
# Informe Parcial Auditoría Playwright – Snowboard Dinos

## Estado general
- Servidor: ${BASE_URL}
- Browser: Chromium (Playwright ${require('playwright').version})
- Headless: false (visible)
- Tiempo de ejecución: finalizado antes de navegación de circuitos.

## Resultados claves
- Inicialización Babylon.js: ${jsErrors.some(x => x.includes('WebGL')) ? 'posible problema' : 'ok (según reporte)'}.
- WebGL version reported: ${webglVersion}.
- Canvas encontrado: ${canvas ? 'sí' : 'no'}.
- Mensajes consola: ${consoleMessages.length}.
- Errores JS: ${jsErrors.length}.

## Registros completos
\`\`\`
${log.join('\n')}
\`\`\`

## Próximos pasos (Fase 2+)
- Navegar por los 15 circuitos.
- Medir FPS y tiempos de carga.
- Capturas adicionales.

`;
  const parcialPath = path.join(__dirname, 'INFORME_AUDITORIA_PARCIAL.md');
  fs.writeFileSync(parcialPath, parcial);
  record(`Informe parcial guardado en ${parcialPath}`);

  record('=== AUDITORIA BASE COMPLETADA ===');
})().catch(err => {
  record(`ERROR CRITICO EN PLAYWRIGHT: ${err.message}`);
  record(err.stack);
  try { browser.close(); } catch (_) {}
});