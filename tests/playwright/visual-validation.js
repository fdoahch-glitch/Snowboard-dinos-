const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots_validation');
if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

async function main() {
  const browser = await chromium.launch({ headless: false, slowMo: 100 });
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await context.newPage();

  const record = (msg) => {
    const t = new Date().toISOString().replace('.000Z', ' ');
    console.log(`${t} ${msg}`);
  };

  record('Navegando a Snowboard Dinos...');
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => !!window.BABYLON && window.BABYLON.Engine.Instances.length > 0, { timeout: 20000 });

  // 1. Iniciar flujo UI
  record('Iniciando flujo: Menú -> Jugar');
  await page.click('button.action:has-text("Jugar")');
  await page.waitForTimeout(1000);
  
  record('Seleccionando 1 Jugador...');
  await page.click('.panel-grid button.panel-card.selected');
  await page.waitForTimeout(1000);

  record('Clic en #start...');
  await page.click('button#start');
  record('Carrera iniciada.');

  const validationResults = {
    sceneReadyStates: [],
    visualComparisons: [],
    performance: null
  };

  // 2. Monitoreo de Scene Ready a intervalos
  const checkIntervals = [0, 5000, 10000, 20000];
  for (const ms of checkIntervals) {
    if (ms > 0) await page.waitForTimeout(ms - (checkIntervals[checkIntervals.indexOf(ms)-1] || 0));
    
    const state = await page.evaluate(() => {
      if (!window.BABYLON || !window.BABYLON.Engine.Instances[0]) return null;
      const engine = window.BABYLON.Engine.Instances[0];
      const scene = engine.scenes[0];
      if (!scene) return null;

      const notReadyMats = scene.materials.filter(m => !m.isReady()).map(m => m.name);
      const notReadyTextures = scene.textures.filter(t => !t.isReady()).map(t => t.name || t.url);

      return {
        isReady: scene.isReady(),
        isDisposed: scene.isDisposed,
        engineDisposed: engine.isDisposed,
        meshes: scene.meshes.length,
        waitingItems: scene.getWaitingItemsCount ? scene.getWaitingItemsCount() : 'N/A',
        activeCamera: scene.activeCamera ? scene.activeCamera.name : 'none',
        notReadyMaterials: notReadyMats.slice(0, 5),
        notReadyMaterialsCount: notReadyMats.length,
        notReadyTextures: notReadyTextures.slice(0, 5),
        notReadyTexturesCount: notReadyTextures.length
      };
    });
    
    validationResults.sceneReadyStates.push({ time: ms / 1000, state });
    record(`T=${ms/1000}s: scene.isReady() = ${state?.isReady}, waitingItems = ${state?.waitingItems}`);
  }

  // 3. Capturas y Comparación Visual
  // Capturamos el canvas en momentos específicos
  const captureTimes = [0, 2000, 5000, 10000, 15000];
  const screenshots = [];
  
  // Re-empezamos para tener tiempos precisos de captura visual
  // O mejor, capturamos durante el loop de 30s de rendimiento
  record('Iniciando captura visual y medición de rendimiento (30s)...');
  
  // Usaremos un script in-page para medir rendimiento y cambios visuales
  const performancePromise = page.evaluate(async (times) => {
    const engine = window.BABYLON.Engine.Instances[0];
    const scene = engine.scenes[0];
    const canvas = document.querySelector('canvas');
    
    const stats = {
      fps: [],
      frameTimes: [],
      visualDeltas: []
    };

    const startTime = performance.now();
    let lastFrameTime = startTime;
    let frameCount = 0;
    
    // Para comparación visual: guardamos snapshots de pixeles en los tiempos indicados
    const visualSnapshots = [];
    const targetTimes = [...times];
    
    return new Promise((resolve) => {
      const loop = () => {
        const now = performance.now();
        const elapsed = now - startTime;
        const frameTime = now - lastFrameTime;
        lastFrameTime = now;
        
        stats.frameTimes.push(frameTime);
        if (engine.getFps) stats.fps.push(engine.getFps());

        // Captura visual en tiempos específicos
        if (targetTimes.length > 0 && elapsed >= targetTimes[0]) {
          targetTimes.shift();
          // Dibujamos a un canvas temporal para obtener pixeles de forma segura
          const tempCanvas = document.createElement('canvas');
          tempCanvas.width = 160; // Miniatura para comparación rápida
          tempCanvas.height = 90;
          const tCtx = tempCanvas.getContext('2d');
          tCtx.drawImage(canvas, 0, 0, tempCanvas.width, tempCanvas.height);
          visualSnapshots.push({
            time: elapsed,
            data: tCtx.getImageData(0, 0, tempCanvas.width, tempCanvas.height).data
          });
        }

        if (elapsed < 30000) {
          requestAnimationFrame(loop);
        } else {
          // Procesar deltas visuales
          for (let i = 1; i < visualSnapshots.length; i++) {
            const d1 = visualSnapshots[i-1].data;
            const d2 = visualSnapshots[i].data;
            let diff = 0;
            for (let j = 0; j < d1.length; j += 4) {
              // Comparamos RGB, ignoramos Alpha para simplicidad
              if (Math.abs(d1[j] - d2[j]) > 10 || 
                  Math.abs(d1[j+1] - d2[j+1]) > 10 || 
                  Math.abs(d1[j+2] - d2[j+2]) > 10) {
                diff++;
              }
            }
            stats.visualDeltas.push({
              from: visualSnapshots[i-1].time / 1000,
              to: visualSnapshots[i].time / 1000,
              diffPercent: (diff / (d1.length / 4)) * 100
            });
          }
          resolve(stats);
        }
      };
      requestAnimationFrame(loop);
    });
  }, captureTimes);

  // Mientras corre el performance, tomamos capturas reales de Playwright para el informe
  for (const ms of captureTimes) {
    await page.waitForTimeout(2000); // Espaciado
    const filename = `canvas_${ms/1000}s.png`;
    await page.locator('canvas').first().screenshot({ path: path.join(SCREENSHOT_DIR, filename) });
    record(`Captura Playwright guardada: ${filename}`);
  }

  const stats = await performancePromise;
  validationResults.performance = stats;

  // 4. Generar Informe
  record('Generando informe final...');
  const report = [];
  report.push('# VALIDACIÓN VISUAL Y ESTADO DE SCENE READY');
  report.push('');
  
  report.push('## 1. Estado de Inicialización de Escena (scene.isReady)');
  report.push('| Tiempo | isReady | Waiting Items | Meshes | Not Ready (Mats/Tex) |');
  report.push('|--------|---------|---------------|--------|----------------------|');
  validationResults.sceneReadyStates.forEach(r => {
    report.push(`| ${r.time}s | ${r.state?.isReady} | ${r.state?.waitingItems} | ${r.state?.meshes} | ${r.state?.notReadyMaterialsCount} / ${r.state?.notReadyTexturesCount} |`);
  });
  
  const lastState = validationResults.sceneReadyStates[validationResults.sceneReadyStates.length - 1].state;
  if (!lastState?.isReady) {
    report.push('');
    report.push('**Anomalía detectada:** La escena no llega al estado `isReady: true` incluso tras 20 segundos.');
    report.push('**Recursos pendientes:**');
    report.push(`- Materiales no listos (${lastState?.notReadyMaterialsCount}): ${lastState?.notReadyMaterials.join(', ')}...`);
    report.push(`- Texturas no listas (${lastState?.notReadyTexturesCount}): ${lastState?.notReadyTextures.join(', ')}...`);
  }
  report.push('');

  report.push('## 2. Actividad de Renderizado y Movimiento Visual');
  report.push('| Intervalo | Diferencia Visual (%) | ¿Hay movimiento real? |');
  report.push('|-----------|-----------------------|-----------------------|');
  stats.visualDeltas.forEach(d => {
    const hasMovement = d.diffPercent > 0.1;
    report.push(`| ${d.from.toFixed(1)}s -> ${d.to.toFixed(1)}s | ${d.diffPercent.toFixed(2)}% | ${hasMovement ? 'SÍ' : 'NO'} |`);
  });
  report.push('');
  report.push('**Diagnóstico Visual:**');
  const totalMovement = stats.visualDeltas.reduce((a, b) => a + b.diffPercent, 0);
  if (totalMovement < 0.5) {
    report.push('**CRÍTICO:** Se detectan cambios visuales nulos o insignificantes en el canvas a pesar de que el motor reporta frames.');
    report.push('Esto sugiere que el canvas no se está actualizando con el contenido de la escena 3D o que la cámara está estática en un punto vacío.');
  } else {
    report.push('Se detecta actividad visual consistente en el canvas.');
  }
  report.push('');

  report.push('## 3. Rendimiento (30 Segundos)');
  const avgFps = stats.fps.reduce((a,b) => a+b, 0) / stats.fps.length;
  const minFps = Math.min(...stats.fps);
  const maxFps = Math.max(...stats.fps);
  const avgFt = stats.frameTimes.reduce((a,b) => a+b, 0) / stats.frameTimes.length;
  const sortedFt = [...stats.frameTimes].sort((a,b) => a-b);
  const p95Ft = sortedFt[Math.floor(sortedFt.length * 0.95)];

  report.push(`- **FPS Promedio:** ${avgFps.toFixed(1)}`);
  report.push(`- **FPS Mínimo:** ${minFps.toFixed(1)}`);
  report.push(`- **FPS Máximo:** ${maxFps.toFixed(1)}`);
  report.push(`- **Frame Time Promedio:** ${avgFt.toFixed(2)}ms`);
  report.push(`- **Frame Time P95:** ${p95Ft.toFixed(2)}ms`);
  report.push('');

  report.push('## 4. Diagnóstico Final');
  let status = 'INCONCLUSO';
  if (totalMovement > 1 && lastState?.isReady) status = 'A. Carrera 3D funcionando y comprobada.';
  else if (totalMovement < 0.5) status = 'C. Motor funcionando, pero escena sin renderizado comprobable (Imagen estática).';
  else if (!lastState?.isReady) status = 'B. Motor y escena funcionando, pero faltan elementos 3D o carga incompleta (Scene not ready).';

  report.push(`**Resultado:** ${status}`);
  report.push('');
  report.push('---');
  report.push('Informe generado por Playwright.');

  fs.writeFileSync(path.join(__dirname, 'VALIDACION_VISUAL_Y_SCENE_READY.md'), report.join('\n'));
  record('Informe generado con éxito.');

  await browser.close();
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
