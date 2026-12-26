import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const file = join(process.cwd(), "www", "index.html");
let html = readFileSync(file, "utf8");

// Script de optimización segura:
// Solo aplica cambios si el texto viejo sigue presente en el HTML actual.
// Si no se encuentra, registra y pasa de alto, evitando romper la nueva versión Claude.

function safeReplace(oldText, newText, label) {
  if (html.includes(oldText)) {
    const count = html.split(oldText).length - 1;
    if (count !== 1) console.warn(`Optimización ${label}: se encontraron ${count} coincidencias; se omitirá la sustitución para evitar daños.`);
    else {
      html = html.replace(oldText, newText);
      console.log(`Optimización aplicada: ${label}`);
    }
  } else {
    console.info(`Optimización ${label}: texto viejo no encontrado en el HTML actual; se omitió (versión Claude).`);
  }
}

// 1. selección por movimiento del puntero (solo si existe el fragmento antiguo)
safeReplace(
  "scene=new BABYLON.Scene(engine);scene.collisionsEnabled=true;",
  "scene=new BABYLON.Scene(engine);scene.skipPointerMovePicking=true;scene.collisionsEnabled=true;",
  "selección por movimiento del puntero"
);

// 2. renderizado solo durante la partida (solo si existe)
safeReplace(
  "if(scene){if(gameState==='race'&&playerCount>1)",
  "if(scene&&gameState!=='menu'&&gameState!=='results'){if(gameState==='race'&&playerCount>1)",
  "renderizado solo durante la partida"
);

// 3. escala de dispositivo (solo si existe el parámetro antiguo)
safeReplace(
  "new BABYLON.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true,disableWebGL2Support:false,adaptToDeviceRatio:true})",
  "new BABYLON.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true,disableWebGL2Support:false},false)",
  "escala de dispositivo"
);

// 4. presupuesto de píxeles (solo si existe la función capRes antigua)
safeReplace(
  "function capRes(){const d=window.devicePixelRatio||1,mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),cap=mob?3.4e6:8.5e6,px=canvas.clientWidth*canvas.clientHeight*d*d;W3.base=(px>cap?Math.sqrt(px/cap):1)/d;W3.lvl=W3.base;W3.fpsT=0;engine.setHardwareScalingLevel(W3.lvl)}",
  "function capRes(){const d=Math.max(1,window.devicePixelRatio||1),mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),cap=mob?1.8e6:6e6,area=Math.max(1,canvas.clientWidth*canvas.clientHeight),effectiveDpr=Math.min(d,Math.sqrt(cap/area));W3.base=1/effectiveDpr;W3.lvl=W3.base;W3.fpsT=0;engine.setHardwareScalingLevel(W3.lvl)}",
  "presupuesto de píxeles"
);

// 5. capacidad de nieve (solo si existe el fragmento antiguo)
safeReplace(
  "gpu?new BABYLON.GPUParticleSystem('snow',{capacity:6000},scene):new BABYLON.ParticleSystem('snow',3000,scene)",
  "gpu?new BABYLON.GPUParticleSystem('snow',{capacity:mob?1200:3000},scene):new BABYLON.ParticleSystem('snow',mob?700:1600,scene)",
  "capacidad de nieve"
);

// 6. detección móvil de partículas (solo si existe)
safeReplace(
  "function initSnow(){if(W3.snow)return;const tx=",
  "function initSnow(){if(W3.snow)return;const mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);const tx=",
  "detección móvil de partículas"
);

// 7. tasa de emisión de nieve (solo si existe)
safeReplace("ps.emitRate=1800;", "ps.emitRate=mob?240:650;", "tasa de emisión de nieve");

// 8. sombras (solo si existe el fragmento antiguo de ShadowGenerator)
safeReplace(
  "new BABYLON.ShadowGenerator(1024,sun);shadowGen.useBlurExponentialShadowMap=true;shadowGen.blurKernel=12;",
  "new BABYLON.ShadowGenerator(512,sun);shadowGen.useBlurExponentialShadowMap=false;shadowGen.usePoissonSampling=true;",
  "sombras"
);

// 9. pipeline (solo si existe el bloque antiguo de configuración)
// El HTML de Claude ya trae su propia configuración en initEngine, por lo que este reemplazo se omite salvo que sea explícitamente necesario.
// Se marca como no aplicado por ahora.
console.info("Optimización pipeline: omitida — el HTML Claude ya incluye su propia configuración de rendering pipeline.");

// 10. diagnóstico (solo si existe el listener antiguo)
safeReplace(
  "window.addEventListener('resize',()=>{capRes();engine.resize()})",
  "window.snowPerf=()=>({fps:Math.round(engine.getFps()),frameMs:+(1000/Math.max(1,engine.getFps())).toFixed(2),hardwareScaling:+engine.getHardwareScalingLevel().toFixed(3),meshes:scene.meshes.length,activeMeshes:scene.getActiveMeshes().length,particles:scene.particleSystems.reduce((n,p)=>n+(p.getActiveCount?p.getActiveCount():0),0),webgl:engine.webGLVersion});window.addEventListener('resize',()=>{capRes();engine.resize()})",
  "diagnóstico"
);

writeFileSync(file, html, "utf8");
console.log("Optimizaciones seguras finalizadas; HTML www/index.html sin modificaciones destructivas.");