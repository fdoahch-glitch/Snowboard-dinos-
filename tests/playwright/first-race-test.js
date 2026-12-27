/**
 * First Race Test – Snowboard Dinos con Playwright.
 * Objetivo: conseguir la primera carrera real y validar que el terreno y personaje se renderizan.
 * No se recorren los 15 circuitos, solo el primero (Sunny Mountain, índice 0).
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
const REPORT_PATH = path.resolve(__dirname, 'PRIMERA_CARRERA.md');

if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

let logLines = [];
function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  logLines.push(`${t} ${msg}`);
  console.log(`${t} ${msg}`);
}

// ------------------------------------------------------------
(async () => {
  try {
    record('=== PRIMERA CARERA PLAYWRIGHT SNOWBOARD DINOS ===');
    record(`Servidor: ${BASE_URL}`);

    // ------------------------------------------------------------------
    // 0. Registrar consola y errores JS DESDE EL INICIO (antes de navegar)
    // ------------------------------------------------------------------
    const consoleMessages = [];
    const jsErrors = [];
    const pageErrors = [];

    const { chromium } = require('playwright');
    const browser = await chromium.launch({ headless: false, slowMo: 100 });
    const context = await browser.newContext({
      viewport: { width: 1280, height: 720 },
      // Capture console at context level
    });
    const page = await context.newPage();

    // Capturar consola global de la página
    page.on('console', msg => {
      const entry = msg.text();
      consoleMessages.push(entry);
      record(`[CONSOLE] ${entry}`);
    });

    page.on('pageerror', err => {
      jsErrors.push(err.message);
      record(`[JS ERROR] ${err.message}`);
    });

    // Also track console from before navigation by listening on the window
    // (Playwright captures console emitted after the listener is added;
    // any console emitted during navigation will be captured if we wait after goto.)

    // ------------------------------------------------------------------
    // 1. Abrir la página
    // ------------------------------------------------------------------
    record(`Navegando a ${BASE_URL}...`);
    await page.goto(BASE_URL, { waitUntil: 'networkidle' });
    record('Página cargada.');

    // ------------------------------------------------------------------
    // 2. Esperar a que Babylon.js esté disponible
    // ------------------------------------------------------------------
    record('Esperando a que Babylon.js esté disponible...');
    try {
      await page.waitForFunction(
        () => !!window.BABYLON && !!window.BABYLON.Engine,
        { timeout: 15000 }
      );
      record('Babylon.js disponible.');
    } catch (e) {
      record(`Timeout esperando Babylon.js: ${e.message}`);
      // Continuaremos de todos modos; el juego podría tener comportamientos extraños.
    }

    // ------------------------------------------------------------------
    // 3. Diagnosticar WebGL y canvas
    // ------------------------------------------------------------------
    const webglInfo = await page.evaluate(() => {
      const canvas = document.querySelector('canvas#if_renderCanvas') ||
                     document.querySelector('canvas');
      let ctx2 = null, ctx1 = null;
      if (canvas) {
        ctx2 = canvas.getContext('webgl2');
        ctx1 = canvas.getContext('webgl');
      }
      return {
        hasCanvas: !!canvas,
        canvasContext2: ctx2 ? 'webgl2 available' : null,
        canvasContext1: ctx1 ? 'webgl1 available' : null,
        canvasWidth: canvas ? canvas.width : null,
        canvasHeight: canvas ? canvas.height : null,
      };
    });
    record(`Información WebGL: ${JSON.stringify(webglInfo)}`);

    // ------------------------------------------------------------------
    // 4. Capturar menú principal
    // ------------------------------------------------------------------
    record('Esperando al menú principal (#menu)...');
    try {
      await page.waitForSelector('#menu', { timeout: 15000 });
      record('Menú #menu visible.');
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, '01_menu.png'), fullPage: true });
      record('Captura 01 menú guardada.');
    } catch (e) {
      record(`Timeout al encontrar #menu: ${e.message}`);
    }

    // ------------------------------------------------------------------
    // 5. Clic en "Jugar" (botón con texto "Jugar")
    // ------------------------------------------------------------------
    record('Clic en botón "Jugar"...');
    let startClicked = false;
    // Intento 1: botón con texto "Jugar"
    const startBtn1 = await page.$('button.action:has-text("Jugar")');
    if (startBtn1) {
      const box1 = await startBtn1.boundingBox();
      if (box1) {
        await startBtn1.scrollIntoViewIfNeeded();
        await startBtn1.click();
        startClicked = true;
        record('Clic en "Jugar" (botón con texto) realizado.');
        await page.waitForTimeout(3000);
      } else {
        record('Botón "Jugar" localizado pero sin boundingBox.');
      }
    } else {
      record('No se encontró botón "Jugar"; probando selector alterno.');
    }

    // Intento 2: botón dentro de .start-cta .action
    if (!startClicked) {
      const startBtn2 = await page.$('.start-cta .action');
      if (startBtn2) {
        const box2 = await startBtn2.boundingBox();
        if (box2) {
          await startBtn2.scrollIntoViewIfNeeded();
          await startBtn2.click();
          startClicked = true;
          record('Clic en .start-cta .action realizado.');
          await page.waitForTimeout(3000);
        }
      }
    }

    if (!startClicked) {
      record('No se pudo hacer clic en "Iniciar"; la auditoría terminará.');
      await browser.close();
      return;
    }

    // ------------------------------------------------------------------
    // 6. Ahora el juego debería haber iniciado. Verificamos aparición de
    //     el selector de pistas (chooseTrack) O directamente la carrera.
    // ------------------------------------------------------------------
    record('Verificando estado después del start...');
    // Esperar un poco para que el motor recompile shaders, etc.
    await page.waitForTimeout(3000);

    // Checar si apareció el panel de selección de pistas (data-track botones)
    const trackPanel = await page.$('.panel-grid'); // el panel que chooseTrack inserta
    let trackSelected = false;

    if (trackPanel) {
      record('Panel de selección de pistas detectado.');
      // Intentar seleccionar Sunny Mountain (data-track="0")
      const trackBtn0 = await page.$(`button[data-track="0"]`);
      if (trackBtn0) {
        record('Botón data-track="0" (Sunny Mountain) encontrado.');
        const box = await trackBtn0.boundingBox();
        if (box) {
          await trackBtn0.scrollIntoViewIfNeeded();
          await trackBtn0.click();
          trackSelected = true;
          record('Selección de Sunny Mountain (data-track="0") realizada.');
          await page.waitForTimeout(2000);
        } else {
          record('Botón data-track="0" sin boundingBox; tentando scrollIntoView anyway.');
          await trackBtn0.scrollIntoViewIfNeeded();
          await trackBtn0.click();
          trackSelected = true;
          record('Clic en data-track="0" realizado (aunque sin boundingBox).');
          await page.waitForTimeout(2000);
        }
      } else {
        record('No se encontró botón data-track="0". Los circuitos pueden estar desbloqueados de forma distinta.');
        // Alternativa: intentar hacer clic en el botón "¡A correr!" que ya debería estar visible
        const startNow = await page.$('button#start');
        if (startNow) {
          record('Botón "#start" visible; intentando iniciar carrera directamente.');
          await startNow.click();
          await page.waitForTimeout(5000);
        } else {
          record('Ni botón data-track ni "#start" visibles. La UI quizás ya está en carrera.');
        }
      }
    } else {
      record('No se detectó panel de selección de pistas; quizás ya estamos en carrera o el flujo es diferente.');
      // Intentar hacer clic en el botón "¡A correr!" que a veces aparece después de "Jugar"
      const startNow = await page.$('button#start');
      if (startNow) {
        record('Botón "#start" visible; intentando iniciar carrera directamente.');
        await startNow.click();
        await page.waitForTimeout(5000);
      } else {
        record('Ni panel de selección ni "#start" visibles. Revisando estado actual.');
        // Captura de error de consola upcoming
      }
    }

    // ------------------------------------------------------------------
    // 7. Esperar a que la carrera really esté renderizada
    // ------------------------------------------------------------------
    record('Esperando a que la carrera esté renderizada (10 s máximo)...');
    let raceRendered = false;
    let attempt = 0;
    while (attempt < 20) {
      attempt++;
      // Pequeña comprobación: ¿existe el HUD?
      const hudPlace = await page.$('#hudPlace');
      // ¿Existen mallas de terreno? intentaremos evaluar la existencia de algún mesh mediante la escena Babylon
      const sceneHasMeshes = await page.evaluate(() => {
        // Babylon.js expone scene.meshes y scene.getTotalMeshesCount? Normalmente:
        // window.scene.meshes es un array; checamos su longitud.
        try {
          const meshes = window.scene?.meshes;
          return meshes && meshes.length > 0 ? meshes.length : 0;
        } catch (e) { return 0; }
      });
      record(`Intento ${attempt}: #hudPlace=${!!hudPlace}, scene.meshes≈${sceneHasMeshes}`);

      if (hudPlace && sceneHasMeshes && sceneHasMeshes > 0) {
        record('¡Carrera detectada! HUD y mallas presentes.');
        raceRendered = true;
        break;
      }
      await page.waitForTimeout(500); // 500ms entre intentos
    }

    // ------------------------------------------------------------------
    // 8. Capturas
    // ------------------------------------------------------------------
    if (raceRendered) {
      record('Carrera renderizada detectada. Capturando pantalla completa.');
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, '02_carrera-renderizada.png'), fullPage: true });
      record('Captura 02_carrera-renderizada guardada.');
    } else {
      record('No se detectó renderizado de carrera a tiempo. Captura de estado actual.');
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, '02-sin-carrera.png'), fullPage: true });
      record('Captura 02-sin-carrera guardada.');
    }

    // ------------------------------------------------------------------
    // 9. Recuperar información final de Babylon/WebGL
    // ------------------------------------------------------------------
    const finalDiagnostics = await page.evaluate(() => {
      const result = {
        hasBABYLON: !!window.BABYLON,
        engineDefined: !!window.engine,
        webGLVersion: window.engine ? window.engine.webGLVersion : null,
        sceneMeshes: window.scene?.meshes?.length || 0,
        activeCamera: !!window.scene?.activeCamera,
        cameraPosition: window.scene?.activeCamera?.position?.toString() || 'null',
      };
      // intente obtener contexto WebGL del canvas principal
      const canvas = document.querySelector('canvas#if_renderCanvas');
      if (canvas) {
        result.canvasContext2 = canvas.getContext('webgl2') ? 'webgl2 available' : null;
        result.canvasContext1 = canvas.getContext('webgl') ? 'webgl1 available' : null;
      }
      return result;
    });
    record(`Diagnóstico final: ${JSON.stringify(finalDiagnostics)}`);

    // ------------------------------------------------------------------
    // 10. Informe final en markdown
    // ------------------------------------------------------------------
    const totalConsola = consoleMessages.length;
    const totalErrors = jsErrors.length;
    const totalTrackSelected = trackSelected ? 1 : 0;

    const informe = [
      '# Informe Primera Carrera – Snowboard Dinos (Playwright)',
      '',
      '## Configuración',
      `- Servidor: ${BASE_URL}`,
      `- Browser: Chromium (Playwright ${require('playwright').version})`,
      `- Modo: headless=false (visible)`,
      `- Viewport: 1280x720`,
      '',
      '## Pasos ejecutados',
      '- Se abrió la página http://localhost:8082.',
      '- Se esperó a que Babylon.js estuviera disponible (window.BABYLON).',
      '- Se diagnosticó el contexto WebGL del canvas.',
      '- Se mostró el menú principal (#menu).',
      '- Se hizo clic en el botón "Jugar".',
      '- Se intentó seleccionar Sunny Mountain (data-track="0") en el panel de pistas.',
      '- Se intentó iniciar la carrera con el botón "▶ ¡A correr!" (id="start").',
      '- Se esperó a que aparecieran indicadores de renderizado (HUD + mallas).',
      '- Se capturaron pantallas en los hitos.',
      '',
      '## Resultados por paso',
      `- Menú principal mostrado: ${fs.existsSync(path.join(SCREENSHOT_DIR, '01_menu.png')) ? 'sí' : 'no'}`,
      `- Clic en "Jugar": ${startClicked ? 'sí' : 'no'}`,
      `- Panel de pistas detectado: ${trackPanel ? 'sí' : 'no'}`,
      `- Sunny Mountain (data-track="0") seleccionado: ${trackSelected ? 'sí' : 'no'}`,
      `- Carrera renderizada detectada: ${raceRendered ? 'sí' : 'no'}`,
      `- Captura de carrera: ${fs.existsSync(path.join(SCREENSHOT_DIR, '02_carrera-renderizada.png')) ? 'sí' : 'no'}`,
      `- Captura sin carrera: ${fs.existsSync(path.join(SCREENSHOT_DIR, '02-sin-carrera.png')) ? 'sí' : 'no'}`,
      '',
      '## Consola JavaScript',
      `${totalConsola > 0 ? 'Se capturaron ' + totalConsola + ' mensajes de consola.' : 'No se capturaron mensajes de consola.'}`,
      `${totalErrors > 0 ? 'Se capturaron ' + totalErrors + ' errores JavaScript.' : 'No se capturaron errores JavaScript.'}`,
      '',
      '## Diagnóstico WebGL/ Babylon.js',
      `- Babylon.js disponible: ${finalDiagnostics.hasBABYLON}`,
      `- Engine definido: ${finalDiagnostics.engineDefined}`,
      `- webGLVersion: ${finalDiagnostics.webGLVersion}`,
      `- Scene meshes count: ${finalDiagnostics.sceneMeshes}`,
      `- Active camera: ${finalDiagnostics.activeCamera}`,
      `- Canvas context webgl2: ${finalDiagnostics.canvasContext2}`,
      `- Canvas context webgl1: ${finalDiagnostics.canvasContext1}`,
      '',
      '## Capturas generadas',
      `- 01_menu.png`,
      `- ${raceRendered ? '02_carrera-renderizada.png' : '02-sin-carrera.png'}`,
      '',
      '--- Fin del informe ---'
    ].join('\n');

    const informePath = path.join(__dirname, 'PRIMERA_CARRERA.md');
    fs.writeFileSync(informePath, informe);
    record(`Informe guardado en ${informePath}`);

    record('=== PRIMERA CARERA FINALIZADA ===');
    await browser.close();
  } catch (e) {
    record(`ERROR CRITICO: ${e.message}`);
    record(e.stack);
    try { if (!browser.isClosed()) await browser.close(); } catch (_) {}
  }
})();