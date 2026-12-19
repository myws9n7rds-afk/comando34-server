import os
from http.import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#000;color:#eaffef;font-family:Arial,sans-serif;padding:14px}
.wrap{max-width:560px;margin:auto;background:#021207;border:1px solid #123d1e;border-radius:22px;padding:16px}
.head{display:flex;gap:12px;align-items:center;border-bottom:1px solid #164d27;padding-bottom:14px}
canvas{width:112px;height:112px;flex:0 0 112px}
h1{margin:0;font-size:29px;line-height:1;white-space:nowrap}h2{margin:4px 0;color:#2ee66b;font-size:27px;white-space:nowrap}
.sub{color:#ffc400;font-weight:800;letter-spacing:3px}
.estado{margin:16px 0;border:2px solid #2ee66b;border-radius:14px;padding:14px;background:#052b12;font-weight:700;font-size:18px}
.row{display:flex;gap:12px}button{flex:1;border:0;border-radius:16px;padding:18px 8px;font-size:20px;font-weight:900;cursor:pointer}
#btn{background:#22e05e;color:#000}#btn.activo{background:#ff3b30;color:#fff}
#scan{background:#22e05e;color:#000}
.resumen{margin:14px 2px;color:#c8f7d4;font-weight:700;line-height:1.4}
.card{border:2px solid #ffc400;border-left:10px solid #ffc400;border-radius:18px;padding:16px;margin:14px 0;background:#052b12}
.top{display:flex;align-items:center;gap:10px;min-width:0}
.foto{width:54px;height:54px;flex:0 0 54px;border-radius:14px;object-fit:cover;background:#0a2e16;border:2px solid #2ee66b}
.nombre{font-size:21px;font-weight:900;line-height:1.15;overflow:hidden}
.ticker{font-size:15px;color:#7dff9e;font-weight:800}
.etiqueta{color:#ffc400;font-weight:900;font-size:13px}
.score{margin-left:auto;flex:0 0 auto;font-size:28px;font-weight:900}
.bars{display:flex;gap:6px;margin:14px 0}.bar{height:14px;flex:1;border-radius:8px;background:#173d24}.bar.on{background:#ffc400}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:17px}
.chips{margin-top:12px;display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid #2ee66b;color:#7dff9e;border-radius:999px;padding:6px 10px;font-weight:800;font-size:14px}
.chip.malo{border-color:#ff3b30;color:#ff8a80}
.chip.tema{border-color:#ffc400;color:#ffd94d}
.nota{margin-top:12px;color:#c8f7d4;line-height:1.35}
.contract{margin-top:12px;background:#000;border:1px solid #315c3d;border-radius:12px;padding:12px;word-break:break-all;font-family:monospace}
.copy{width:100%;margin-top:12px;background:#22e05e;color:#000}
.vacio{color:#c8f7d4;padding:18px 4px;font-weight:700}
</style></head><body><div class="wrap">
<div class="head"><canvas id="radar" width="224" height="224"></canvas>
<div><h1>COMANDO 34</h1><h2>V1.9.2 SOMBRA</h2><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="estado" id="estado">Radar detenido. Toca ACTIVAR RADAR.</div>
<div class="row"><button id="btn" onclick="alternar()">ACTIVAR RADAR</button>
<button id="scan" onclick="escanear()">ESCANEAR<br>AHORA</button></div>
<div class="resumen" id="resumen">Nacidos 0 · Verdes 0 · Observación 0 · Descartados 0</div>
<div id="lista"><div class="vacio">Sin nacimientos en observación todavía.</div></div>
</div>
<script>
let ws=null,activo=false,total=0,obs=0,desc=0,angulo=0,tokens=[],blips=[],
vistos={},devs={},palabras={},solUsd=0,ultimoMotivo='',ultimoDato=0,
descPump=0,descMc=0,ultimoPintar=0;
const btn=document.getElementById('btn'),estado=document.getElementById('estado'),
resumen=document.getElementById('resumen'),lista=document.getElementById('lista'),
cv=document.getElementById('radar'),ctx=cv.getContext('2d');
const TEMAS=[
 ['IA',['AI','AGENT','GPT','BOT','NEURAL','ROBOT']],
 ['POLÍTICA',[' 【entity-TRUMP¦canonical_name=TRUMP】','MAGA',' 【entity-BIDEN¦canonical_name=BIDEN】',' 【entity-MILEI¦canonical_name=MILEI】','PRESIDENT','ELECTION']],
 [' 【entity-ELON¦canonical_name=Elon Musk】/X',[' 【entity-ELON¦canonical_name=Elon Musk】',' 【entity-MUSK¦canonical_name=Elon Musk】',' 【entity-TESLA¦canonical_name=TESLA】',' 【entity-SPACEX¦canonical_name=SPACEX】','GROK']],
 ['GATO',['CAT','GATO','MEOW','KITTY','NEKO']],
 ['PERRO',['DOG','PERRO','SHIB','DOGE','PUPPY','BONK']],
 ['RANA',['PEPE','FROG','RANA','TOAD']],
 ['NAVIDAD',['SANTA','XMAS','CHRISTMAS','NAVIDAD','GRINCH']],
 ['DEPORTE',['CRICKET','FOOTBALL','SOCCER',' 【entity-NBA¦canonical_name=NBA】',' 【entity-NFL¦canonical_name=NFL】','GOAL','TOP']],
 ['DINERO',['MOON','RICH','MILLION','GOLD','MONEY','PUMP']],
 ['MEME',['WOJAK','CHAD','BASED','SIGMA','GIGACHAD']]
];
function precioSol(){
 fetch('https://api.binance.com/api/v3/ticker/price?symbol=SOLUSDT')
 .then(r=>r.json()).then(d=>{solUsd=Number(d.price||solUsd)}).catch(()=>{});
}
precioSol();setInterval(precioSol,30000);
function ipfs(u){
 if(!u)return '';
 u=String(u);
 if(u.indexOf('ipfs://')===0)return 'https://ipfs.io/ipfs/'+u.slice(7);
 return u;
}
function socialChips(s){
 let c='';
 if(s.twitter)c+='<span class="chip">CON X</span>';
 else c+='<span class="chip malo">SIN X</span>';
 if(s.website)c+='<span class="chip">CON WEB</span>';
 if(s.telegram)c+='<span class="chip">CON TELEGRAM</span>';
 return c;
}
function cargarMeta(t,uri){
 if(!uri)return;
 fetch(ipfs(uri)).then(r=>r.json()).then(function(m){
  if(!m)return;
  if(m.image)t.imagen=ipfs(m.image);
  t.social=socialChips(m);
  pintarSuave();
 }).catch(()=>{});
}
function seguirDex(t){
 if(Date.now()-t.nacio>180000)return;
 fetch('https://api.dexscreener.com/latest/dex/tokens/'+t.mint)
 .then(r=>r.json()).then(function(d){
  const pares=(d&&d.pairs)||[];
  if(!pares.length)return;
  const p=pares[0];
  if(p.txns&&p.txns.m5){
   t.compras=Number(p.txns.m5.buys||0);
   t.tx=t.compras+Number(p.txns.m5.sells||0);
  }
  if(p.volume)t.volumen=Number(p.volume.m5||t.volumen);
  const mc=Number(p.marketCap||p.fdv||0);
  if(mc)t.mcUsd=mc;
  if(p.info){
   if(p.info.imageUrl&&!t.imagen)t.imagen=p.info.imageUrl;
   if(p.info.socials&&!t.social){
    const s={};
    p.info.socials.forEach(function(x){s[x.type]=x.url});
    if(p.info.websites&&p.info.websites.length)s.website=p.info.websites[0].url;
    t.social=socialChips(s);
   }
  }
  pintarSuave();
 }).catch(()=>{});
}
setInterval(function(){
 if(!activo)return;
 tokens.forEach(seguirDex);
},4000);
setInterval(function(){
 document.querySelectorAll('.edad').forEach(function(el){
  const s=Math.floor((Date.now()-Number(el.dataset.nacio))/1000);
  el.textContent=s<=15?s+'s':'vencida '+s+'s';
 });
 if(activo){
  const hace=ultimoDato?Math.floor((Date.now()-ultimoDato)/1000):0;
  if(ultimoDato&&hace>30)
   estado.textContent='🔴 KILL SWITCH: fuente callada hace '+hace+'s · '+new Date().toLocaleTimeString();
  else
   estado.textContent='🟢 EN VIVO '+new Date().toLocaleTimeString()+
   (ultimoDato?' · último nacimiento hace '+hace+'s':' · conectando…');
 }
 resumenPintar();
},1000);
function esc(t){return String(t).replace(/[&<>"']/g,function(c){
 return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function pintarRadar(){
 const c=112;ctx.clearRect(0,0,224,224);
 const g=ctx.createRadialGradient(c,c,8,c,c,108);
 g.addColorStop(0,'#0a4d22');g.addColorStop(.55,'#043314');g.addColorStop(1,'#010d05');
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(c,c,108,0,6.283);ctx.fill();
 if(activo){
  angulo+=0.045;
  for(let i=0;i<40;i++){
   ctx.fillStyle='rgba(46,230,107,'+(0.55*Math.pow(1-i/40,1.6))+')';
   ctx.beginPath();ctx.moveTo(c,c);
   ctx.arc(c,c,104,angulo-(i+1)*0.04,angulo-i*0.04);ctx.closePath();ctx.fill();
  }
 }
 ctx.strokeStyle='#2ee66b';ctx.lineWidth=4;ctx.shadowColor='#2ee66b';ctx.shadowBlur=18;
 [34,68,104].forEach(r=>{ctx.beginPath();ctx.arc(c,c,r,0,6.283);ctx.stroke()});
 ctx.shadowBlur=0;ctx.strokeStyle='rgba(125,255,158,.75)';ctx.lineWidth=2;
 ctx.beginPath();ctx.moveTo(c,8);ctx.lineTo(c,216);ctx.moveTo(8,c);ctx.lineTo(216,c);ctx.stroke();
 if(activo){
  ctx.strokeStyle='#eaffef';ctx.lineWidth=6;ctx.lineCap='round';
  ctx.shadowColor='#2ee66b';ctx.shadowBlur=24;
  ctx.beginPath();ctx.moveTo(c,c);
  ctx.lineTo(c+104*Math.cos(angulo),c+104*Math.sin(angulo));ctx.stroke();ctx.shadowBlur=0;
 }
 blips.forEach(b=>{
  const x=c+b.r*Math.cos(b.a),y=c+b.r*Math.sin(b.a);
  let dif=(angulo-b.a)%6.283;if(dif<0)dif+=6.283;
  ctx.globalAlpha=activo?Math.max(.45,1-dif/6.283):.9;
  ctx.strokeStyle=b.color;ctx.lineWidth=3;ctx.shadowColor=b.color;ctx.shadowBlur=20;
  ctx.beginPath();ctx.arc(x,y,b.s+6,0,6.283);ctx.stroke();
  ctx.fillStyle=b.color;
  ctx.beginPath();ctx.arc(x,y,b.s,0,6.283);ctx.fill();
  ctx.shadowBlur=0;ctx.globalAlpha=1;
 });
 ctx.fillStyle='#eaffef';ctx.shadowColor='#2ee66b';ctx.shadowBlur=20;
 ctx.beginPath();ctx.arc(c,c,7,0,6.283);ctx.fill();ctx.shadowBlur=0;
 requestAnimationFrame(pintarRadar);
}
pintarRadar();
function resumenPintar(){
 resumen.innerHTML='Nacidos '+total+' · Verdes 0 · Observación '+obs+
 ' · Descartados '+desc+'<br>'+new Date().toLocaleTimeString()+
 (solUsd?' · SOL $'+solUsd.toFixed(2):'')+
 '<br>Descartes: no-pump '+descPump+' · MC fuera '+descMc+
 (ultimoMotivo?' · Último: '+esc(ultimoMotivo):'');
}
function notaDe(t){
 let n=2;
 if(t.compras>=6)n++;
 if(t.tx>=15)n++;
 if(t.volumen>=300)n++;
 return n;
}
function pintar(){
 if(!tokens.length){lista.innerHTML='<div class="vacio">Escuchando nacimientos Pump.fun…</div>';return}
 lista.innerHTML=tokens.map(function(t){
  const nota=notaDe(t);
  let bars='',on=Math.round(nota/10*4);
  for(let i=0;i<4;i++)bars+='<div class="bar '+(i<on?'on':'')+'"></div>';
  const edad=Math.floor((Date.now()-t.nacio)/1000);
  const chips=t.chips+(t.social||'');
  return '<div class="card"><div class="top">'+
  (t.imagen?'<img class="foto" src="'+esc(t.imagen)+'" alt="">':'<div class="foto"></div>')+
  '<div class="nombre">'+esc(t.nombre)+'<div class="ticker">'+esc(t.symbol)+
  ' · <span class="etiqueta">OBSERVACIÓN</span></div></div>'+
  '<div class="score">'+nota+'<small>/10</small></div></div>'+
  '<div class="bars">'+bars+'</div><div class="grid">'+
  '<div>MC <b>$'+(t.mcUsd/1000).toFixed(2)+'K</b></div>'+
  '<div>Edad <b class="edad" data-nacio="'+t.nacio+'">'+(edad<=15?edad+'s':'vencida '+edad+'s')+'</b></div>'+
  '<div>Compra inicial <b>'+t.buy+'</b></div><div>TX <b>'+t.tx+'</b></div>'+
  '<div>Compras <b>'+t.compras+'</b></div><div>Volumen <b>$'+t.volumen.toFixed(0)+'</b></div></div>'+
  (chips?'<div class="chips">'+chips+'</div>':'')+
  '<div class="nota">Dato faltante: titulares, top, sniper, bundle, % dev, TOFFEE/SEO. Dato faltante = 0.</div>'+
  '<div class="contract">'+esc(t.mint)+'</div>'+
  '<button class="copy" onclick="copiar(\''+t.mint+'\',this)">COPIAR CONTRATO</button></div>';
 }).join('');
}
function pintarSuave(){
 const ahora=Date.now();
 if(ahora-ultimoPintar>1000){ultimoPintar=ahora;pintar()}
}
function copiar(txt,el){
 if(navigator.clipboard)navigator.clipboard.writeText(txt);
 el.textContent='CONTRATO COPIADO';setTimeout(()=>el.textContent='COPIAR CONTRATO',1500);
}
function lecturaPrincipio(d){
 let chips='';
 const dev=d.traderPublicKey||'';
 if(dev){devs[dev]=(devs[dev]||0)+1;
  if(devs[dev]>=3)chips+='<span class="chip malo">DEV REPETIDO x'+devs[dev]+'</span>';
  else if(devs[dev]===2)chips+='<span class="chip">DEV 2ª VEZ</span>';
  else chips+='<span class="chip">DEV NUEVO</span>';}
 const texto=((d.name||'')+' '+(d.symbol||'')).toUpperCase();
 TEMAS.forEach(function(par){
  if(par[1].some(function(k){return texto.indexOf(k)>=0}))
   chips+='<span class="chip tema">TEMA: '+par[0]+'</span>';
 });
 let caliente='';
 texto.split(/[^A-Z0-9]+/).forEach(function(p){
  if(p.length>=3){palabras[p]=(palabras[p]||0)+1;
   if(palabras[p]>=3)caliente=p+' x'+palabras[p];}
 });
 if(caliente)chips+='<span class="chip">PALABRA DE MODA: '+esc(caliente)+'</span>';
 return chips;
}
function conectar(){
 ws=new WebSocket('wss://pumpportal.fun/api/data');
 ws.onopen=function(){
  ws.send(JSON.stringify({method:'subscribeNewToken'}));
  ultimoDato=Date.now();
 };
 ws.onmessage=function(ev){
  try{
   const d=JSON.parse(ev.data),mint=d.mint||'';
   if(!mint||d.txType==='buy'||d.txType==='sell')return;
   if(vistos[mint])return;vistos[mint]=1;total++;ultimoDato=Date.now();
   let h=0;for(let i=0;i<mint.length;i++)h=(h*31+mint.charCodeAt(i))%1000;
   const chips=lecturaPrincipio(d);
   if(!mint.endsWith('pump')){
    desc++;descPump++;ultimoMotivo='contrato no termina en pump';
    blips.push({a:h/1000*6.283,r:28+(h%70),s:6,color:'#ff8a00'});
    blips=blips.slice(-60);resumenPintar();return;
   }
   const mcSol=Number(d.marketCapSol||0),mcUsd=solUsd?mcSol*solUsd:0;
   if(!solUsd||mcUsd<1200||mcUsd>15000){
    desc++;descMc++;
    ultimoMotivo=!solUsd?'sin precio SOL en vivo':'MC $'+(mcUsd/1000).toFixed(2)+'K fuera de $1.2K-$15K';
    blips.push({a:h/1000*6.283,r:28+(h%70),s:7,color:'#ff3b30'});
    blips=blips.slice(-60);resumenPintar();return;
   }
   obs++;
   const t={nombre:d.name||'Sin nombre',
    symbol:(d.symbol||'SIN TICKER').toUpperCase(),
    mcUsd:mcUsd,buy:'$'+(Number(d.solAmount||0)*solUsd).toFixed(0),
    mint:mint,nacio:Date.now(),chips:chips,social:'',imagen:'',
    tx:0,volumen:0,compras:0};
   tokens.unshift(t);tokens=tokens.slice(0,10);
   cargarMeta(t,d.uri);
   setTimeout(function(){seguirDex(t)},3000);
   blips.push({a:h/1000*6.283,r:28+(h%70),s:9,color:'#ffc400'});
   blips=blips.slice(-60);
   if(navigator.vibrate)navigator.vibrate(80);
   pintar();resumenPintar();
  }catch(e){}
 };
 ws.onerror=function(){try{ws.close()}catch(e){}};
 ws.onclose=function(){
  ws=null;
  if(activo)setTimeout(function(){if(activo&&!ws)conectar()},2000);
 };
}
function activar(){
 if(activo)return;activo=true;ultimoDato=0;
 btn.classList.add('activo');btn.textContent='DESACTIVAR';
 pintar();resumenPintar();conectar();
}
function detener(){
 activo=false;const s=ws;ws=null;
 btn.classList.remove('activo');btn.textContent='ACTIVAR RADAR';
 estado.textContent='Radar detenido. Toca ACTIVAR RADAR.';
 if(s)s.close();
}
function alternar(){if(activo)detener();else activar()}
function escanear(){
 precioSol();
 if(!activo){activar();return}
 if(!ws)conectar();
 tokens.forEach(seguirDex);
 resumenPintar();
}
resumenPintar();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever() import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#000;color:#eaffef;font-family:Arial,sans-serif;padding:14px}
.wrap{max-width:560px;margin:auto;background:#021207;border:1px solid #123d1e;border-radius:22px;padding:16px}
.head{display:flex;gap:12px;align-items:center;border-bottom:1px solid #164d27;padding-bottom:14px}
canvas{width:112px;height:112px;flex:0 0 112px}
h1{margin:0;font-size:29px;line-height:1;white-space:nowrap}h2{margin:4px 0;color:#2ee66b;font-size:27px;white-space:nowrap}
.sub{color:#ffc400;font-weight:800;letter-spacing:3px}
.estado{margin:16px 0;border:2px solid #2ee66b;border-radius:14px;padding:14px;background:#052b12;font-weight:700;font-size:18px}
.row{display:flex;gap:12px}button{flex:1;border:0;border-radius:16px;padding:18px 8px;font-size:20px;font-weight:900;cursor:pointer}
#btn{background:#22e05e;color:#000}#btn.activo{background:#ff3b30;color:#fff}
#scan{background:#22e05e;color:#000}
.resumen{margin:14px 2px;color:#c8f7d4;font-weight:700;line-height:1.4}
.card{border:2px solid #ffc400;border-left:10px solid #ffc400;border-radius:18px;padding:16px;margin:14px 0;background:#052b12}
.top{display:flex;align-items:center;gap:10px;min-width:0}
.foto{width:54px;height:54px;flex:0 0 54px;border-radius:14px;object-fit:cover;background:#0a2e16;border:2px solid #2ee66b}
.nombre{font-size:21px;font-weight:900;line-height:1.15;overflow:hidden}
.ticker{font-size:15px;color:#7dff9e;font-weight:800}
.etiqueta{color:#ffc400;font-weight:900;font-size:13px}
.score{margin-left:auto;flex:0 0 auto;font-size:28px;font-weight:900}
.bars{display:flex;gap:6px;margin:14px 0}.bar{height:14px;flex:1;border-radius:8px;background:#173d24}.bar.on{background:#ffc400}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:17px}
.chips{margin-top:12px;display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid #2ee66b;color:#7dff9e;border-radius:999px;padding:6px 10px;font-weight:800;font-size:14px}
.chip.malo{border-color:#ff3b30;color:#ff8a80}
.chip.tema{border-color:#ffc400;color:#ffd94d}
.nota{margin-top:12px;color:#c8f7d4;line-height:1.35}
.contract{margin-top:12px;background:#000;border:1px solid #315c3d;border-radius:12px;padding:12px;word-break:break-all;font-family:monospace}
.copy{width:100%;margin-top:12px;background:#22e05e;color:#000}
.vacio{color:#c8f7d4;padding:18px 4px;font-weight:700}
</style></head><body><div class="wrap">
<div class="head"><canvas id="radar" width="224" height="224"></canvas>
<div><h1>COMANDO 34</h1><h2>V1.9.1 SOMBRA</h2><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="estado" id="estado">Radar detenido. Toca ACTIVAR RADAR.</div>
<div class="row"><button id="btn" onclick="alternar()">ACTIVAR RADAR</button>
<button id="scan" onclick="escanear()">ESCANEAR<br>AHORA</button></div>
<div class="resumen" id="resumen">Nacidos 0 · Verdes 0 · Observación 0 · Descartados 0</div>
<div id="lista"><div class="vacio">Sin nacimientos en observación todavía.</div></div>
</div>
<script>
let ws=null,activo=false,total=0,obs=0,desc=0,angulo=0,tokens=[],blips=[],
vistos={},devs={},palabras={},solUsd=0,ultimoMotivo='',ultimoDato=0,
descPump=0,descMc=0,ultimoPintar=0;
const btn=document.getElementById('btn'),estado=document.getElementById('estado'),
resumen=document.getElementById('resumen'),lista=document.getElementById('lista'),
cv=document.getElementById('radar'),ctx=cv.getContext('2d');
const TEMAS=[
 ['IA',['AI','AGENT','GPT','BOT','NEURAL','ROBOT']],
 ['POLÍTICA',[' TRUMP','MAGA',' BIDEN',' MILEI','PRESIDENT','ELECTION']],
 [' ELON/X',[' ELON',' MUSK',' TESLA',' SPACEX','GROK']],
 ['GATO',['CAT','GATO','MEOW','KITTY','NEKO']],
 ['PERRO',['DOG','PERRO','SHIB','DOGE','PUPPY','BONK']],
 ['RANA',['PEPE','FROG','RANA','TOAD']],
 ['NAVIDAD',['SANTA','XMAS','CHRISTMAS','NAVIDAD','GRINCH']],
 ['DEPORTE',['CRICKET','FOOTBALL','SOCCER',' NBA',' NFL','GOAL','TOP']],
 ['DINERO',['MOON','RICH','MILLION','GOLD','MONEY','PUMP']],
 ['MEME',['WOJAK','CHAD','BASED','SIGMA','GIGACHAD']]
];
function precioSol(){
 fetch('https://api.binance.com/api/v3/ticker/price?symbol=SOLUSDT')
 .then(r=>r.json()).then(d=>{solUsd=Number(d.price||solUsd)}).catch(()=>{});
}
precioSol();setInterval(precioSol,30000);
setInterval(function(){
 document.querySelectorAll('.edad').forEach(function(el){
  const s=Math.floor((Date.now()-Number(el.dataset.nacio))/1000);
  el.textContent=s<=15?s+'s':'vencida '+s+'s';
 });
 if(activo){
  const hace=ultimoDato?Math.floor((Date.now()-ultimoDato)/1000):0;
  if(ultimoDato&&hace>30)
   estado.textContent='🔴 KILL SWITCH: fuente callada hace '+hace+'s · '+new Date().toLocaleTimeString();
  else
   estado.textContent='🟢 EN VIVO '+new Date().toLocaleTimeString()+
   (ultimoDato?' · último nacimiento hace '+hace+'s':' · conectando…');
 }
 resumenPintar();
},1000);
function esc(t){return String(t).replace(/[&<>"']/g,function(c){
 return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]})}
function pintarRadar(){
 const c=112;ctx.clearRect(0,0,224,224);
 const g=ctx.createRadialGradient(c,c,8,c,c,108);
 g.addColorStop(0,'#0a4d22');g.addColorStop(.55,'#043314');g.addColorStop(1,'#010d05');
 ctx.fillStyle=g;ctx.beginPath();ctx.arc(c,c,108,0,6.283);ctx.fill();
 if(activo){
  angulo+=0.045;
  for(let i=0;i<40;i++){
   ctx.fillStyle='rgba(46,230,107,'+(0.55*Math.pow(1-i/40,1.6))+')';
   ctx.beginPath();ctx.moveTo(c,c);
   ctx.arc(c,c,104,angulo-(i+1)*0.04,angulo-i*0.04);ctx.closePath();ctx.fill();
  }
 }
 ctx.strokeStyle='#2ee66b';ctx.lineWidth=4;ctx.shadowColor='#2ee66b';ctx.shadowBlur=18;
 [34,68,104].forEach(r=>{ctx.beginPath();ctx.arc(c,c,r,0,6.283);ctx.stroke()});
 ctx.shadowBlur=0;ctx.strokeStyle='rgba(125,255,158,.75)';ctx.lineWidth=2;
 ctx.beginPath();ctx.moveTo(c,8);ctx.lineTo(c,216);ctx.moveTo(8,c);ctx.lineTo(216,c);ctx.stroke();
 if(activo){
  ctx.strokeStyle='#eaffef';ctx.lineWidth=6;ctx.lineCap='round';
  ctx.shadowColor='#2ee66b';ctx.shadowBlur=24;
  ctx.beginPath();ctx.moveTo(c,c);
  ctx.lineTo(c+104*Math.cos(angulo),c+104*Math.sin(angulo));ctx.stroke();ctx.shadowBlur=0;
 }
 blips.forEach(b=>{
  const x=c+b.r*Math.cos(b.a),y=c+b.r*Math.sin(b.a);
  let dif=(angulo-b.a)%6.283;if(dif<0)dif+=6.283;
  ctx.globalAlpha=activo?Math.max(.45,1-dif/6.283):.9;
  ctx.strokeStyle=b.color;ctx.lineWidth=3;ctx.shadowColor=b.color;ctx.shadowBlur=20;
  ctx.beginPath();ctx.arc(x,y,b.s+6,0,6.283);ctx.stroke();
  ctx.fillStyle=b.color;
  ctx.beginPath();ctx.arc(x,y,b.s,0,6.283);ctx.fill();
  ctx.shadowBlur=0;ctx.globalAlpha=1;
 });
 ctx.fillStyle='#eaffef';ctx.shadowColor='#2ee66b';ctx.shadowBlur=20;
 ctx.beginPath();ctx.arc(c,c,7,0,6.283);ctx.fill();ctx.shadowBlur=0;
 requestAnimationFrame(pintarRadar);
}
pintarRadar();
function resumenPintar(){
 resumen.innerHTML='Nacidos '+total+' · Verdes 0 · Observación '+obs+
 ' · Descartados '+desc+'<br>'+new Date().toLocaleTimeString()+
 (solUsd?' · SOL $'+solUsd.toFixed(2):'')+
 '<br>Descartes: no-pump '+descPump+' · MC fuera '+descMc+
 (ultimoMotivo?' · Último: '+esc(ultimoMotivo):'');
}
function notaDe(t){
 let n=2;
 if(t.compradores>=6)n++;
 if(t.tx>=15)n++;
 if(t.volumen>=300)n++;
 return n;
}
function pintar(){
 if(!tokens.length){lista.innerHTML='<div class="vacio">Escuchando nacimientos Pump.fun…</div>';return}
 lista.innerHTML=tokens.map(function(t){
  const nota=notaDe(t);
  let bars='',on=Math.round(nota/10*4);
  for(let i=0;i<4;i++)bars+='<div class="bar '+(i<on?'on':'')+'"></div>';
  const edad=Math.floor((Date.now()-t.nacio)/1000);
  return '<div class="card"><div class="top">'+
  (t.imagen?'<img class="foto" src="'+esc(t.imagen)+'" alt="">':'<div class="foto"></div>')+
  '<div class="nombre">'+esc(t.nombre)+'<div class="ticker">'+esc(t.symbol)+
  ' · <span class="etiqueta">OBSERVACIÓN</span></div></div>'+
  '<div class="score">'+nota+'<small>/10</small></div></div>'+
  '<div class="bars">'+bars+'</div><div class="grid">'+
  '<div>MC <b>$'+(t.mcUsd/1000).toFixed(2)+'K</b></div>'+
  '<div>Edad <b class="edad" data-nacio="'+t.nacio+'">'+(edad<=15?edad+'s':'vencida '+edad+'s')+'</b></div>'+
  '<div>Compra inicial <b>'+t.buy+'</b></div><div>TX <b>'+t.tx+'</b></div>'+
  '<div>Compradores <b>'+t.compradores+'</b></div><div>Volumen <b>$'+t.volumen.toFixed(0)+'</b></div></div>'+
  (t.chips?'<div class="chips">'+t.chips+'</div>':'')+
  '<div class="nota">Dato faltante: top, sniper, bundle, % dev, TOFFEE/SEO. Dato faltante = 0.</div>'+
  '<div class="contract">'+esc(t.mint)+'</div>'+
  '<button class="copy" onclick="copiar(\''+t.mint+'\',this)">COPIAR CONTRATO</button></div>';
 }).join('');
}
function pintarSuave(){
 const ahora=Date.now();
 if(ahora-ultimoPintar>1000){ultimoPintar=ahora;pintar()}
}
function copiar(txt,el){
 if(navigator.clipboard)navigator.clipboard.writeText(txt);
 el.textContent='CONTRATO COPIADO';setTimeout(()=>el.textContent='COPIAR CONTRATO',1500);
}
function lecturaPrincipio(d){
 let chips='';
 const dev=d.traderPublicKey||'';
 if(dev){devs[dev]=(devs[dev]||0)+1;
  if(devs[dev]>=3)chips+='<span class="chip malo">DEV REPETIDO x'+devs[dev]+'</span>';
  else if(devs[dev]===2)chips+='<span class="chip">DEV 2ª VEZ</span>';
  else chips+='<span class="chip">DEV NUEVO</span>';}
 const texto=((d.name||'')+' '+(d.symbol||'')).toUpperCase();
 TEMAS.forEach(function(par){
  if(par[1].some(function(k){return texto.indexOf(k)>=0}))
   chips+='<span class="chip tema">TEMA: '+par[0]+'</span>';
 });
 let caliente='';
 texto.split(/[^A-Z0-9]+/).forEach(function(p){
  if(p.length>=3){palabras[p]=(palabras[p]||0)+1;
   if(palabras[p]>=3)caliente=p+' x'+palabras[p];}
 });
 if(caliente)chips+='<span class="chip">PALABRA DE MODA: '+esc(caliente)+'</span>';
 if(d.twitter)chips+='<span class="chip">CON X</span>';
 else chips+='<span class="chip malo">SIN X</span>';
 if(d.website)chips+='<span class="chip">CON WEB</span>';
 if(d.telegram)chips+='<span class="chip">CON TELEGRAM</span>';
 return chips;
}
function cargarImagen(t,uri){
 if(!uri)return;
 fetch(uri).then(r=>r.json()).then(function(m){
  if(m&&m.image){t.imagen=m.image;pintarSuave()}
 }).catch(()=>{});
}
function conectar(){
 ws=new WebSocket('wss://pumpportal.fun/api/data');
 ws.onopen=function(){
  ws.send(JSON.stringify({method:'subscribeNewToken'}));
  const mints=tokens.map(t=>t.mint);
  if(mints.length)ws.send(JSON.stringify({method:'subscribeTokenTrade',keys:mints}));
  ultimoDato=Date.now();
 };
 ws.onmessage=function(ev){
  try{
   const d=JSON.parse(ev.data),mint=d.mint||'';
   if(!mint)return;
   if(d.txType==='buy'||d.txType==='sell'){
    const t=tokens.find(x=>x.mint===mint);
    if(!t)return;
    t.tx++;
    t.volumen+=Number(d.solAmount||0)*solUsd;
    if(d.txType==='buy'&&d.traderPublicKey&&!t.wallets[d.traderPublicKey]){
     t.wallets[d.traderPublicKey]=1;t.compradores++;
    }
    if(d.marketCapSol&&solUsd)t.mcUsd=Number(d.marketCapSol)*solUsd;
    pintarSuave();return;
   }
   if(vistos[mint])return;vistos[mint]=1;total++;ultimoDato=Date.now();
   let h=0;for(let i=0;i<mint.length;i++)h=(h*31+mint.charCodeAt(i))%1000;
   const chips=lecturaPrincipio(d);
   if(!mint.endsWith('pump')){
    desc++;descPump++;ultimoMotivo='contrato no termina en pump';
    blips.push({a:h/1000*6.283,r:28+(h%70),s:6,color:'#ff8a00'});
    blips=blips.slice(-60);resumenPintar();return;
   }
   const mcSol=Number(d.marketCapSol||0),mcUsd=solUsd?mcSol*solUsd:0;
   if(!solUsd||mcUsd<1200||mcUsd>15000){
    desc++;descMc++;
    ultimoMotivo=!solUsd?'sin precio SOL en vivo':'MC $'+(mcUsd/1000).toFixed(2)+'K fuera de $1.2K-$15K';
    blips.push({a:h/1000*6.283,r:28+(h%70),s:7,color:'#ff3b30'});
    blips=blips.slice(-60);resumenPintar();return;
   }
   obs++;
   const t={nombre:d.name||'Sin nombre',
    symbol:(d.symbol||'SIN TICKER').toUpperCase(),
    mcUsd:mcUsd,buy:'$'+(Number(d.solAmount||0)*solUsd).toFixed(0),
    mint:mint,nacio:Date.now(),chips:chips,imagen:'',
    tx:0,volumen:0,compradores:0,wallets:{}};
   tokens.unshift(t);tokens=tokens.slice(0,10);
   cargarImagen(t,d.uri);
   if(ws&&ws.readyState===1)
    ws.send(JSON.stringify({method:'subscribeTokenTrade',keys:[mint]}));
   blips.push({a:h/1000*6.283,r:28+(h%70),s:9,color:'#ffc400'});
   blips=blips.slice(-60);
   if(navigator.vibrate)navigator.vibrate(80);
   pintar();resumenPintar();
  }catch(e){}
 };
 ws.onerror=function(){try{ws.close()}catch(e){}};
 ws.onclose=function(){
  ws=null;
  if(activo)setTimeout(function(){if(activo&&!ws)conectar()},2000);
 };
}
function activar(){
 if(activo)return;activo=true;ultimoDato=0;
 btn.classList.add('activo');btn.textContent='DESACTIVAR';
 pintar();resumenPintar();conectar();
}
function detener(){
 activo=false;const s=ws;ws=null;
 btn.classList.remove('activo');btn.textContent='ACTIVAR RADAR';
 estado.textContent='Radar detenido. Toca ACTIVAR RADAR.';
 if(s)s.close();
}
function alternar(){if(activo)detener();else activar()}
function escanear(){
 precioSol();
 if(!activo){activar();return}
 if(!ws)conectar();
 resumenPintar();
}
resumenPintar();
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        body = PAGE.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def log_message(self, *a):
        pass

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "10000"))
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()