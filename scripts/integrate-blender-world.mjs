import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { join } from "node:path";

const root = process.cwd();
const file = join(root, "www", "index.html");
if (!existsSync(file)) throw new Error("No existe www/index.html; ejecuta prepare:web primero.");
let html = readFileSync(file, "utf8");

function replaceExactly(oldText, newText, label) {
  const count = html.split(oldText).length - 1;
  if (count !== 1) throw new Error(`Integración Cordillera (${label}): se esperaba 1 coincidencia y se encontraron ${count}.`);
  html = html.replace(oldText, newText);
}

replaceExactly(
  "function point(s,x=0,h=0){const t=trackData||TRACKS[trackIndex],L=t.length,id=t.id;",
  `function routePoint(t,s,x=0,h=0){
  const route=t._route,cum=t._routeCum,last=route.length-1,d=clamp(s,0,t.length)/(t._routeScale||3.2);
  let lo=0,hi=last;
  while(lo+1<hi){const mid=(lo+hi)>>1;if(cum[mid]<=d)lo=mid;else hi=mid;}
  const i=Math.min(last-1,lo),span=Math.max(1e-6,cum[i+1]-cum[i]),u=clamp((d-cum[i])/span,0,1);
  const at=k=>route[Math.max(0,Math.min(last,k))];
  const p0=at(i-1),p1=at(i),p2=at(i+1),p3=at(i+2);
  const c=(a,b,c0,e)=>.5*((2*b)+(-a+c0)*u+(2*a-5*b+4*c0-e)*u*u+(-a+3*b-3*c0+e)*u*u*u);
  const center=new BABYLON.Vector3(c(p0.x,p1.x,p2.x,p3.x),c(p0.y,p1.y,p2.y,p3.y),c(p0.z,p1.z,p2.z,p3.z));
  const tangent=p2.subtract(p1).normalize(),side=new BABYLON.Vector3(tangent.z,0,-tangent.x).normalize();
  return new BABYLON.Vector3(center.x+side.x*x,center.y+h,center.z+side.z*x);
}
function point(s,x=0,h=0){const t=trackData||TRACKS[trackIndex];if(t.downhill&&t._route)return routePoint(t,s,x,h);const L=t.length,id=t.id;`
);

replaceExactly(
  "function makeTrack(){if(trackRoot)trackRoot.dispose();trackRoot=new BABYLON.TransformNode('trackRoot',scene);trackData=TRACKS[trackIndex];const t=trackData;scene.clearColor=",
  `async function makeTrack(){if(trackRoot)trackRoot.dispose();trackRoot=new BABYLON.TransformNode('trackRoot',scene);trackData=TRACKS[trackIndex];const t=trackData;
if(t.downhill){
  const worldId=t.worldId||"mundo_01_cordillera";
  const jurassic=worldId==="mundo_02_valle_jurasico";scene.clearColor=jurassic?new BABYLON.Color4(.42,.66,.61,1):new BABYLON.Color4(.48,.68,.84,1);scene.fogMode=BABYLON.Scene.FOGMODE_EXP2;scene.fogColor=jurassic?new BABYLON.Color3(.42,.66,.61):new BABYLON.Color3(.48,.68,.84);scene.fogDensity=.00065;
  const response=await fetch("./assets/tracks/"+worldId+".json");
  if(!response.ok)throw new Error("No se pudo cargar la ruta "+worldId+": "+response.status);
  const route=await response.json();
  if(route.closed!==false||!Array.isArray(route.centerline)||route.centerline.length<50||!Array.isArray(route.flightGaps)||route.flightGaps.length!==t.jumpCount)throw new Error("El JSON "+worldId+" no cumple el contrato de pista abierta y número esperado de saltos.");
  t._route=route.centerline.map(p=>new BABYLON.Vector3(p.x,p.y,p.z));t._routeCum=[0];
  for(let i=1;i<t._route.length;i++)t._routeCum.push(t._routeCum[i-1]+BABYLON.Vector3.Distance(t._route[i-1],t._route[i]));
  const routeLength=t._routeCum[t._routeCum.length-1];if(!(routeLength>100))throw new Error("Longitud de recorrido inválida: "+routeLength);
  t._routeScale=3.2;t.length=routeLength*t._routeScale;const routeDistanceAt=f=>{const q=clamp(f,0,1)*(t._route.length-1),i=Math.min(t._route.length-2,Math.floor(q)),u=q-i;return (t._routeCum[i]+(t._routeCum[i+1]-t._routeCum[i])*u )*t._routeScale;};t._gapRanges=route.flightGaps.map(g=>({start:routeDistanceAt(g.start),end:routeDistanceAt(g.end)}));
  const imported=await BABYLON.SceneLoader.ImportMeshAsync("", "./assets/models/raw/", worldId+".glb", scene);
  for(const mesh of imported.meshes){if(!mesh.parent)mesh.parent=trackRoot;mesh.isPickable=false;mesh.checkCollisions=false;mesh.receiveShadows=true;}
  pickups=[];obstacles=[];
  for(let s=90,k=0;s<t.length-70;s+=105,k++){
    const x=Math.sin(k*1.7)*4,p=point(s,x,1.8),coin=BABYLON.MeshBuilder.CreateTorus("downhillCoin",{diameter:1.45,thickness:.22,tessellation:12},scene);
    coin.position.copyFrom(p);coin.material=basic("downhillCoinGold",0xffc928);coin.parent=trackRoot;pickups.push({mesh:coin,s,x,type:"coin",active:true,value:10});
    if(k%2===1){const bx=-Math.sign(x||1)*5,bp=point(s+22,bx,1.6),box=BABYLON.MeshBuilder.CreateBox("downhillItemBox",{size:1.9},scene);box.position.copyFrom(bp);box.material=boxMat();box.parent=trackRoot;pickups.push({mesh:box,s:s+22,x:bx,type:"itemBox",active:true});}
  }
  return;
}
scene.clearColor=`
);

