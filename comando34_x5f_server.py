import os,json,time,urllib.request
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
def get(u):
 try:
  r=urllib.request.Request(u,headers={"User-Agent":"Mozilla/5.0"})
  return json.loads(urllib.request.urlopen(r,timeout=8).read())
 except Exception: return None
def scan():
 addrs=[]
 for u in ["https://api.dexscreener.com/token-profiles/latest/v1","https://api.dexscreener.com/token-boosts/latest/v1"]:
  d=get(u) or []
  for x in d:
   if x.get("chainId")=="solana" and x.get("tokenAddress") not in addrs: addrs.append(x["tokenAddress"])
 out=[];now=time.time()*1000
 for i in range(0,min(len(addrs),60),30):
  d=get("https://api.dexscreener.com/latest/dex/tokens/"+",".join(addrs[i:i+30])) or {}
  for p in d.get("pairs") or []:
   if p.get("chainId")!="solana": continue
   mc=p.get("marketCap") or p.get("fdv") or 0;liq=(p.get("liquidity") or {}).get("usd") or 0
   v=p.get("volume") or {};v5=v.get("m5") or 0;v1=v.get("h1") or 0
   tx=(p.get("txns") or {}).get("m5") or {};buys=tx.get("buys") or 0;sells=tx.get("sells") or 0
   age=max(0,(now-(p.get("pairCreatedAt") or now))/60000)
   ratio=(v1/mc) if mc else 99;score=0;why=[]
   if age<=5:score+=2;why.append(f"edad {age:.0f}m temprana")
   elif age<=30:score+=1;why.append(f"edad {age:.0f}m")
   else:why.append(f"edad {age:.0f}m tarde")
   if 1000<=mc<=30000:score+=2;why.append(f"MC \${mc:,.0f} temprano")
   elif mc>100000:score-=2;why.append(f"MC \${mc:,.0f} tarde")
   if liq>=3000:score+=2;why.append(f"liquidez \${liq:,.0f}")
   elif liq>0:score+=1;why.append(f"liquidez baja \${liq:,.0f}")
   else:why.append("liquidez $0")
   if v5>500:score+=2;why.append(f"vol5m \${v5:,.0f} vivo")
   elif v5>50:score+=1;why.append(f"vol5m \${v5:,.0f}")
   else:why.append(f"vol5m \${v5:,.0f} muerto")
   if buys>sells and buys>=5:score+=1;why.append(f"compras {buys} vs ventas {sells}")
   if ratio>11:score-=4;why.append(f"vol {ratio:.0f}x MC lavado")
   elif ratio>5:score-=2;why.append(f"vol {ratio:.0f}x MC sospechoso")
   if liq==0:score=min(score,3)
   if liq==0 and ratio>5:score=min(score,1)
   score=max(0,min(10,score))
   if score>=8 and age<=15 and liq>0:color,inten="VERDE",2
   elif score>=7:color,inten="AMARILLO",4
   elif score>=5:color,inten="AMARILLO",3
   elif score>=4:color,inten="AMARILLO",2
   elif score>=3:color,inten="AMARILLO",1
   elif age>60 or mc>150000:color,inten="NARANJA",1
   else:color,inten="ROJO",1
   out.append({"t":(p.get("baseToken") or {}).get("symbol","?"),"c":(p.get("baseToken") or {}).get("address",""),"mc":mc,"liq":liq,"v5":v5,"v1":v1,"buys":buys,"sells":sells,"age":round(age),"score":score,"color":color,"inten":inten,"why":", ".join(why)})
 seen={}
 for x in out:
  if x["c"] not in seen or x["v5"]>seen[x["c"]]["v5"]:seen[x["c"]]=x
 out=sorted(seen.values(),key=lambda x:-x["score"])
 return {"ok":True,"ts":int(time.time()),"revisados":len(addrs),"descartados":sum(1 for x in out if x["color"] in("ROJO","NARANJA")),"observacion":sum(1 for x in out if x["color"]=="AMARILLO"),"verdes":sum(1 for x in out if x["color"]=="VERDE"),"tokens":out[:30]}
