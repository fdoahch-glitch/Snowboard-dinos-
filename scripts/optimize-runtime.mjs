import { readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const file = join(process.cwd(), "www", "index.html");
let html = readFileSync(file, "utf8");

function replaceExactly(oldText, newText, label) {
  const count = html.split(oldText).length - 1;
  if (count !== 1) throw new Error(`Optimización ${label}: se esperaba 1 coincidencia y se encontraron ${count}. No se modificó el HTML.`);
  html = html.replace(oldText, newText);
}

replaceExactly(
  "scene=new BABYLON.Scene(engine);scene.collisionsEnabled=true;",
  "scene=new BABYLON.Scene(engine);scene.skipPointerMovePicking=true;scene.collisionsEnabled=true;",
  "selección por movimiento del puntero"
);
replaceExactly(
  "if(scene){if(gameState==='race'&&playerCount>1)",
  "if(scene&&gameState!=='menu'&&gameState!=='results'){if(gameState==='race'&&playerCount>1)",
  "renderizado solo durante la partida"
);
replaceExactly(
  "new BABYLON.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true,disableWebGL2Support:false,adaptToDeviceRatio:true})",
  "new BABYLON.Engine(canvas,true,{preserveDrawingBuffer:false,stencil:true,disableWebGL2Support:false},false)",
  "escala de dispositivo"
);
replaceExactly(
  "function capRes(){const d=window.devicePixelRatio||1,mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),cap=mob?3.4e6:8.5e6,px=canvas.clientWidth*canvas.clientHeight*d*d;W3.base=(px>cap?Math.sqrt(px/cap):1)/d;W3.lvl=W3.base;W3.fpsT=0;engine.setHardwareScalingLevel(W3.lvl)}",
  "function capRes(){const d=Math.max(1,window.devicePixelRatio||1),mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent),cap=mob?1.8e6:6e6,area=Math.max(1,canvas.clientWidth*canvas.clientHeight),effectiveDpr=Math.min(d,Math.sqrt(cap/area));W3.base=1/effectiveDpr;W3.lvl=W3.base;W3.fpsT=0;engine.setHardwareScalingLevel(W3.lvl)}",
  "presupuesto de píxeles"
);
replaceExactly(
  "gpu?new BABYLON.GPUParticleSystem('snow',{capacity:6000},scene):new BABYLON.ParticleSystem('snow',3000,scene)",
  "gpu?new BABYLON.GPUParticleSystem('snow',{capacity:mob?1200:3000},scene):new BABYLON.ParticleSystem('snow',mob?700:1600,scene)",
  "capacidad de nieve"
);
replaceExactly(
  "function initSnow(){if(W3.snow)return;const tx=",
  "function initSnow(){if(W3.snow)return;const mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);const tx=",
  "detección móvil de partículas"
);
replaceExactly("ps.emitRate=1800;", "ps.emitRate=mob?240:650;", "tasa de emisión de nieve");
replaceExactly(
  "new BABYLON.ShadowGenerator(1024,sun);shadowGen.useBlurExponentialShadowMap=true;shadowGen.blurKernel=12;",
  "new BABYLON.ShadowGenerator(512,sun);shadowGen.useBlurExponentialShadowMap=false;shadowGen.usePoissonSampling=true;",
  "sombras"
);
replaceExactly(
  "pp.samples=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent)?2:4;pp.fxaaEnabled=true;pp.bloomEnabled=true;pp.bloomThreshold=.78;pp.bloomWeight=.35;pp.bloomKernel=48;pp.sharpenEnabled=true;pp.sharpen.edgeAmount=.25;const ip=pp.imageProcessing;ip.toneMappingEnabled=true;ip.toneMappingType=BABYLON.ImageProcessingConfiguration.TONEMAPPING_ACES;ip.exposure=1.15;ip.contrast=1.08;ip.vignetteEnabled=true;ip.vignetteWeight=2.2",
  "const mob=/Android|iPhone|iPad|Mobile/i.test(navigator.userAgent);pp.samples=mob?1:2;pp.fxaaEnabled=true;pp.bloomEnabled=!mob;pp.bloomThreshold=.78;pp.bloomWeight=.3;pp.bloomKernel=24;pp.sharpenEnabled=false;const ip=pp.imageProcessing;ip.toneMappingEnabled=true;ip.toneMappingType=BABYLON.ImageProcessingConfiguration.TONEMAPPING_ACES;ip.exposure=1.15;ip.contrast=1.08;ip.vignetteEnabled=!mob;ip.vignetteWeight=2.2",
  "pipeline"
);
replaceExactly(
  "if(W3.snowE&&camera)W3.snowE.copyFrom(camera.position).addInPlace(new BABYLON.Vector3(0,18,0));",
  "if(W3.snowE&&camera){W3.snowE.copyFrom(camera.position);W3.snowE.y+=18;}",
  "asignación por fotograma"
);
replaceExactly(
  "window.addEventListener('resize',()=>{capRes();engine.resize()});",
  "window.snowPerf=()=>({fps:Math.round(engine.getFps()),frameMs:+(1000/Math.max(1,engine.getFps())).toFixed(2),hardwareScaling:+engine.getHardwareScalingLevel().toFixed(3),meshes:scene.meshes.length,activeMeshes:scene.getActiveMeshes().length,particles:scene.particleSystems.reduce((n,p)=>n+(p.getActiveCount?p.getActiveCount():0),0),webgl:engine.webGLVersion});window.addEventListener('resize',()=>{capRes();engine.resize()});",
  "diagnóstico"
);
writeFileSync(file, html, "utf8");
console.log("Optimización aplicada a www/index.html; HTML fuente original sin cambios.");
