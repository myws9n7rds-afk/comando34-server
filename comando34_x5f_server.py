import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#000;color:#eaffef;font-family:Arial,sans-serif;padding:14px}
.wrap{max-width:560px;margin:auto;background:#021207;border:1px solid #123d1e;border-radius:22px;padding:16px}
.head{display:flex;gap:14px;align-items:center;border-bottom:1px solid #164d27;padding-bottom:14px}
canvas{width:112px;height:112px;flex:0 0 112px}
h1{margin:0;font-size:34px;line-height:1}h2{margin:4px 0;color:#2ee66b;font-size:30px}
.sub{color:#ffc400;font-weight:800;letter-spacing:3px}
.estado{margin:16px 0;border:2px solid #2ee66b;border-radius:14px;padding:14px;background:#052b12;font-weight:700;font-size:18px}
.row{display:flex;gap:12px}button{flex:1;border:0;border-radius:16px;padding:18px 8px;font-size:20px;font-weight:900;cursor:pointer}
#btn{background:#22e05e;color:#000}#btn.activo{background:#ff3b30;color:#fff}
#scan{background:#22e05e;color:#000}
.resumen{margin:14px 2px;color:#c8f7d4;font-weight:700}
.card{border:2px solid #ffc400;border-left:10px solid #ffc400;border-radius:18px;padding:16px;margin:14px 0;background:#052b12}
.top{display:flex;align-items:center;gap:10px}.dot{width:24px;height:24px;border-radius:50%;background:#ffc400;box-shadow:0 0 18px #ffc400}
.ticker{font-size:30px;font-weight:900}.amarillo{color:#ffc400;font-weight:900}.score{margin-left:auto;font-size:32px;font-weight:900}
.bars{display:flex;gap:6px;margin:14px 0}.bar{height:14px;flex:1;border-radius:8px;background:#173d24}.bar.on{background:#ffc400}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:18px}.grid b{color:#fff}
.nota{margin-top:12px;color:#c8f7d4;line-height:1.35}
.contract{margin-top:12px;background:#000;border:1px solid #315c3d;border-radius:12px;padding:12px;word-break:break-all;font-family:monospace}
.copy{width:100%;margin-top:12px;background:#22e05e;color:#000}
.vacio{color:#c8f7d4;padding:18px 4px;font-weight:700}
</style></head><body><div class="wrap">
<div class="head"><canvas id="radar" width="224" height="224"></canvas>
<div><h1>COMANDO 34</h1><h2>V1.3 SOMBRA</h2><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="estado" id="estado">Radar detenido. Toca ACTIVAR RADAR.</div>
<div class="row"><button id="btn" onclick="alternar()">ACTIVAR RADAR</button>
<button id="scan" onclick="alternar(true)">ESCANEAR<br>AHORA</button></div>
<div class="resumen" id="resumen">Nacidos 0 · Verdes 0 · Observación 0 · Descartados 0</div>
<div id="lista"><div class="vacio">Sin nacimientos todavía.</div></div>
</div>
<script>
let ws=null,total=0,obs=0,desc=0,angulo=0,tokens=[],blips=[],vistos={};
const btn=document.getElementById('btn'),estado=document.getElementById('estado'),
resumen=document.getElementById('resumen'),lista=document.getElementById('lista'),
cv=document.getElementById('radar'),ctx=cv.getContext('2d');

function pintarRadar(){
 const c=112;ctx.clearRect(0,0,224,224);ctx.strokeStyle='#2ee66b';ctx.lineWidth=2;
 [35,70,105].forEach(r=>{ctx.beginPath();ctx.arc(c,c,r,0,6.283);ctx.stroke()});
 ctx.beginPath();ctx.moveTo(c,5);ctx.lineTo(c,219);ctx.moveTo(5,c);ctx.lineTo(219,c);ctx.stroke();
 if(ws){angulo+=0.045;ctx.strokeStyle='#7dff9e';ctx.lineWidth=4;ctx.beginPath();
 ctx.moveTo(c,c);ctx.lineTo(c+105*Math.cos(angulo),c+105*Math.sin(angulo));ctx.stroke()}
 blips.forEach(b=>{ctx.fillStyle=b.color;ctx.beginPath();
 ctx.arc(c+b.r*Math.cos(b.a),c+b.r*Math.sin(b.a),6,0,6.283);ctx.fill()});
 requestAnimationFrame(pintarRadar);
}
pintarRadar();

function resumenPintar(){
 resumen.textContent='Nacidos '+total+' · Verdes 0 · Observación '+obs+
 ' · Descartados '+desc+' · '+new Date().toLocaleTimeString();
}
function intensidad(mc){return mc>=25?4:mc>=18?3:mc>=10?2:1}
function pintar(){
 if(!tokens.length){lista.innerHTML='<div class="vacio">Escuchando nacimientos Pump.fun…</div>';return}
 lista.innerHTML=tokens.map(function(t){
  let bars='';for(let i=0;i<4;i++)bars+='<div class="bar '+(i<t.nivel?'on':'')+'"></div>';
  return '<div class="card"><div class="top"><div class="dot"></div>'+
  '<div class="ticker">'+t.symbol+'</div><div class="amarillo">AMARILLO</div>'+
  '<div class="score">'+(t.nivel+2)+'<small>/10</small></div></div>'+
  '<div class="bars">'+bars+'</div><div class="grid">'+
  '<div>MC <b>'+t.mc+' SOL</b></div><div>Edad <b>0-15s</b></div>'+
  '<div>Compra inicial <b>'+t.buy+' SOL</b></div><div>Red <b>Solana</b></div></div>'+
  '<div class="nota">Nacimiento en observación. Dato faltante: titulares, TX, volumen, top, sniper, bundle, dev. Sin TOFFEE/SEO confirmado no hay 10/10.</div>'+
  '<div class="contract">'+t.mint+'</div>'+
  '<button class="copy" onclick="copiar(\''+t.mint+'\',this)">COPIAR CONTRATO</button></div>';
 }).join('');
}
function copiar(txt,el){
 if(navigator.clipboard)navigator.clipboard.writeText(txt);
 el.textContent='CONTRATO COPIADO';setTimeout(()=>el.textContent='COPIAR CONTRATO',1500);
}
function activar(){
 if(ws)return;
 btn.classList.add('activo');btn.textContent='DESACTIVAR';
 estado.textContent='🟢 RADAR ACTIVO: conectando con Pump.fun…';
 pintar();resumenPintar();
 ws=new WebSocket('wss://pumpportal.fun/api/data');
 ws.onopen=function(){
  ws.send(JSON.stringify({method:'subscribeNewToken'}));
  estado.textContent='🟢 EN VIVO: escuchando nacimientos Pump.fun';
 };
 ws.onmessage=function(ev){
  try{
   const d=JSON.parse(ev.data),mint=d.mint||'';
   if(!mint||vistos[mint])return;vistos[mint]=1;total++;
   if(!mint.endsWith('pump')){desc++;resumenPintar();return}
   obs++;
   const mc=Number(d.marketCapSol||0),nivel=intensidad(mc);
   tokens.unshift({symbol:(d.symbol||'SIN TICKER').toUpperCase(),
    mc:mc.toFixed(2),buy:Number(d.solAmount||d.initialBuy||0).toFixed(3),
    mint:mint,nivel:nivel});
   tokens=tokens.slice(0,10);
   let h=0;for(let i=0;i<mint.length;i++)h=(h*31+mint.charCodeAt(i))%1000;
   blips.push({a:h/1000*6.283,r:28+(h%72),color:nivel>=3?'#ffc400':'#ff8a00'});
   blips=blips.slice(-40);
   estado.textContent='🟢 EN VIVO: nacimiento recibido '+new Date().toLocaleTimeString();
   if(navigator.vibrate)navigator.vibrate(80);
   pintar();resumenPintar();
  }catch(e){}
 };
 ws.onerror=function(){estado.textContent='🔴 KILL SWITCH: error de conexión con la fuente'};
 ws.onclose=function(){
  if(ws){ws=null;btn.classList.remove('activo');btn.textContent='ACTIVAR RADAR';
  estado.textContent='Radar detenido. Toca ACTIVAR RADAR.'}
 };
}
function detener(){
 const s=ws;ws=null;
 btn.classList.remove('activo');btn.textContent='ACTIVAR RADAR';
 estado.textContent='Radar detenido. Toca ACTIVAR RADAR.';
 if(s)s.close();
}
function alternar(forzar){if(ws&&!forzar)detener();else activar()}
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