replaceExactly(
  "function startRace(){if(!engine||!scene)return;startMusic();makeTrack();clearRacers();raceLaps=trackData.kind==='skill'||trackData.kind==='boss'||mode==='time'?1:mode==='training'?2:mode==='battle'?battleSettings.laps:3;",
  "async function startRace(){if(!engine||!scene)return;startMusic();await makeTrack();clearRacers();raceLaps=trackData.downhill?1:trackData.kind==='skill'||trackData.kind==='boss'||mode==='time'?1:mode==='training'?2:mode==='battle'?battleSettings.laps:3;"
);

replaceExactly(
  "TRACKS.forEach((t,i)=>{t.name=PRE[i][0];t.desc=PRE[i][1];t.sky=SKYP[i]});",
  PRE[10]=["Cordillera Austral","Descenso abierto de montaña con curvas peraltadas, túnel de hielo, laguna glaciar y tres saltos reales."];PRE[0]=["Valle Jurásico","Descenso prehistórico abierto con curvas cerradas, peraltes, cuatro saltos, helechos gigantes, cícadas, braquiosaurios y volcán."];TRACKS.forEach((t,i)=>{t.name=PRE[i][0];t.desc=PRE[i][1];t.sky=SKYP[i]});TRACKS[10].downhill=true;TRACKS[10].worldId="mundo_01_cordillera";TRACKS[10].jumpCount=3;TRACKS[10].length=1800;TRACKS[10].theme="ice";TRACKS[0].downhill=true;TRACKS[0].worldId="mundo_02_valle_jurasico";TRACKS[0].jumpCount=4;TRACKS[0].length=2200;TRACKS[0].theme="forest";"
);

replaceExactly(
  "j:r.height<.02&&r.speed>23&&Math.sin(r.s*.04+r.index)>0.97",
  "j:trackData.downhill?(r.height<.02&&trackData._gapRanges?.some(g=>r.s>=g.start-72&&r.s<g.start-2)):(r.height<.02&&r.speed>23&&Math.sin(r.s*.04+r.index)>0.97)"
);

replaceExactly(
  "if(grounded){if(input.j){",
  "if(trackData.downhill){const gap=trackData._gapRanges?.find(g=>r.s>=g.start&&r.s<=g.end);if(gap&&!r.air&&!r._gapFall&&(!input.j&&!r.jumpHeld||r.s>=gap.end)){r._gapFall=true;r._fallGapStart=gap.start;r.vy=-.8;}if(r._gapFall){r.vy-=33*dt;r.height+=r.vy*dt;if(r.height<-18){r._gapFall=false;r.height=0;r.vy=0;r.air=0;r.s=Math.max(0,r._fallGapStart-72);r.x=0;r.vx=0;r.speed=Math.max(18,r.speed*.55);r.jumpHeld=false;r.jumpCharge=0;if(!r.ai)say('¡CAÍSTE! Vuelve a intentar el salto');}}}if(grounded&&!r._gapFall){if(input.j){"
);

replaceExactly(
  "r.s=Math.min(trackData.length+2,r.s+r.speed*dt);",
  "r.s=trackData.downhill?Math.min(trackData.length,r.s+r.speed*dt):Math.min(trackData.length+2,r.s+r.speed*dt);"
);

replaceExactly(
  "if(r.s>=trackData.length){r.lap++;if(r.lap>=raceLaps){r.finish=++finishCount;r.s=trackData.length}else{r.s-=trackData.length;r.speed=Math.max(22,r.speed*.985);r.invincible=.3;r.shortcutLap=-1;r.houseRoute=false;if(!r.ai)say('VUELTA '+(r.lap+1)+' / '+raceLaps)}}",
  "if(trackData.downhill){if(r.s>=trackData.length&&!r.finish){r.s=trackData.length;r.finish=++finishCount;}}else if(r.s>=trackData.length){r.lap++;if(r.lap>=raceLaps){r.finish=++finishCount;r.s=trackData.length}else{r.s-=trackData.length;r.speed=Math.max(22,r.speed*.985);r.invincible=.3;r.shortcutLap=-1;r.houseRoute=false;if(!r.ai)say('VUELTA '+(r.lap+1)+' / '+raceLaps)}}"
);

replaceExactly(
  ":'VUELTA '+Math.min(raceLaps,p.lap+1)+'/'+raceLaps;",
  ":trackData.downhill?'DESCENSO':'VUELTA '+Math.min(raceLaps,p.lap+1)+'/'+raceLaps;"
);


writeFileSync(file, html, "utf8");
console.log("Mundos Blender integrados en la copia de juego: rutas abiertas, GLB y física de salto/caída.");
