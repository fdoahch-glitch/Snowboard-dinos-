const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots/circuits');
const REPORT_PATH = path.resolve(__dirname, 'INFORME_VALIDACION_15_CIRCUITOS.md');

if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

const TRACKS = [
  { id: 0, name: 'Sunny Mountain', theme: 'snow', kind: 'race' },
  { id: 1, name: 'Turtle Island', theme: 'tropical', kind: 'race' },
  { id: 2, name: 'Jingle Town', theme: 'town', kind: 'race' },
  { id: 3, name: 'Snowman Robot', theme: 'snow', kind: 'boss' },
  { id: 4, name: "Wendy's House", theme: 'house', kind: 'race' },
  { id: 5, name: "Linda's Castle", theme: 'castle', kind: 'race' },
  { id: 6, name: 'Crazy Jungle', theme: 'jungle', kind: 'race' },
  { id: 7, name: 'Dinosaur Boss', theme: 'jungle', kind: 'boss' },
  { id: 8, name: 'Starlight Highway', theme: 'space', kind: 'race' },
  { id: 9, name: 'Haunted House', theme: 'haunted', kind: 'race' },
  { id: 10, name: 'Ice Land', theme: 'ice', kind: 'race' },
  { id: 11, name: 'Speed Cross — Snowboard Street', theme: 'snow', kind: 'skill' },
  { id: 12, name: 'Shoot Cross — Snowboard Street', theme: 'town', kind: 'skill' },
  { id: 13, name: 'Trick Game — X-Course', theme: 'ice', kind: 'skill' },
  { id: 14, name: 'Damien Robot', theme: 'space', kind: 'boss' }
];

function record(msg) {
  const t = new Date().toISOString().replace('.000Z', ' ');
  console.log(`${t} ${msg}`);
}

