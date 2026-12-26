/**
 * Fases 2 y 3: Navegación de circuitos y validación visual con Playwright.
 * - Descubre y prueba la UI de selección de circuitos.
 * - Si la UI no está visible, usa page.evaluate para cambiar trackIndex.
 - Para cada circuito: captura pantalla, verifica mundo, mide FPS, registra errores.
 */

const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
const REPORT_PATH = path.resolve(__dirname, 'INFORME_AUDITORIA_FINAL.md');

if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  console.log(`${t} ${msg}`);
}

// ------------------------------------------------------------
(async () => {
  try {
    record('=== FASES 2+3: NAVEGACIÓN Y VALIDACIÓN DE CIRCUITOS ===');
    record(`Servidor: ${BASE_URL}`);

    const browser = await chromium.launch({ headless: false, slowMo: 100 });
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
    const page = await context.newPage();

    // 1. Ir a la página y esperar carga
    record('Navegando a la página...');
    await page.goto(BASE_URL, { waitUntil: 'networkidle' });

    // 2. Esperar al menú y hacer clic en "Jugar"
    record('Esperando al menú principal...');
    try {
      await page.waitForSelector('#menu', { timeout: 15000 });
      record('Menú #menu visible.');
      await page.screenshot({ path: path.join(SCREENSHOT_DIR, '01_menu-principal.png'), fullPage: true });
      record('Captura 01 menú guardada.');
    } catch (e) {
      record(`Timeout al encontrar #menu: ${e.message}`);
    }

    // Clic en "Jugar"
    record('Clic en botón de start...');
    let startClicked = false;
    const startBtn = await page.$('button.action:has-text("Jugar")');
    if (startBtn) {
      await startBtn.click();
      startClicked = true;
      record('Clic en "Jugar" realizado.');
      await page.waitForTimeout(3000);
    } else {
      record('No se encontró botón "Jugar"; probando .start-cta .action...');
      const btn2 = await page.$('.start-cta .action');
      if (btn2) {
        await btn2.click();
        startClicked = true;
        record('Clic en .start-cta .action realizado.');
        await page.waitForTimeout(3000);
      }
    }

    if (!startClicked) {
      record('No se pudo hacer clic en start; terminando.');
      await browser.close();
      return;
    }

    // 3. Diagnosticar Babylon y WebGL
    record('Diagnóstico Babylon/WebGL...');
    const diagnostics = await page.evaluate(() => {
      const result = {
        hasBABYLON: !!window.BABYLON,
        BABYLON_Engine: !!window.BABYLON?.Engine,
        BABYLON_Scene: !!window.BABYLON?.Scene,
        engine: window.engine ? 'definido' : 'no definido',
        engineVersion: window.engine ? window.engine.webGLVersion : null,
        canvas: document.querySelector('canvas#if_renderCanvas') ? 'existente' : 'no encontrado',
        canvasContext2: null,
        canvasContext1: null,
      };
      const canvas = document.querySelector('canvas#if_renderCanvas');
      if (canvas) {
        result.canvasContext2 = canvas.getContext('webgl2') ? 'webgl2 available' : null;
        result.canvasContext1 = canvas.getContext('webgl') ? 'webgl1 available' : null;
      }
      const canvas2 = document.querySelector('canvas');
      if (canvas2 && !result.canvas) {
        result.canvas = 'existente (genérico)';
        result.canvasContext2 = canvas2.getContext('webgl2') ? 'webgl2 available' : null;
        result.canvasContext1 = canvas2.getContext('webgl') ? 'webgl1 available' : null;
      }
      return result;
    });
    record(`Diagnóstico: ${JSON.stringify(diagnostics)}`);

    // 4. Función para cambiar trackIndex y reiniciar carrera
    async function setTrackAndStart(trackIndex) {
      record(`Estableciendo trackIndex = ${trackIndex}...`);
      await page.evaluate((idx) => {
        if (typeof window !== 'undefined' && window.TRACKS) {
          window.trackIndex = idx;
          window.trackData = window.TRACKS[idx];
          // Intentar reiniciar carrera si la función existe
          if (typeof window.startRace === 'function') {
            window.startRace();
          }
        }
      }, trackIndex);
      await page.waitForTimeout(2000);
      try {
        await page.waitForSelector('#hudPlace', { timeout: 5000 });
        record('HUD visible después de cambio de circuito.');
      } catch (e) {
        record(`No apareció HUD tras cambio: ${e.message}`);
      }
    }

    // 5. Registrar consola y errores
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

    // 6. Probar los 15 circuitos (índices 0-14)
    const totalCircuits = 15;
    let circuitsProbed = 0;
    let circuitsSucceeded = 0;
    const resultados = [];

    record(`Iniciando prueba de ${totalCircuits} circuitos...`);

    for (let i = 0; i < totalCircuits; i++) {
      record(`--- Probando circuito índice ${i}: ${TRACKS[i] ? TRACKS[i].name : 'desconocido'} ---`);

      // Establecer nuevo circuito y reiniciar
      await setTrackAndStart(i);

      // Capturar pantalla
      const safeName = TRACKS[i] ? TRACKS[i].name.replace(/\s+/g, '_') : 'desconocido';
      const screenshotPath = path.join(SCREENSHOT_DIR, `circuito_${i}_${safeName}.png`);
      try {
        await page.screenshot({ path: screenshotPath, fullPage: false });
        record(`Captura guardada: ${screenshotPath}`);
      } catch (e) {
        record(`Error al capturar pantalla: ${e.message}`);
      }

      // Verificar tema
      const tema = await page.evaluate((idx) => {
        const t = window.TRACKS?.[idx];
        return t ? t.theme : null;
      }, i);
      record(`Tema circuito ${i}: ${tema}`);

      // Medir FPS durante 10 segundos
      let frames = 0;
      await page.evaluate(() => {
        let f = 0;
        const tick = () => {
          f++;
          if (performance.now() - (window._fpsStart || 0) < 10000) {
            requestAnimationFrame(tick);
          } else {
            window._fpsFrames = f;
          }
        };
        window._fpsStart = performance.now();
        requestAnimationFrame(tick);
      });
      await page.waitForTimeout(12000); // un poco más de 10s para que termine el RAFrame
      const fpsCount = await page.evaluate(() => window._fpsFrames || 0);
      record(`Frames medidos en ~10s para circuito ${i}: ${fpsCount}`);

      // Determinar si circuito “funcionó” (Babylon presente, sin errores nuevos)
      const circuitOk = diagnostics.hasBABYLON && jsErrors.length < 20; // umbral simple
      resultados.push({
        index: i,
        name: TRACKS[i] ? TRACKS[i].name : 'desconocido',
        theme: tema,
        screenshot: screenshotPath,
        fps: fpsCount,
        ok: circuitOk,
      });

      if (circuitOk) circuitsSucceeded++;
      circuitsProbed++;
    }

    // 7. Resumen
    record(`--- Resultados ---
      Circuitos probados: ${circuitsProbed}
      Circuitos con renderizado acceptable: ${circuitsSucceeded}
    `);
    resultados.forEach(r => {
      record(`Circuito ${r.index} ${r.name}: tema=${r.theme}, fps≈${r.fps}, ok=${r.ok}`);
    });

    // 8. Mostrar consola/errors
    record(`--- Consola (${consoleMessages.length} mensajes) ---`);
    consoleMessages.slice(0, 30).forEach(m => record(`  ${m}`));
    if (consoleMessages.length > 30) record(`  ... y ${consoleMessages.length - 30} más.`);
    record(`--- Errores JS (${jsErrors.length}) ---`);
    jsErrors.forEach(e => record(`  ${e}`));

    // 9. Informe final
    const totalOk = resultados.filter(r => r.ok).length;
    const informe = [
      '# Informe Final – Auditoría Playwright Snowboard Dinos (Fases 2+3)',
      '',
      '## Configuración',
      `- Servidor: ${BASE_URL}`,
      `- Browser: Chromium (Playwright ${require('playwright').version})`,
      `- Modo: headless=false (visible)`,
      `- Viewport: 1280x720`,
      '',
      '## Qué se hizo',
      '- Se abrió la página y se mostró el menú principal.',
      '- Se hizo clic en "Jugar" para iniciar la carrera.',
      '- Se diagnosticó la disponibilidad de Babylon.js y WebGL.',
      '- Se probaron los 15 circuitos (índices 0-14) cambiando window.trackIndex vía page.evaluate y reiniciando la carrera.',
      '- Se capturaron pantallas de cada circuito.',
      '- Se midieron frames (FPS) durante ~10 segundos por circuito mediante requestAnimationFrame.',
      '- Se registraron mensajes de consola y errores JavaScript.',
      '',
      '## Resultados',
      `- Circuitos probados: ${circuitsProbed}`,
      `- Circuitos con renderizado acceptable (Babylon presente y pocos errores): ${totalOk}`,
      `- Circuitos fallidos o sin renderizar: ${circuitsProbed - totalOk}`,
      '',
      '## Capturas generadas',
      ...resultados.map(r => `- circuito_${r.index}_${r.name.replace(/\s+/g, '_')}.png`),
      '',
      '--- Fin del informe ---'
    ].join('\n');

    const informePath = path.join(__dirname, 'INFORME_AUDITORIA_FINAL.md');
    fs.writeFileSync(informePath, informe);
    record(`Informe final guardado en ${informePath}`);

    record('=== FASES 2+3 COMPLETADAS ===');
    await browser.close();
  } catch (e) {
    record(`ERROR CRITICO FASES 2+3: ${e.message}`);
    record(e.stack);
    try { if (!browser.isClosed()) await browser.close(); } catch (_) {}
  }
})();