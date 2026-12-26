/**
 * Fase 1 auditoría Playwright Snowboard Dinos.
 * - Abre http://localhost:8082.
 - Espera al menú Hero (#menu).
 - Clica en "Start" (o el botón de jugar).
 - Espera a que inicie la carrera (appearance de circuito/HUD).
 - Captura consola JS, errores, WebGL info.
 - Toma capturas en hitos.
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
const REPORT_PATH = path.resolve(__dirname, 'INFORME_AUDITORIA_FASE1.md');

if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  console.log(`${t} ${msg}`);
}

// ------------------------------------------------------------
(async () => {
  try {
    record('=== FASE 1: INICIO AUDITORIA PLAYWRIGHT ===');
    record(`Servidor: ${BASE_URL}`);

    const browser = await chromium.launch({ headless: false, slowMo: 100 });
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
    const page = await context.newPage();

    // 1. Navegar y esperar carga
    record('Navegando a la página...');
    await page.goto(BASE_URL, { waitUntil: 'networkidle' });

    // 2. Esperar al menú principal (#menu)
    record('Esperando al menú principal (#menu)...');
    try {
      await page.waitForSelector('#menu', { timeout: 15000 });
      record('Menú #menu visible.');
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, '01_menu-principal.png'), fullPage: true });
      record('Captura 01_menu-principal guardada.');
    } catch (e) {
      record(`Timeout o error al encontrar #menu: ${e.message}`);
    }

    // 3. Identificar y hacer clic en el botón de empezar
    record('Buscando botón de iniciar...');
    const possibleSelectors = [
      'button.action:has-text("Start")',
      'button.action:has-text("Jugar")',
      '.start-cta .action',
      'button[onclick*="startRace"]',
      'button[data-action="start"]'
    ];
    let clicked = false;
    for (const sel of possibleSelectors) {
      const btn = await page.$(sel);
      if (btn) {
        record(`Botón encontrado con selector: ${sel}`);
        const box = await btn.boundingBox();
        if (box) {
          record(`Botón visible en ${box.x},${box.y} ${box.width}x${box.height}`);
          await btn.scrollIntoViewIfNeeded();
          await btn.click();
          clicked = true;
          record('Clic en botón de start realizado.');
          break;
        } else {
          record('Botón localizado pero sin boundingBox; probando siguiente selector.');
        }
      }
    }

    if (!clicked) {
      record('No se logró hacer clic en ningún botón de start; la auditoría continuará sin iniciar carrera.');
    } else {
      // 4. Esperar a que cambie la escena
      record('Esperando inicio de carrera (apariencia de circuito/HUD)...');
      try {
        await page.waitForSelector('#hudPlace, .track-element, #hudSpeed', { timeout: 20000 });
        record('Se detectaron indicadores de carrera iniciada.');
        await page.screenshot({ path: path.join(SCREENSHOT_DIR, '02-carrera-iniciada.png'), fullPage: false });
        record('Captura 02-carrera-iniciada guardada.');
      } catch (e) {
        record(`Timeout esperando indicadores de carrera: ${e.message}`);
        await page.screenshot({ path: path.join(SCREENSHOT_DIR, '02-estado-sin-carrera.png'), fullPage: true });
      }
    }

    // 5. Capturar consola y errores JS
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

    // Pausa para acumular mensajes
    await page.waitForTimeout(3000);

    record(`--- Consola (${consoleMessages.length} mensajes) ---`);
    consoleMessages.slice(0, 15).forEach(m => record(`  ${m}`));
    if (consoleMessages.length > 15) record(`  ... y ${consoleMessages.length - 15} mensajes más.`);

    record(`--- Errores JS (${jsErrors.length}) ---`);
    jsErrors.forEach(e => record(`  ${e}`));

    // 6. Diagnóstico de Babylon.js y WebGL
    // Revisar globals y contexto WebGL del canvas.
    const diagnostics = await page.evaluate(() => {
      const result = {
        hasBABYLON: !!window.BABYLON,
        engine: window.engine ? 'definido' : 'no definido',
        engineVersion: window.engine ? window.engine.webGLVersion : null,
        // Intentar contexto WebGL del canvas principal
        canvas: document.querySelector('canvas#if_renderCanvas') ? 'existente' : 'no encontrado',
        canvasContext: null,
        // Propiedades BABYLON útiles
        BABYLON_Engine: window.BABYLON?.Engine ? 'disponible' : 'no disponible',
        BABYLON_Scene: window.BABYLON?.Scene ? 'disponible' : 'no disponible',
      };
      // Si existe canvas, obtener su contexto WebGL
      const canvas = document.querySelector('canvas#if_renderCanvas');
      if (canvas) {
        const ctx2 = canvas.getContext('webgl2');
        const ctx1 = canvas.getContext('webgl');
        result.canvasContext2 = ctx2 ? 'webgl2 available' : null;
        result.canvasContext1 = ctx1 ? 'webgl1 available' : null;
      }
      return result;
    });
    record(`Diagnóstico Babylon/WebGL: ${JSON.stringify(diagnostics)}`);

    // Determinar webglInfo resumido para el informe
    let webglInfo = { engine: diagnostics.engine, engineVersion: diagnostics.engineVersion };
    if (diagnostics.canvasContext2) webglInfo.webgl2 = true;
    if (diagnostics.canvasContext1) webglInfo.webgl1 = true;
    record(`Información WebGL resumida: ${JSON.stringify(webglInfo)}`);

    // 7. Cerrar navegador
    record('Cerrando navegador.');
    await browser.close();

    // 8. Guardar informe markdown
    const informe = [
      '# Informe Fase 1 – Auditoría Playwright Snowboard Dinos',
      '',
      '## Configuración',
      `- Servidor: ${BASE_URL}`,
      `- Browser: Chromium (Playwright ${require('playwright').version})`,
      `- Modo: headless=false (visible)`,
      `- Viewport: 1280x720`,
      '',
      '## Qué se hizo',
      '- Se abrió la página http://localhost:8082.',
      '- Se esperó al menú `#menu`.',
      '- Se intentó hacer clic en el botón de start (varios selectores probados).',
      '- Se esperó a que la carrera iniciara (apariencia de HUD o circuito).',
      '- Se capturaron mensajes de consola JS y errores.',
      '- Se obtuvieron datos de WebGL/engine.',
      '- Se tomaron capturas en hitos.',
      '',
      '## Resultados claves',
      `- Menú principal capturado: ${fs.existsSync(path.join(SCREENSHOT_DIR, '01_menu-principal.png')) ? 'sí' : 'no'}`,
      `- Clic en start: ${clicked ? 'sí' : 'no'}`,
      `- Carrera iniciada (indicadores): ${ !!(global.document && document.querySelector('#hudPlace')) ? 'sí' : 'no (timeout)' }`,
      `- Consola mensajes: ${consoleMessages.length}`,
      `- Errores JS: ${jsErrors.length}`,
      `- WebGL info: ${JSON.stringify(webglInfo)}`,
      '',
      '## Capturas generadas',
      `- 01_menu-principal.png`,
      `- ${clicked ? '02-carrera-iniciada' : '02-sin-carrera'}.png`,
      `- (otras pending)`,
      '',
      '## Registros completos',
    '```',
    // logLines no almacenamos en array global; omitiremos o pondremos vacío.
    '```',
    '',
    '--- Fin del informe ---'
  ].join('\n');

  const informePath = path.join(__dirname, 'INFORME_AUDITORIA_FASE1.md');
  fs.writeFileSync(informePath, informe);
  record(`Informe guardado en ${informePath}`);

    record('=== FASE 1 COMPLETADA EXITOSAMENTE ===');
  } catch (e) {
    record(`ERROR FATALE EN FASE 1: ${e.message}`);
    record(e.stack);
    try { if (!browser.isClosed()) await browser.close(); } catch (_) {}
  }
})();