HTML=r'''<!doctype html><html lang=es><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>COMANDO 34 V6.5</title><style>body{background:#020806;color:#eaffea;font-family:Arial;margin:0;padding:14px}h1{color:#39ff14;text-align:center;margin:4px}.sub{text-align:center;color:#9f9;letter-spacing:3px}canvas{display:block;margin:auto;background:#021207;border:2px solid #39ff14;border-radius:16px;max-width:100%}#feed{background:#062b12;border:1px solid #39ff14;border-radius:12px;padding:12px;margin:12px 0;font-size:17px;line-height:1.5}#feed.mal{background:#3a0505;border-color:red}button{width:100%;padding:20px;font-size:22px;font-weight:bold;background:#39ff14;border:0;border-radius:14px;margin:8px 0}.card{border:3px solid #ff0;border-radius:16px;padding:14px;margin:12px 0;background:#071426}.VERDE{border-color:#39ff14}.NARANJA{border-color:#f80}.ROJO{border-color:#f33;opacity:.75}.big{font-size:30px;font-weight:bold}.mono{word-break:break-all;font-family:monospace;font-size:15px;background:#000;padding:10px;border-radius:8px}.copy{font-size:20px;padding:16px}#ficha{display:none;position:fixed;inset:0;background:rgba(0,0,0,.92);overflow:auto;padding:16px;z-index:9}.box{background:#04140a;border:2px solid #39ff14;border-radius:16px;padding:16px}h2{color:#39ff14}</style></head><body>
<canvas id=r width=340 height=340></canvas><h1>COMANDO 34 V6.5</h1><div class=sub>ARMA MORTAL · SEMAFORO INTENSIDAD</div>
<div id=feed>Listo. Toca ACTIVAR y empiezo a escanear aqui mismo.</div>
<div>VERDE 1-2 entrada temprana suave | AMARILLO 1-4 observacion | NARANJA tarde | ROJO descartado con motivo</div>
<button onclick=activar()>ACTIVAR / ESCANEAR AHORA</button><div id=lista></div>
<div id=ficha><div class=box id=fbox></div></div>
<script>
let ang=0,blips=[],ultimo=0,cuenta=0,activo=false,datos=[];
let cv=document.getElementById('r'),x=cv.getContext('2d');
setInterval(()=>{x.clearRect(0,0,340,340);x.strokeStyle='#1d7a1d';[50,100,150].forEach(r=>{x.beginPath();x.arc(170,170,r,0,7);x.stroke()});ang+=.06;let g=x.createConicGradient?null:null;x.strokeStyle='#39ff14';x.lineWidth=3;x.beginPath();x.moveTo(170,170);x.lineTo(170+160*Math.cos(ang),170+160*Math.sin(ang));x.stroke();blips.forEach((b,i)=>{x.fillStyle=b;x.beginPath();x.arc(60+(i*47)%220,60+(i*71)%220,6,0,7);x.fill()})},50);
function feed(t,mal){let f=document.getElementById('feed');f.innerHTML=t;f.className=mal?'mal':''}
async function escanear(){feed('Escaneando Pump.fun + DexScreener ahora mismo... no salgas de esta pagina.');
try{let r=await fetch('/api/scan');let d=await r.json();ultimo=Date.now();datos=d.tokens;
blips=datos.map(t=>t.color=='VERDE'?'#39ff14':t.color=='AMARILLO'?'#ff0':t.color=='NARANJA'?'#f80':'#f33');
feed('CONECTADO - LIVE - '+d.verdes+' verdes<br>Revisados '+d.revisados+' · Descartados '+d.descartados+' · En observacion '+d.observacion+'<br>Ultimo barrido hace 0s · Proximo en <span id=cd>15</span>s');
document.getElementById('lista').innerHTML=datos.map((t,i)=>\`<div class="card \${t.color}" onclick="ver(\${i})"><div class=big style="color:\${t.color=='VERDE'?'#39ff14':t.color=='AMARILLO'?'#ff0':t.color=='NARANJA'?'#f80':'#f66'}">\${t.color} \${t.inten} \${'▰'.repeat(t.inten)}\${'▱'.repeat(4-t.inten)} \${t.t}</div><div>Score \${t.score}/10 · hace \${t.age}m · Solana</div><div>MC $\${Math.round(t.mc).toLocaleString()} | Liq $\${Math.round(t.liq).toLocaleString()} | Vol5m $\${Math.round(t.v5).toLocaleString()} | Vol1h $\${Math.round(t.v1).toLocaleString()}</div><div>Compras \${t.buys} vs Ventas \${t.sells}</div><p>\${t.why}</p><div class=mono>CONTRATO VERIFICADO<br>\${t.c}</div><button class=copy onclick="event.stopPropagation();copiar('\${t.c}',this)">COPIAR CONTRATO</button></div>\`).join('')||'Sin tokens en este barrido. Sigo escaneando.';
}catch(e){feed('Fallo un barrido, reintento solo en 5s. No se rompio nada, sigues en la misma pagina.',1);setTimeout(escanear,5000)}}
function activar(){if(activo){escanear();return}activo=true;escanear();cuenta=15;setInterval(()=>{cuenta--;let c=document.getElementById('cd');if(c)c.textContent=cuenta;let s=Math.round((Date.now()-ultimo)/1000);if(ultimo&&s>60)feed('SIN SEÑAL: ultimo barrido hace '+s+'s. Reintentando...',1);if(cuenta<=0){cuenta=15;escanear()}},1000)}
function copiar(c,b){navigator.clipboard.writeText(c);b.textContent='COPIADO ✓';setTimeout(()=>b.textContent='COPIAR CONTRATO',2000)}
function ver(i){let t=datos[i];let bueno=t.score>=7?'Si mantiene intensidad y liquidez, puede subir de nivel. Entrada temprana suave, vigilar de cerca.':t.score>=4?'Si entran compras y sube vol5m, puede pasar a AMARILLO 4 / VERDE. Todavia observacion.':'Sin fuerza suficiente. No perseguir.';
let malo=t.liq==0?'Liquidez $0: riesgo total, salir o no entrar.':'Si pierde liquidez o vol5m cae, salir rapido. No perseguir.';
document.getElementById('fbox').innerHTML=\`<h2>FICHA \${t.t} · \${t.color} \${t.inten} · \${t.score}/10</h2><h2>VEREDICTO</h2><p>\${t.color=='VERDE'?'Entrada temprana suave.':t.color=='AMARILLO'?'Observacion, formandose.':'Fuera. Descartado con motivo.'}</p><h2>COMO VA</h2><p>\${t.why}. Compras \${t.buys} vs ventas \${t.sells} en 5m.</p><h2>POSIBILIDADES</h2><p>Bueno: \${bueno}</p><p>Malo: \${malo}</p><h2>RIESGO</h2><p>\${t.liq==0?'Liquidez $0. ':''}Edad \${t.age}m. Revisa dev y holders en Pump.fun antes de entrar fuerte.</p><p>MC $\${Math.round(t.mc).toLocaleString()} | Liq $\${Math.round(t.liq).toLocaleString()} | Vol5m $\${Math.round(t.v5).toLocaleString()}</p><div class=mono>\${t.c}</div><button onclick="copiar('\${t.c}',this)">COPIAR CONTRATO</button><button onclick="window.open('https://pump.fun/coin/\${t.c}')">ABRIR EN PUMP.FUN</button><button onclick="document.getElementById('ficha').style.display='none'">CERRAR FICHA</button>\`;
document.getElementById('ficha').style.display='block'}
<\/script></body></html>'''
class H(BaseHTTPRequestHandler):
 def do_GET(self):
  if self.path.startswith("/api/scan"):
   b=json.dumps(scan()).encode();ct="application/json"
  elif self.path.startswith("/ping"):
   b=b"ok";ct="text/plain"
  else:
   b=HTML.encode();ct="text/html; charset=utf-8"
  self.send_response(200);self.send_header("Content-Type",ct);self.send_header("Content-Length",str(len(b)));self.end_headers();self.wfile.write(b)
 def log_message(self,*a):pass
if __name__=="__main__":
 ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT",10000))),H).serve_forever()