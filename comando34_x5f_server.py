import os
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
.top{display:flex;align-items:center;gap:9px;min-width:0}
.dot{width:22px;height:22px;flex:0 0 22px;border-radius:50%;background:#ffc400;box-shadow:0 0 16px #ffc400}
.ticker{font-size:26px;font-weight:900;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.etiqueta{color:#ffc400;font-weight:900;font-size:14px}
.score{margin-left:auto;flex:0 0 auto;font-size:28px;font-weight:900}
.bars{display:flex;gap:6px;margin:14px 0}.bar{height:14px;flex:1;border-radius:8px;background:#173d24}.bar.on{background:#ffc400}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:18px}
.chips{margin-top:12px;display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid #2ee66b;color:#7dff9e;border-radius:999px;padding:6px 10px;font-weight:800;font-size:14px}
.chip.malo{border-color:#ff3b30;color:#ff8a80}
.nota{margin-top:12px;color:#c8f7d4;line-height:1.35}
.contract{margin-top:12px;background:#000;border:1px solid #315c3d;border-radius:12px;padding:12px;word-break:break-all;font-family:monospace}
.copy{width:100%;margin-top:12px;background:#22e05e;color:#000}
.vacio{color:#c8f7d4;padding:18px 4px;font-weight:700}
</style></head><body><div class="wrap">
<div class="head"><canvas id="radar" width="224" height="224"></canvas>
<div><h1>COMANDO 34</h1><h2>V1.8 SOMBRA</h2><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="estado" id="estado">Radar detenido. Toca ACTIVAR RADAR.</div>
<div class="row"><button id="btn" onclick="alternar()">ACTIVAR RADAR</button>
<button id="scan" onclick="escanear()">ESCANEAR<br>AHORA</button></div>
<div class="resumen" id="resumen">Nacidos 0 · Verdes 0 · Observación 0 · Descartados 0</div>
<div id="lista"><div class="vacio">Sin nacimientos en observación todavía.</div></div>
</div>
<script>
let ws=null,activo=false,total=0,obs=0,desc=0,angulo=0,tokens=[],blips=[],
vistos={},devs={},palabras={},solUsd=0,ultimoMotivo='',ultimoDato=0,
descPump=0,descMc=0;
const btn=document.getElementById('btn'),estado=document.getElementById('estado'),
resumen=document.getElementById('resumen'),lista=document.getElementById('lista'),
cv=document.getElementById('radar'),ctx=cv.getContext('2d');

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
function pintar(){
 if(!tokens.length){lista.innerHTML='<div class="vacio">Escuchando nacimientos Pump.fun…</div>';return}
 lista.innerHTML=tokens.map(function(t){
  let bars='',on=Math.round(t.nota/10*4);
  for(let i=0;i<4;i++)bars+='<div class="bar '+(i<on?'on':'')+'"></div>';
  return '<div class="card"><div class="top"><div class="dot"></div>'+
  '<div class="ticker">'+esc(t.symbol)+'</div><div class="etiqueta">OBSERVACIÓN</div>'+
  '<div class="score">'+t.nota+'<small>/10</small></div></div>'+
  '<div class="bars">'+bars+'</div><div class="grid">'+
  '<div>MC <b>'+t.mc+'</b></div><div>Edad <b class="edad" data-nacio="'+t.nacio+'">0s</b></div>'+
  '<div>Compra inicial <b>'+t.buy+'</b></div><div>Red <b>Solana</b></div></div>'+
  (t.chips?'<div class="chips">'+t.chips+'</div>':'')+
  '<div class="nota">'+esc(t.motivo)+' Dato faltante: titulares, TX, volumen, top, sniper, bundle, % dev, TOFFEE/SEO. Dato faltante = 0.</div>'+
  '<div class="contract">'+esc(t.mint)+'</div>'+
  '<button class="copy" onclick="copiar(\''+t.mint+'\',this)">COPIAR CONTRATO</button></div>';
 }).join('');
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
function conectar(){
 ws=new WebSocket('wss://pumpportal.fun/api/data');
 ws.onopen=function(){
  ws.send(JSON.stringify({method:'subscribeNewToken'}));
  ultimoDato=Date.now();
 };
 ws.onmessage=function(ev){
  try{
   const d=JSON.parse(ev.data),mint=d.mint||'';
   if(!mint||vistos[mint])return;vistos[mint]=1;total++;ultimoDato=Date.now();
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
   tokens.unshift({symbol:(d.symbol||'SIN TICKER').toUpperCase(),
    mc:'$'+(mcUsd/1000).toFixed(2)+'K',
    buy:'$'+(Number(d.solAmount||0)*solUsd).toFixed(0),
    mint:mint,nota:2,nacio:Date.now(),chips:chips,
    motivo:'MC dentro de rango $1.2K-$15K.'});
   tokens=tokens.slice(0,10);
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