(async () => {
  try {
    record('=== AUDITORIA DE LOS 15 CIRCUITOS SNOWBOARD DINOS ===');
    record(`Servidor: ${BASE_URL}`);

    const browser = await chromium.launch({ headless: false, slowMo: 100 });
    const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
    const page = await context.newPage();

    // Console + error monitoring
    const consoleMessages = [];
    const jsErrors = [];
    const pageErrors = [];
    const errors404 = [];

    page.on('console', msg => {
      const entry = msg.text();
      consoleMessages.push(entry);
      record(`[CONSOLE] ${entry}`);
    });

    page.on('pageerror', err => {
      jsErrors.push(err.message);
      record(`[JS ERROR] ${err.message}`);
    });

    page.on('response', response => {
      if (response.status() === 404) {
        errors404.push({
          url: response.url(),
          type: response.request().resourceType()
        });
      }
    });

    // 1. Navegar a la página
    record('Navegando a la página...');
    await page.goto(BASE_URL, { waitUntil: 'networkidle' });
    await page.waitForFunction(() => !!window.BABYLON, { timeout: 15000 });
    record('Babylon.js disponible');

    // 2. Click en "Jugar"
    record('Clic en "Jugar"...');
    await page.click('button.action:has-text("Jugar")');
    await page.waitForTimeout(2000);

    // 3. Seleccionar 1 jugador
    record('Seleccionando 1 jugador...');
    await page.click('.panel-grid button.panel-card.selected');
    await page.waitForTimeout(2000);

    // Array de resultados
    const resultados = [];

    // Probar cada circuito
    for (let i = 0; i < 15; i++) {
      const track = TRACKS[i];
      record(`\n--- Probando circuito ${i}: ${track.name} (${track.theme}) ---`);

      try {
        // Hacer clic en el botón data-track="${i}"
        record(`Clic en botón data-track="${i}"...`);
        const trackBtn = await page.$(`button[data-track="${i}"]`);
        
        if (!trackBtn) {
          record(`❌ Botón data-track="${i}" NO encontrado en la página actual`);
          resultados.push({
            index: i,
            name: track.name,
            theme: track.theme,
            status: 'FAILED - button not found',
            screenshot: null,
            fps: { avg: 0, min: 0, max: 0 },
            meshes: 0,
            errors: 'Button not found',
            consoleCount: consoleMessages.length
          });
          // Try pressing "#start" anyway to see if we can proceed
          await page.click('button#start');
          await page.waitForTimeout(5000);
          continue;
        }

        // Scroll y click
        const box = await trackBtn.boundingBox();
        if (box) {
          await trackBtn.scrollIntoViewIfNeeded();
          await trackBtn.click();
          record(`✅ Botón data-track="${i}" clickeado`);
        } else {
          await trackBtn.click();
          record(`✅ Botón data-track="${i}" clickeado (sin scroll)`);
        }

        await page.waitForTimeout(1000); // Esperar panel de pistas

        // Hacer clic en "#start" para iniciar carrera
        record('Clic en "#start" para iniciar carrera...');
        await page.click('button#start');
        await page.waitForTimeout(3000); // Esperar inicio y compilación de shaders

        // 4. Esperar a que la escena esté lista
        record('Esperando a que la escena se inicialice (15s)...');
        let sceneReady = false;
        let meshesCount = 0;
        let fpsSamples = [];

        // Medir FPS y verificar escena durante 30 segundos
        const fpsStart = performance.now();
        let frameCount = 0;
        let lastTimestamp = performance.now();

        // Capturar pantalla después de esperar
        const screenshotPath = path.join(SCREENSHHOT_DIR, `circuito_${i}_${track.name.replace(/\\s+/g, '_')}.png`);
        try {
          await page.screenshot({ path: screenshotPath, fullPage: false });
          record(`Captura guardada: ${screenshotPath}`);
        } catch (e) {
          record(`Error al capturar pantalla: ${e.message}`);
          screenshotPath = null;
        }

        // Bucle de medición de 30 segundos
        const measurePromise = new Promise(resolve => {
          const tick = () => {
            const now = performance.now();
            frameCount++;
            
            // Cada segundo, registrar FPS
            if (now - lastTimestamp >= 1000) {
              const currentFps = frameCount / ((now - fpsStart) / 1000);
              fpsSamples.push({ time: (now - fpsStart) / 1000, fps: currentFps });
              lastTimestamp = now;
              frameCount = 0;
            }
            
            if (performance.now() - fpsStart < 30000) {
              requestAnimationFrame(tick);
            } else {
              resolve({
                fpsSamples,
                totalTime: 30
              });
            }
          };
          requestAnimationFrame(tick);
        });

        await measurePromise;
        record(`FPS medidos: ${fpsSamples.length} muestras`);

        // Calcular estadísticas de FPS
        const fpsValues = fpsSamples.map(s => s.fps);
        const avgFps = fpsValues.length > 0 ? fpsValues.reduce((a, b) => a + b, 0) / fpsValues.length : 0;
        const minFps = fpsValues.length > 0 ? Math.min(...fpsValues) : 0;
        const maxFps = fpsValues.length > 0 ? Math.max(...fpsValues) : 0;

        // Verificar estado de la escena mediante evaluate
        const diag = await page.evaluate(() => {
          if (!window.BABYLON || !window.BABYLON.Engine.Instances || window.BABYLON.Engine.Instances.length === 0) {
            return { engine: false, scene: false, meshes: 0 };
          }
          const engine = window.BABYLON.Engine.Instances[0];
          const scene = engine.scenes ? engine.scenes[0] : null;
          if (!scene) return { engine: true, scene: false, meshes: 0 };
          return {
            engine: true,
            scene: true,
            meshes: scene.meshes ? scene.meshes.length : 0,
            cameras: scene.cameras ? scene.cameras.length : 0,
            activeCamera: !!scene.activeCamera
          };
        });

        record(`Diagnóstico escena: engine=${diag.engine}, scene=${diag.scene}, meshes=${diag.meshes}, cameras=${diag.cameras}`);

        // Determinar estado
        let status = 'PENDING';
        let esAprobado = false;
        let observado = false;

        if (!diag.engine) {
          status = 'FAILED - no engine';
        } else if (!diag.scene) {
          status = 'FAILED - no scene';
        } else if (diag.meshes <= 0) {
          status = 'FAILED - no meshes';
        } else if (diag.meshes > 0 && diag.meshes < 100) {
          // Pocas mallas pero existen - podría ser circuito cargado parcialmente
          status = 'OBSERVADO - few meshes';
          observado = true;
        } else if (diag.meshes >= 100) {
          // Buena cantidad de mallas
          status = 'APROBADO - good mesh count';
          esAprobado = true;
        }

        record(`--- Resultado circuito ${i}: ${track.name} ---`);
        record(`Status: ${status}`);
        record(`FPS promedio: ${avgFps.toFixed(1)} (mín: ${minFps.toFixed(1)}, máx: ${maxFps.toFixed(1)})`);
        record(`Mallas: ${diag.meshes}`);
        record(`Cámaras: ${diag.cameras}`);
        record(`Active camera: ${diag.activeCamera}`);

        resultados.push({
          index: i,
          name: track.name,
          theme: track.theme,
          status: status,
          screenshot: screenshotPath,
          fps: { avg: avgFps, min: minFps, max: maxFps },
          meshes: diag.meshes,
          cameras: diag.cameras,
          activeCamera: diag.activeCamera,
          errors: jsErrors.slice().length,
          consoleCount: consoleMessages.length
        });

        // Volver al menú presionando "back" para probar el siguiente circuito
        record('Volviendo al menú para probar siguiente circuito...');
        try {
          await page.click('button#back');
          await page.waitForTimeout(2000);
          // Wait for menu to reappear
          try {
            await page.waitForSelector('#menu', { timeout: 5000 });
          } catch (e) {
            record('No se regresó al menú automáticamente, recargando...');
            await page.reload();
            await page.waitForFunction(() => !!window.BABYLON, { timeout: 15000 });
          }
        } catch (e) {
          record('Error al volver al menú: ' + e.message);
          await page.reload();
          await page.waitForFunction(() => !!window.BABYLON, { timeout: 15000 });
        }

      } catch (e) {
        record(`❌ ERROR CRÍTICO en circuito ${i}: ${e.message}`);
        record(e.stack);
        resultados.push({
          index: i,
          name: track.name,
          theme: track.theme,
          status: 'FAILED - exception: ' + e.message,
          screenshot: null,
          fps: { avg: 0, min: 0, max: 0 },
          meshes: 0,
          errors: jsErrors.slice().length,
          consoleCount: consoleMessages.length
        });
        // Intentar reiniciar
        try { await page.reload(); } catch (e) { }
        try { await page.waitForFunction(() => !!window.BABYLON, { timeout: 15000 }); } catch (e) { }
      }
    }

    // 5. Generar informe final
    record('\n=== GENERANDO INFORME FINAL ===');

    const totalAprobados = resultados.filter(r => r.status.includes('APROBADO')).length;
    const totalObservados = resultados.filter(r => r.status.includes('OBSERVADO')).length;
    const totalFallidos = resultados.filter(r => r.status.includes('FAILED')).length;
    const totalPendientes = 15 - resultados.length;

    const informe = [
      '# Informe de Validación de 15 Circuitos – Snowboard Dinos (Playwright)',
      '',
      '## Configuración',
      `- Servidor: ${BASE_URL}`,
      `- Browser: Chromium (Playwright ${require('playwright').version})`,
      `- Modo: headless=false (visible)`,
      `- Viewport: 1280x720`,
      `- Circuitos probados: 15`,
      '',
      '## Resultados por Circuito',
      '',
      '| ID | Nombre | Tema | Status | Mallas | FPS Promedio | FPS Mín | FPS Máx | Captura |',
      '|----|--------|------|--------|--------|------------|---------|---------|---------|',
      ...resultados.map(r => {
        const captureRef = r.screenshot ? `circuito_${r.index}_${r.name.replace(/\\s+/g, '_')}.png` : 'N/A';
        return `| ${r.index} | ${r.name} | ${r.theme} | ${statusReplace(r.status)} | ${r.meshes} | ${r.fps.avg.toFixed(1)} | ${r.fps.min.toFixed(1)} | ${r.fps.max.toFixed(1)} | ${captureRef} |`;
      }),
      '',
      '## Resumen General',
      `- Circuitos aprobados: ${totalAprobados}`,
      `- Circuitos observados: ${totalObservados}`,
      `- Circuitos fallidos: ${totalFallidos}`,
      `- Circuitos no verificados: ${totalPendientes}`,
      `- FPS global promedio: ${resultadoFpsGlobal(resultados).toFixed(1)}`,
      '',
      '## Diagnóstico por Circuito (detalle)',
      ...resultados.map(r => {
        return `### Circuito ${r.index}: ${r.name} (${r.theme})`;
      }),
      '',
      '## Consola JavaScript',
      `${consoleMessages.length > 0 ? 'Se capturaron ' + consoleMessages.length + ' mensajes de consola.' : 'No se capturaron mensajes de consola.'}`,
      `${jsErrors.length > 0 ? 'Se capturaron ' + jsErrors.length + ' errores JavaScript.' : 'No se capturaron errores JavaScript.'}`,
      '',
      '## Errores 404',
      `${errors404.length > 0 ? 'Se detectaron ' + errors404.length + ' solicitudes 404:' : 'No se detectaron errores 404.'}`,
      ...errors404.slice(0, 10).map(e => `- ${e.type}: ${e.url}`),
      '',
      '## Comentarios Finales',
      ...resultados.map(r => `- Circuito ${r.index} ${r.name}: ${r.status}`),
      '',
      '--- Fin del informe ---'
    ];

    fs.writeFileSync(REPORT_PATH, informe.join('\n'));
    record(`Informe guardado en ${REPORT_PATH}`);

    // Cerrar browser
    await browser.close();
    record('=== AUDITORIA DE 15 CIRCUITOS COMPLETADA ===');

  } catch (e) {
    record(`ERROR CRITICO: ${e.message}`);
    record(e.stack);
    try { if (!browser.isClosed()) await browser.close(); } catch (_) {}
  }
})();

// Funciones auxiliares
function statusReplace(status) {
  if (status.includes('APROBADO')) return 'APROBADO';
  if (status.includes('OBSERVADO')) return 'OBSERVADO';
  if (status.includes('FAILED')) return 'FALLIDO';
  return 'PENDIENTE';
}

function resultadoFpsGlobal(resultados) {
  const allFps = resultados.flatMap(r => [r.fps.avg, r.fps.min, r.fps.max]);
  if (allFps.length === 0) return 0;
  return allFps.reduce((a, b) => a + b, 0) / allFps.length;
}