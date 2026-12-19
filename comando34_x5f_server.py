import os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34 FRANCOTIRADOR</title>
<style>body{background:#031007;color:#eafff0;font-family:Arial;margin:16px}
h1{font-size:30px}.g{color:#35e065}button{background:#35e065;border:0;border-radius:14px;
padding:16px 20px;font-size:20px;font-weight:900;margin:6px 6px 6px 0;color:#031007}
.card{border:2px solid #35e065;border-radius:16px;padding:16px;margin:14px 0;background:#062b12}
li{font-size:19px;margin:8px 0}pre{white-space:pre-wrap;font-size:16px;word-break:break-all}
canvas{display:block;margin:0 auto;max-width:100%}
.bar{height:18px;background:#0a3d1a;border-radius:9px;overflow:hidden;margin:6px 0}
.fill{height:100%} .tok{border-top:1px solid #35e065;padding:10px 0}
.copy{padding:8px 14px;font-size:15px}</style></head><body>
<h1>COMANDO 34 <span class="g">FRANCOTIRADOR</span></h1>
<h2>V1.2 SOMBRA</h2>
<button onclick="activar()">ACTIVAR RADAR</button>
<button onclick="detener()">DETENER</button>
<div class="card"><h2>RADAR EN VIVO</h2>
<canvas id="radar" width="340" height="340"></canvas>
<pre id="out">Radar detenido. Toca ACTIVAR RADAR.</pre></div>
<div class="card"><h2>NACIMIENTOS E INTENSIDAD</h2><div id="births">Sin nacimientos todavia.</div></div>
<div class="card"><h2>UMBRALES EXACTOS</h2><ul>
<li>Edad: <b>0-15s</b></li><li>MC: <b>$3K-$15K</b></li>
<li>Titulares minimo: <b>6</b> y subiendo</li><li>TX minimo: <b>15</b></li>
<li>Ticket promedio minimo: <b>$15</b></li><li>Volumen real minimo: <b>$300</b> y menor a <b>50%</b> del MC</li>
<li>Top maximo: <b>25%</b></li><li>Sniper maximo: <b>15%</b></li>
<li>Bundle maximo: <b>10%</b></li><li>Dev maximo: <b>5%</b></li>
<li>TOFFEE/SEO: prioridad <b>1</b></li><li>Prueba: <b>$5</b>, modo sombra</li></ul></div>
<div class="card"><h2>VEREDICTO</h2><p>Intensidad visual no es puntaje. Sin datos completos no hay lider 10/10.</p></div>
<script>
let ws=null,total=0,seen={},tokens=[],blips=[],angle=0;
const cv=document.getElementById('radar'),ctx=cv.getContext('2d');
function draw(){
 ctx.fillStyle='#021207';ctx.fillRect(0,0,340,340);
 ctx.strokeStyle='#35e065';ctx.lineWidth=2;
 [55,105,155].forEach(function(r){ctx.beginPath();ctx.arc(170,170,r,0,7);ctx.stroke();});
 ctx.beginPath();ctx.moveTo(170,10);ctx.lineTo(170,330);ctx.moveTo(10,170);ctx.lineTo(330,170);ctx.stroke();
 const grad=ctx.createConicGradient(angle,170,170);
 grad.addColorStop(0,'rgba(53,224,101,0.55)');grad.addColorStop(0.18,'rgba(53,224,101,0)');
 grad.addColorStop(1,'rgba(53,224,101,0)');
 ctx.fillStyle=grad;ctx.beginPath();ctx.arc(170,170,160,0,7);ctx.fill();
 ctx.strokeStyle='#a6ffc0';ctx.beginPath();ctx.moveTo(170,170);
 ctx.lineTo(170+160*Math.cos(angle),170+160*Math.sin(angle));ctx.stroke();
 blips=blips.filter(function(b){return Date.now()-b.t<30000;});
 blips.forEach(function(b){
  const x=170+b.r*Math.cos(b.a),y=170+b.r*Math.sin(b.a);
  ctx.fillStyle=b.c;ctx.beginPath();ctx.arc(x,y,6,0,7);ctx.fill();
 });
 angle+=0.03;requestAnimationFrame(draw);
}
draw();
function intensidad(d){
 const mc=Number(d.marketCapSol||0),buy=Number(d.solAmount||0);
 let v=Math.min(100,Math.round(mc*1.2+buy*18));
 if(v<5)v=5;
 let c='#35e065',n='VERDE';
 if(v>=70){c='#ff4040';n='ROJA';}else if(v>=40){c='#ffd23f';n='AMARILLA';}
 return {v:v,c:c,n:n};
}
function render(estado){
 document.getElementById('out').textContent=
 '1. Estado: '+estado+'\\n2. Hora: '+new Date().toLocaleTimeString()+
 '\\n3. Nacidos recibidos: '+total+'\\n4. Lider 10/10: ninguno'+
 '\\n5. Dato faltante: titulares, TX, volumen, top, sniper, bundle, dev';
 const box=document.getElementById('births');
 if(!tokens.length){box.textContent='Sin nacimientos todavia.';return;}
 box.innerHTML=tokens.map(function(t){
  return '<div class="tok"><b>'+t.hora+' | '+t.symbol+'</b> | '+t.name+'<br>MC: <b>'+t.mc+
  ' SOL</b> | Intensidad: <b>'+t.n+' '+t.v+'</b>'+
  '<div class="bar"><div class="fill" style="width:'+t.v+'%;background:'+t.c+'"></div></div>'+
  '<pre>'+t.mint+'</pre><button class="copy" onclick="copiar(\\''+t.mint+'\\')">COPIAR CONTRATO</button></div>';
 }).join('');
}
function copiar(m){navigator.clipboard.writeText(m);}
function activar(){
 if(ws)return;
 render('conectando a nacimientos Pump.fun...');
 ws=new WebSocket('wss://pumpportal.fun/api/data');
 ws.onopen=function(){ws.send(JSON.stringify({method:'subscribeNewToken'}));render('EN VIVO escuchando nacimientos');};
 ws.onmessage=function(ev){
  try{
   const d=JSON.parse(ev.data),mint=d.mint||'';
   if(!mint.endsWith('pump')||seen[mint])return;
   seen[mint]=1;total++;
   const it=intensidad(d);
   tokens.unshift({hora:new Date().toLocaleTimeString(),symbol:d.symbol||'?',name:d.name||'',
    mc:Number(d.marketCapSol||0).toFixed(2),mint:mint,v:it.v,c:it.c,n:it.n});
   tokens=tokens.slice(0,10);
   let h=0;for(let i=0;i<mint.length;i++)h=(h*31+mint.charCodeAt(i))%1000;
   blips.push({a:h/1000*6.28,r:35+(h%115),c:it.c,t:Date.now()});
   render('EN VIVO escuchando nacimientos');
  }catch(e){}
 };
 ws.onerror=function(){render('KILL SWITCH: fuente de nacimientos no responde');};
 ws.onclose=function(){ws=null;render('KILL SWITCH: conexion cerrada, toca ACTIVAR RADAR');};
}
function detener(){if(ws){ws.close();ws=null;}render('detenido');}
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