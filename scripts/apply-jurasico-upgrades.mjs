import fs from 'node:fs';
const htmlPath='Snowboard_Kids_2_Babylon_WebGL2_OFFLINE (2)(1).html';
const html=fs.readFileSync(htmlPath,'utf8');
const css=fs.readFileSync('art/jurasico-enhancements.css','utf8');
const js=fs.readFileSync('art/jurasico-progression.js','utf8');
const styleMarker='/* JURASICO_VISUAL_UPGRADES */';
const codeMarker='// ===== Progresión, contratos diarios, combos y Fiebre Jurásica =====';
let out=html;
if(!out.includes(styleMarker)){
  const head='</head>';
  if(!out.includes(head)) throw new Error('No se encontró </head>');
  out=out.replace(head,'<style>'+styleMarker+'\n'+css+'</style>\n'+head);
}
if(!out.includes(codeMarker)){
  const anchor='// Arranque con WebGL 2 explícito y comprobación de capacidades';
  if(!out.includes(anchor)) throw new Error('No se encontró el punto de integración JavaScript');
  out=out.replace(anchor,js+'\n'+anchor);
}
for(const token of ['careerMenu','FIEBRE JURÁSICA','Contratos de hoy','Estrellas por pista','JURASICO_VISUAL_UPGRADES']){
  if(!out.includes(token)) throw new Error('Falta validación de mejora: '+token);
}
fs.writeFileSync(htmlPath,out);
console.log('JURASICO_UPGRADES_APPLIED',out.length);
