const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

const BASE_URL = 'http://localhost:8082';
const SCREENSHOT_DIR = path.resolve(__dirname, 'screenshots');
if (!fs.existsSync(SCREENSHOT_DIR)) fs.mkdirSync(SCREENSHOT_DIR, { recursive: true });

async function main() {
  const browser = await chromium.launch({ headless: false, slowMo: 100 });
  const context = await browser.newContext({ viewport: { width: 1280, height: 720 } });
  const page = await context.newPage();

  const logs = [];
  const errors404 = [];
  
  function record(msg) {
    const t = new Date().toISOString().replace('.000Z', ' ');
    const line = `${t} ${msg}`;
    logs.push(line);
    console.log(line);
  }

  // Monitor Network for 404s
  page.on('response', response => {
    if (response.status() === 404) {
      errors404.push({
        url: response.url(),
        status: response.status(),
        type: response.request().resourceType()
      });
      record(`[404] ${response.request().resourceType()}: ${response.url()}`);
    }
  });

  page.on('console', msg => record(`[CONSOLE] ${msg.text()}`));
  page.on('pageerror', err => record(`[JS ERROR] ${err.message}`));

  // 1. Load Page
  record('Iniciando navegación...');
  await page.goto(BASE_URL, { waitUntil: 'networkidle' });
  await page.waitForFunction(() => !!window.BABYLON, { timeout: 20000 });
  record('Babylon.js detectado.');
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, '01_menu_principal.png') });

  // 2. Follow UI Flow
  record('Haciendo clic en "Jugar"...');
  await page.click('button.action:has-text("Jugar")');
  await page.waitForTimeout(2000);
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, '02_seleccion_jugador.png') });

  record('Seleccionando 1 jugador...');
  await page.click('.panel-grid button.panel-card.selected');
  await page.waitForTimeout(2000);

  record('Haciendo clic en "#start"...');
  await page.click('button#start');
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, '03_inicio_carrera.png') });

  // 3. Wait for scene to populate
  record('Esperando inicialización de la escena (15s)...');
  
  // Wait 5s first check
  await page.waitForTimeout(5000);
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, '04_carrera_5s.png') });
  
  // Wait another 10s
  await page.waitForTimeout(10000);
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, '05_carrera_15s.png') });

  // 4. Deep Inspection of BABYLON internals
  const inspection = await page.evaluate(async () => {
    const results = {
      engineInstances: 0,
      scenes: [],
      renderLoopActive: false,
      fps: 0,
      canvasChanges: false
    };

    if (!window.BABYLON || !window.BABYLON.Engine) return results;
    
    const instances = window.BABYLON.Engine.Instances || [];
    results.engineInstances = instances.length;
    
    if (instances.length > 0) {
      const engine = instances[0];
      results.renderLoopActive = engine._activeRenderLoops && engine._activeRenderLoops.length > 0;
      results.fps = engine.getFps ? engine.getFps() : 0;
      
      const scenes = engine.scenes || [];
      for (const scene of scenes) {
        const sceneData = {
          meshCount: scene.meshes ? scene.meshes.length : 0,
          nodeCount: scene.transformNodes ? scene.transformNodes.length : 0,
          cameraCount: scene.cameras ? scene.cameras.length : 0,
          lightCount: scene.lights ? scene.lights.length : 0,
          activeCamera: scene.activeCamera ? scene.activeCamera.name : 'none',
          ready: scene.isReady(),
          frameIdStart: scene.getFrameId ? scene.getFrameId() : 0,
          frameIdEnd: 0,
          topMeshes: [],
          playerMeshes: []
        };

        // Wait a bit to see if frameId increments
        await new Promise(r => setTimeout(r, 200));
        sceneData.frameIdEnd = scene.getFrameId ? scene.getFrameId() : 0;

        if (scene.meshes) {
          sceneData.topMeshes = scene.meshes.slice(0, 30).map(m => ({
            name: m.name,
            vertices: m.getTotalVertices ? m.getTotalVertices() : 0,
            isVisible: m.isVisible,
            hasGeometry: !!m.geometry
          }));

          sceneData.playerMeshes = scene.meshes
            .filter(m => /rider|dino|char|player|board/i.test(m.name))
            .slice(0, 10)
            .map(m => m.name);
        }
        results.scenes.push(sceneData);
      }
    }

    // Check if canvas is actually being updated visually
    const canvas = document.querySelector('canvas');
    if (canvas) {
      const ctx = canvas.getContext('webgl2') || canvas.getContext('webgl');
      results.webgl = ctx ? 'present' : 'absent';
      
      // Simple visual change check over 100ms
      const p1 = canvas.toDataURL();
      await new Promise(r => setTimeout(r, 100));
      const p2 = canvas.toDataURL();
      results.canvasChanges = p1 !== p2;
    }

    return results;
  });

  record('Inspección completada.');
  
  // 5. Final Report Construction
  const report = [];
  report.push('# VERIFICACIÓN DEFINITIVA DEL RENDERIZADO 3D');
  report.push('');
  report.push('## 1. Evidencia de Ejecución');
  logs.forEach(l => report.push(`- ${l}`));
  report.push('');
  
  report.push('## 2. Inventario de Escenas y Mallas');
  if (inspection.engineInstances === 0) {
    report.push('**NO SE ENCONTRARON INSTANCIAS DEL MOTOR BABYLON.**');
  } else {
    report.push(`- Instancias de Engine: ${inspection.engineInstances}`);
    inspection.scenes.forEach((s, i) => {
      report.push(`### Escena ${i}`);
      report.push(`- Meshes: ${s.meshCount}`);
      report.push(`- TransformNodes: ${s.nodeCount}`);
      report.push(`- Cameras: ${s.cameraCount} (Activa: ${s.activeCamera})`);
      report.push(`- Lights: ${s.lightCount}`);
      report.push(`- Ready: ${s.ready}`);
      report.push(`- Frame ID: ${s.frameIdStart} -> ${s.frameIdEnd} (Incremento: ${s.frameIdEnd > s.frameIdStart})`);
      report.push('');
      report.push(`- Mallas de jugador detectadas: ${s.playerMeshes.join(', ') || 'Ninguna'}`);
      report.push('');
      report.push('#### Top 30 Mallas detectadas:');
      report.push('| Nombre | Vértices | Visible | Geometría |');
      report.push('|--------|----------|---------|-----------|');
      s.topMeshes.forEach(m => {
        report.push(`| ${m.name} | ${m.vertices} | ${m.isVisible} | ${m.hasGeometry} |`);
      });
    });
  }
  report.push('');

  report.push('## 3. Renderizado y Loop');
  report.push(`- Render Loop Activo: ${inspection.renderLoopActive}`);
  report.push(`- FPS: ${inspection.fps.toFixed(1)}`);
  report.push(`- Cambios visuales en canvas detectados: ${inspection.canvasChanges}`);
  report.push('');

  report.push('## 4. Errores 404 Detectados');
  if (errors404.length === 0) {
    report.push('No se detectaron errores 404.');
  } else {
    report.push('| Tipo | URL |');
    report.push('|------|-----|');
    errors404.forEach(e => report.push(`| ${e.type} | ${e.url} |`));
  }
  report.push('');

  report.push('## 5. Diagnóstico Final');
  let category = 'E. Resultado inconcluso';
  let reasoning = '';

  const hasEngine = inspection.engineInstances > 0;
  const hasScene = inspection.scenes.length > 0;
  const scene = inspection.scenes[0];
  const hasMeshes = hasScene && scene.meshCount > 100; 
  const isRendering = hasScene && (scene.frameIdEnd > scene.frameIdStart);

  if (hasEngine && hasScene && hasMeshes && isRendering) {
    category = 'A. Carrera 3D funcionando y comprobada.';
    reasoning = `Se detectó el motor, la escena contiene ${scene.meshCount} mallas y el Frame ID se incrementó (${scene.frameIdStart} -> ${scene.frameIdEnd}), confirmando el bucle de renderizado activo.`;
  } else if (hasEngine && hasScene && scene.meshCount > 0) {
    category = 'B. Motor y escena funcionando, pero faltan elementos 3D o no hay renderizado activo.';
    reasoning = `Se detectó la escena con ${scene.meshCount} mallas, pero el Frame ID no se incrementó o el número de mallas es insuficiente.`;
  } else if (hasEngine && hasScene) {
    category = 'C. Motor funcionando, pero escena sin renderizado comprobable.';
    reasoning = 'Escena detectada pero sin mallas o sin cambios visuales.';
  } else {
    category = 'D. Error de inicialización o ejecución.';
    reasoning = 'No se detectaron instancias del motor o falló el flujo de UI.';
  }

  report.push(`**Categoría:** ${category}`);
  report.push(`**Razonamiento:** ${reasoning}`);
  report.push('');
  report.push('---');
  report.push('Informe generado automáticamente por Playwright.');

  fs.writeFileSync(path.join(__dirname, 'VERIFICACION_DEFINITIVA_RENDER_3D.md'), report.join('\n'));
  record('Informe generado con éxito.');

  await browser.close();
}

main().catch(err => {
  console.error(err);
  process.exit(1);
});
