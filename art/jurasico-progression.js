// ===== Progresión, contratos diarios, combos y Fiebre Jurásica =====
save.upgrades=Object.assign({speed:0,boost:0},save.upgrades||{});
const C=save.career=Object.assign({xp:0,stars:{},flow:0,daily:null},save.career||{});
C.stars=C.stars||{};C.flow=C.flow||0;
const level=()=>1+Math.floor(Math.sqrt(C.xp/120)),xpFor=l=>(l-1)*(l-1)*120;
const DAILY=[['Aterriza 8 trucos','trick',8],['Esquiva 10 obstáculos por poco','near',10],['Logra 6 derrapes turbo','drift',6]];
function daily(){const d=new Date().toLocaleDateString('sv');if(!C.daily||C.daily.d!==d)C.daily={d,p:{trick:0,near:0,drift:0},done:{}};return C.daily}
let dailyWon=[],run={combo:0,fever:false};
function track(k){const d=daily();d.p[k]=(d.p[k]||0)+1;DAILY.forEach(([n,id,g])=>{if(id===k&&d.p[k]>=g&&!d.done[k]){d.done[k]=1;save.coins+=150;C.xp+=100;dailyWon.push(n);say('CONTRATO CUMPLIDO +150 G')}});persist()}
const bar=document.createElement('div');bar.style.cssText='position:absolute;left:50%;transform:translateX(-50%);bottom:calc(100px + env(safe-area-inset-bottom));width:min(240px,60vw);text-align:center;font-size:13px';
bar.innerHTML='<div id="flowTxt">Flujo</div><div style="height:10px;background:#071b34c9;border:1px solid #fff8;border-radius:9px;overflow:hidden"><i id="flowFill" style="display:block;height:100%;width:0"></i></div>';$('hud').appendChild(bar);
const _update=updateRider;
updateRider=function(r,dt){
 if(r.ai||r.finish)return _update(r,dt);
 const f=r.fx||(r.fx={flow:0,combo:0,timer:0,drift:0,fever:0,best:0});
 const s0=r.s,sc=r.score,st=r.stun,ground=r.height<=.02,steer=playerInput(r.index).x;
 const gain=v=>{if(f.fever<=0)f.flow=Math.min(100,f.flow+v*(1+C.flow*.1))};
 if(ground&&Math.abs(steer)>.6&&r.speed>18&&(!f.dir||Math.sign(steer)===f.dir)){f.dir=Math.sign(steer);f.drift+=dt}
 else{if(f.drift>.7&&r.stun<=0){const big=f.drift>1.4;r.boost=Math.max(r.boost,big?1.2:.6);gain(big?18:10);say(big?'¡SUPER DERRAPE!':'¡DERRAPE!',800);playSound(big?700:520,.12,'sawtooth',.03);track('drift')}f.drift=0;f.dir=0}
 _update(r,dt);
 f.timer-=dt;if(f.timer<=0)f.combo=0;
 if(r.stun>st+.05){f.combo=0;f.flow*=.5;f.drift=0}
 else{
  const got=r.score-sc;
  if(got>0){f.combo++;f.timer=9;f.best=Math.max(f.best,f.combo);const extra=Math.floor(got*Math.min(f.combo-1,4)*.25);r.score+=extra;gain(20+f.combo*4);track('trick');if(f.combo>1)say('COMBO ×'+f.combo+'  +'+(got+extra))}
  for(const o of obstacles){const dx=Math.abs(o.x-r.x);if(o.type!=='ramp'&&s0<o.s&&r.s>=o.s&&r.height<.8&&dx>=o.width&&dx<o.width+2.2){gain(12);track('near');say('¡POR POCO!',600)}}
 }
 if(f.flow>=100){f.fever=5;f.flow=0;say('¡FIEBRE JURÁSICA!');playSound(980,.25,'triangle')}
 if(f.fever>0){f.fever-=dt;r.boost=Math.max(r.boost,.15);r.invincible=Math.max(r.invincible,.15);if(r.index===0)run.fever=true}
 if(r.index===0){run.combo=Math.max(run.combo,f.best);const v=f.fever>0?f.fever*20:f.flow;$('flowFill').style.width=v+'%';$('flowFill').style.background=f.fever>0?'#ff5a36':'#ffd34e';$('flowTxt').textContent=f.fever>0?'¡Fiebre!':f.combo>1?'Flujo, combo ×'+f.combo:'Flujo'}
};
const _start=startRace;
startRace=function(){run={combo:0,fever:false};dailyWon=[];_start()};
const stars=n=>'★'.repeat(n)+'☆'.repeat(3-n);
const _finish=finishRace;
finishRace=function(){
 _finish();
 if(mode==='battle'||mode==='training')return;
 const p=racers[0],first=!!p.finish&&racers.every(o=>o===p||!o.finish||o.finish>p.finish),place=1+racers.filter(o=>o!==p&&(o.finish||99)<(p.finish||99)).length;
 const k=trackData.kind,ok=k==='skill'?(trackData.skill==='speed'?!!p.finish&&elapsed<58:trackData.skill==='shoot'?p.deliveries>=24:p.score>=180):k==='boss'?(trackData.boss==='snowman'?bossHits>=10:first):!!p.finish&&place<=3;
 const n=ok?1+(run.combo>=3)+(run.fever?1:0):0,old=C.stars[trackIndex]||0,before=level();
 C.stars[trackIndex]=Math.max(old,n);
 const xp=(p.finish?60:20)+(ok?60:0)+run.combo*10+Math.max(0,n-old)*80;C.xp+=xp;
 let prize=Math.max(0,n-old)*75;for(let l=before+1;l<=level();l++)prize+=200;save.coins+=prize;persist();
 $('panel').insertAdjacentHTML('afterbegin','<div class="card" style="text-align:center;margin-bottom:12px"><strong style="font-size:34px;color:#ffd34e">'+stars(n)+'</strong><div>+'+xp+' XP, nivel '+level()+(level()>before?' (¡subiste!)':'')+(prize?', +'+prize+' G extra':'')+'</div><small>★ cumple el objetivo · ★★ añade combo ×3 · ★★★ añade Fiebre</small>'+dailyWon.map(x=>'<div>Contrato: '+x+'</div>').join('')+'</div>');
};
const UP=[['speed','Velocidad punta'],['boost','Duración del turbo de trucos'],['flow','Carga de flujo']];
const getUp=id=>id==='flow'?C.flow:save.upgrades[id]||0;
function careerMenu(){
 const l=level(),d=daily(),total=Object.values(C.stars).reduce((a,b)=>a+b,0);
 let html='<div class="logo" style="font-size:40px">Tu carrera</div><p class="sub">Nivel '+l+': '+(C.xp-xpFor(l))+' de '+(xpFor(l+1)-xpFor(l))+' XP. Estrellas: '+total+' de 45. Tienes '+save.coins+' G.</p>';
 html+='<h3>Contratos de hoy</h3><div class="grid">'+DAILY.map(([n,k,g])=>'<div class="card"><strong>'+n+'</strong><div>'+(d.done[k]?'Cumplido':Math.min(d.p[k]||0,g)+' de '+g)+'</div><small>150 G y 100 XP</small></div>').join('')+'</div>';
 html+='<h3>Mejoras</h3><div class="grid">'+UP.map(([id,n])=>{const v=getUp(id),c=200*(v+1);return '<div class="card"><strong>'+n+'</strong><div>Nivel '+v+' de 5</div><button class="action" data-up="'+id+'" '+(v>=5||save.coins<c?'disabled':'')+'>'+(v>=5?'Al máximo':'Mejorar, '+c+' G')+'</button></div>'}).join('')+'</div>';
 html+='<h3>Estrellas por pista</h3><div class="grid">'+TRACKS.map((t,i)=>'<div class="card"><small>'+t.name+'</small><div>'+stars(C.stars[i]||0)+'</div></div>').join('')+'</div><div class="row"><button class="action dark" id="back">Volver al menú</button></div>';
 showPanel(html);
 $('panel').querySelectorAll('[data-up]').forEach(b=>b.onclick=()=>{const id=b.dataset.up,v=getUp(id),c=200*(v+1);if(v>=5||save.coins<c)return;save.coins-=c;if(id==='flow')C.flow++;else save.upgrades[id]=v+1;persist();careerMenu()});
 $('back').onclick=()=>mainMenu();
}
const _menu=mainMenu;
mainMenu=function(){_menu();const c=$('panel').querySelector('.start-cta');if(c){const b=document.createElement('button');b.className='action';b.textContent='🏆 Carrera, nivel '+level();b.onclick=careerMenu;c.appendChild(b)}};
