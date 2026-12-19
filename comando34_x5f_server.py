import os, json, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "COMANDO 34 FRANCOTIRADOR V1 SOMBRA"
seen = {}
log = []

def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def scan():
    t0 = time.time()
    out = {"version": VERSION, "hora": time.strftime("%H:%M:%S"), "nacidos": 0,
           "rechazados": 0, "motivos": {}, "lider": None, "error": None, "edad_dato_s": None}
    try:
        coins = get("https://frontend-api-v3.pump.fun/coins?offset=0&limit=50&sort=created_timestamp&order=DESC&includeNsfw=false")
    except Exception as e:
        out["error"] = "KILL SWITCH: fuente Pump.fun no responde: " + str(e)
        return out
    if not isinstance(coins, list):
        out["error"] = "KILL SWITCH: fuente devolvio formato invalido"
        return out
    now = time.time()
    for c in coins:
        mint = c.get("mint") or ""
        if not mint.endswith("pump"):
            continue
        created = (c.get("created_timestamp") or 0) / 1000
        age = now - created if created else 9999
        if age > 15:
            continue
        out["nacidos"] += 1
        if mint in seen and now - seen[mint] < 120:
            continue
        seen[mint] = now
        mc = c.get("usd_market_cap") or c.get("market_cap") or 0
        reasons = []
        if not (3000 <= mc <= 15000):
            reasons.append("MC fuera de $3K-$15K")
        # Campos que la fuente de nacimiento no entrega: no se inventan, no puntuan
        for campo in ["titulares", "tx", "ticket_promedio", "volumen_real", "top_holders", "sniper", "bundle", "dev", "fees", "compras_vs_ventas", "primera_vela", "toffee"]:
            reasons.append("DATO FALTANTE: " + campo)
        out["rechazados"] += 1
        for r in reasons:
            out["motivos"][r] = out["motivos"].get(r, 0) + 1
        # Sin todos los campos verificados nunca hay 10/10
    out["edad_dato_s"] = round(time.time() - t0, 2)
    return out

PAGE = """<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34 FRANCOTIRADOR</title>
<style>body{background:#031007;color:#eafff0;font-family:Arial;margin:16px}
h1{font-size:30px} .g{color:#35e065} button{background:#35e065;border:0;border-radius:14px;
padding:16px 20px;font-size:20px;font-weight:900;margin:6px 6px 6px 0}
.card{border:2px solid #35e065;border-radius:16px;padding:16px;margin:14px 0;background:#062b12}
li{font-size:19px;margin:8px 0} pre{white-space:pre-wrap;font-size:17px}</style></head><body>
<h1>COMANDO 34 <span class="g">FRANCOTIRADOR</span></h1>
<h2>V1 SOMBRA</h2>
<button onclick="activar()">ACTIVAR RADAR</button>
<button onclick="escanear()">ESCANEAR</button>
<button onclick="detener()">DETENER</button>
<div class="card"><h2>RETROALIMENTACION EN VIVO</h2><pre id="out">Radar detenido. Toca ACTIVAR RADAR.</pre></div>
<div class="card"><h2>UMBRALES EXACTOS</h2><ul>
<li>Edad: <b>0-15s</b></li><li>MC: <b>$3K-$15K</b></li>
<li>Titulares minimo: <b>6</b> y subiendo</li><li>TX minimo: <b>15</b></li>
<li>Ticket promedio minimo: <b>$15</b></li><li>Volumen real minimo: <b>$300</b> y menor a <b>50%</b> del MC</li>
<li>Top maximo: <b>25%</b></li><li>Sniper maximo: <b>15%</b></li>
<li>Bundle maximo: <b>10%</b></li><li>Dev maximo: <b>5%</b></li>
<li>TOFFEE/SEO: prioridad <b>1</b></li><li>Prueba: <b>$5</b>, modo sombra</li></ul></div>
<div class="card"><h2>VEREDICTO</h2><p id="ver">Sin lider 10/10. Dato faltante no se inventa y no puntua.</p></div>
<script>
let timer=null;
async function escanear(){
 document.getElementById('out').textContent='Escaneando nacimientos Pump.fun Solana...';
 try{
  const r=await fetch('/scan'); const d=await r.json();
  let t='1. Hora: '+d.hora+'\\n2. Nacidos 0-15s: '+d.nacidos+'\\n3. Rechazados: '+d.rechazados+
        '\\n4. Edad del dato: '+d.edad_dato_s+'s\\n';
  if(d.error)t+='5. '+d.error+'\\n';
  const m=Object.entries(d.motivos||{});
  if(m.length)t+='5. Motivos: '+m.map(x=>x[0]+' x'+x[1]).join(' | ')+'\\n';
  t+='6. Lider 10/10: '+(d.lider?d.lider:'ninguno');
  document.getElementById('out').textContent=t;
 }catch(e){document.getElementById('out').textContent='KILL SWITCH: '+e;}
}
function activar(){escanear(); if(!timer)timer=setInterval(escanear,2000);}
function detener(){if(timer)clearInterval(timer);timer=null;
 document.getElementById('out').textContent='Radar detenido.';}
</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.startswith("/scan"):
            body = json.dumps(scan()).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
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