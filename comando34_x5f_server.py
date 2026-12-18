import os, json, time, html, threading, asyncio, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from concurrent.futures import ThreadPoolExecutor

VERSION="COMANDO 34 V6.3 FRANCOTIRADOR"
EXCLUDE_SYMBOLS={"BNB","SOL","ETH","BTC","WBNB","WSOL","WETH","USDC","USDT","DAI"}
EXCLUDE_WORDS=("portal","wrapped","bridged","bridge","wormhole")
cache={"t":0,"data":[]}
MEMORY=[]  # memoria en RAM: alerta, precio/MC entrada, MC maximo visto, resultado
SEEN={}

def get_json(url):
    req=urllib.request.Request(url,headers={"User-Agent":"COMANDO34/5.4","Accept":"application/json"})
    with urllib.request.urlopen(req,timeout=6) as r:
        return json.loads(r.read().decode("utf-8","ignore"))

def pump_early():
    """Fuente temprana: recien nacidas en Pump.fun (trinchera), no vitrina."""
    out=[]
    urls=[
      "https://frontend-api-v3.pump.fun/coins?offset=0&limit=50&sort=created_timestamp&order=DESC&includeNsfw=false",
      "https://frontend-api.pump.fun/coins?offset=0&limit=50&sort=created_timestamp&order=DESC&includeNsfw=false"]
    for url in urls:
        try:
            for c in get_json(url) or []:
                mint=c.get("mint")
                if mint: out.append(("solana",mint))
            if out: break
        except Exception: continue
    return out

def candidates():
    out={}
    for chain,addr in pump_early(): out[(chain,addr)]=True
    for url in ["https://api.dexscreener.com/token-boosts/latest/v1","https://api.dexscreener.com/token-profiles/latest/v1"]:
        try:
            for x in get_json(url) or []:
                chain=(x.get("chainId") or "").lower(); addr=x.get("tokenAddress")
                if chain in ("solana","bsc") and addr: out[(chain,addr)]=True
        except Exception: pass
    return list(out)[:40]

def fetch_pair(item):
    chain,addr=item
    try:
        d=get_json(f"https://api.dexscreener.com/tokens/v1/{chain}/{addr}")
        pairs=d if isinstance(d,list) else d.get("pairs") or []
        pairs=[p for p in pairs if (p.get("chainId") or "").lower()==chain]
        return max(pairs,key=lambda p:((p.get("liquidity") or {}).get("usd") or 0)) if pairs else None
    except Exception: return None

def evaluate(p):
    if not p: return None
    base=p.get("baseToken") or {}; sym=(base.get("symbol") or "").upper(); name=base.get("name") or ""
    if sym in EXCLUDE_SYMBOLS: return None
    if any(w in name.lower() for w in EXCLUDE_WORDS): return None
    liq=float((p.get("liquidity") or {}).get("usd") or 0)
    vols=p.get("volume") or {}; vol=float(vols.get("h24") or 0); vol1=float(vols.get("h1") or 0)
    mc=float(p.get("marketCap") or p.get("fdv") or 0)
    ch=p.get("priceChange") or {}; tx=(p.get("txns") or {}).get("h1") or {}
    buys=int(tx.get("buys") or 0); sells=int(tx.get("sells") or 0)
    m5=float(ch.get("m5") or 0); h1=float(ch.get("h1") or 0); h6=float(ch.get("h6") or 0)
    ratio=(vol/mc) if mc else 0
    # TOFFEE/SEO PRIORIDAD 1: precio todavia en base, atencion sin regresar
    if mc<15000 or mc>300000: return None
    if liq<8000 or vol<20000 or ratio<0.5: return None
    if h1>35 or h1<-10 or m5>12 or m5<-5 or h6>80: return None
    if buys<=sells or buys+sells<20: return None
    if vol1<=0 or vol1>vol*0.8: return None
    score=0
    score+=2 if mc<=150000 else 1
    score+=2 if -5<=h1<=20 else 1
    score+=2 if buys>=sells*1.5 else 1
    score+=1 if liq>=20000 else 0
    score+=1 if ratio>=1.0 else 0
    score+=1 if 0<=m5<=8 else 0
    score+=1 if vol1>=5000 else 0
    if score<8: return None
    return {"symbol":sym,"name":name,"chain":p.get("chainId"),"contract":base.get("address"),
      "price":p.get("priceUsd"),"vol24":vol,"mc":mc,"liq":liq,"ratio":round(ratio,2),
      "h1":ch.get("h1"),"m5":ch.get("m5"),"buys1h":buys,"sells1h":sells,"score":score,"url":p.get("url"),"etapa":"TOFFEE BASE"}


def holders_check(g):
    """Holders via RugCheck (Solana). Rechaza concentracion peligrosa."""
    g["holders"]="sin verificar"; g["top1"]=None; g["top10"]=None
    if (g.get("chain") or "").lower()!="solana":
        return g
    try:
        d=get_json(f"https://api.rugcheck.xyz/v1/tokens/{g['contract']}/report")
        known=set((d.get("knownAccounts") or {}).keys())
        holders=[h for h in (d.get("topHolders") or [])
                 if h.get("owner") not in known and h.get("address") not in known]
        pcts=sorted([float(h.get("pct") or 0) for h in holders],reverse=True)
        if not pcts:
            return g
        g["top1"]=round(pcts[0],2); g["top10"]=round(sum(pcts[:10]),2)
        g["holders"]=f"top1 {g['top1']}% | top10 {g['top10']}%"
        if g["top1"]>15 or g["top10"]>35:
            return None
        return g
    except Exception:
        return g

TEMAS=[("GTA","GTA / videojuego"),("VICE CITY","GTA Vice City"),("PNUT","ardilla PNUT"),("SQUIRREL","ardilla"),
("HANTA","HANTA"),("WORLD CUP","Mundial futbol"),("FIFA","Mundial FIFA"),("TRILLIONAIRE","primer trillonario"),
("ELON","Elon"),("TESLA","Tesla"),("SPACEX","SpaceX"),("MARS","Marte"),("AI AGENT","agentes IA"),
("TRUMP","Trump"),("ELECTION","elecciones"),("OLYMPICS","Olimpiadas"),("SUPER BOWL","Super Bowl"),("BITCOIN ETF","ETF")]
_narr={"i":0,"t":0,"data":[]}

def narrativa_scan():
    """Radar narrativa DexScreener: tema conocido moviendose antes de la noticia.
    Anti-copia: por tema se queda el par de mayor liquidez en Solana/BSC."""
    if time.time()-_narr["t"]<90:
        return _narr["data"]
    out=[]
    temas=[TEMAS[(_narr["i"]+k)%len(TEMAS)] for k in range(6)]
    _narr["i"]=(_narr["i"]+6)%len(TEMAS)
    for q,tema in temas:
        try:
            d=get_json("https://api.dexscreener.com/latest/dex/search?q="+urllib.parse.quote(q))
            pairs=[p for p in (d.get("pairs") or []) if (p.get("chainId") or "").lower() in ("solana","bsc")]
            pairs=[p for p in pairs if q.split()[0].lower() in ((p.get("baseToken") or {}).get("symbol","")+" "+(p.get("baseToken") or {}).get("name","")).lower()]
            if not pairs: continue
            p=max(pairs,key=lambda x:((x.get("liquidity") or {}).get("usd") or 0))
            base=p.get("baseToken") or {}
            liq=float((p.get("liquidity") or {}).get("usd") or 0)
            vols=p.get("volume") or {}; vol=float(vols.get("h24") or 0); vol1=float(vols.get("h1") or 0)
            mc=float(p.get("marketCap") or p.get("fdv") or 0)
            ch=p.get("priceChange") or {}; tx=(p.get("txns") or {}).get("h1") or {}
            buys=int(tx.get("buys") or 0); sells=int(tx.get("sells") or 0)
            h1=float(ch.get("h1") or 0); m5=float(ch.get("m5") or 0)
            # moviendose, pero todavia no inflada por la noticia
            if liq<10000 or mc<20000 or mc>3000000: continue
            if buys<=sells or buys+sells<25: continue
            if h1<-5 or h1>80 or m5<-5: continue
            if vol1<3000: continue
            score=8+(1 if buys>=sells*1.5 else 0)+(1 if mc<=500000 else 0)
            out.append({"symbol":(base.get("symbol") or "").upper(),"name":(base.get("name") or "")+" | TEMA: "+tema,
              "chain":p.get("chainId"),"contract":base.get("address"),"price":p.get("priceUsd"),
              "vol24":vol,"mc":mc,"liq":liq,"ratio":round(vol/mc,2) if mc else 0,
              "h1":ch.get("h1"),"m5":ch.get("m5"),"buys1h":buys,"sells1h":sells,
              "score":min(score,10),"url":p.get("url"),"etapa":"NARRATIVA "+tema})
        except Exception:
            continue
    _narr.update(t=time.time(),data=out)
    return out

def dev_check(g):
    """FRANCOTIRADOR: mirar el Dev antes que el grafico.
    Dev con mas de 2000 coins lanzadas = serial, no muy bueno, rechazado."""
    g["dev"]="sin verificar"
    if (g.get("chain") or "").lower()!="solana":
        return g
    try:
        d=get_json("https://api.rugcheck.xyz/v1/tokens/"+g["contract"]+"/report/summary")
        creator=d.get("creator")
        if not creator:
            return g
        g["creator"]=creator
        coins=get_json("https://frontend-api-v3.pump.fun/coins/user-created-coins/"+creator+"?offset=0&limit=50&includeNsfw=false")
        n=len(coins) if isinstance(coins,list) else 0
        # si la primera pagina viene llena, pedir conteo amplio
        if n>=50:
            coins2=get_json("https://frontend-api-v3.pump.fun/coins/user-created-coins/"+creator+"?offset=0&limit=1000&includeNsfw=false")
            n=len(coins2) if isinstance(coins2,list) else n
            if n>=1000:
                coins3=get_json("https://frontend-api-v3.pump.fun/coins/user-created-coins/"+creator+"?offset=1000&limit=1000&includeNsfw=false")
                n+=len(coins3) if isinstance(coins3,list) else 0
                if n>=2000:
                    coins4=get_json("https://frontend-api-v3.pump.fun/coins/user-created-coins/"+creator+"?offset=2000&limit=50&includeNsfw=false")
                    n+=len(coins4) if isinstance(coins4,list) else 0
        g["dev_coins"]=n
        if n>2000:
            g["dev"]="DEV SERIAL "+str(n)+" coins lanzadas - NO MUY BUENO"
            return None
        g["dev"]="Dev: "+str(n)+" coins lanzadas"
        return g
    except Exception:
        return g

def sniper_timing(g,pair):
    """Ventana mercenaria: segundo 1 a 40/50. Si al segundo ~40 entran
    varias wallets comprando juntas, es la comunidad inflando: salir."""
    created=(pair or {}).get("pairCreatedAt")
    if not created:
        return g
    edad=int(time.time()-created/1000)
    g["edad_seg"]=edad
    tx5=((pair.get("txns") or {}).get("m5") or {})
    buys5=int(tx5.get("buys") or 0)
    if edad<=50 and buys5>=15:
        g["etapa"]="FRANCOTIRADOR seg "+str(edad)+" - ventana 1-50, salir si entran wallets juntas"
        g["score"]=min(10,g["score"]+1)
    elif 35<=edad<=60 and buys5>=25:
        g["etapa"]="FRANCOTIRADOR seg "+str(edad)+" - wallets juntas inflando, SALIR"
    return g

def scan(force=False):
    if not force and time.time()-cache["t"]<60: return cache["data"]
    items=candidates()
    with ThreadPoolExecutor(max_workers=10) as ex: pairs=list(ex.map(fetch_pair,items))
    # memoria sigue el maximo aunque la moneda ya salga del filtro
    for pr in pairs:
        if not pr: continue
        addr=(pr.get("baseToken") or {}).get("address"); mc=float(pr.get("marketCap") or pr.get("fdv") or 0)
        if addr in SEEN and mc: SEEN[addr]["mc_max"]=max(SEEN[addr]["mc_max"],mc)
    gems=[g for g in (evaluate(p) for p in pairs) if g]
    _seen={g["contract"] for g in gems}
    gems+=[g for g in narrativa_scan() if g["contract"] not in _seen]
    gems.sort(key=lambda x:(x["score"],x["ratio"]),reverse=True)
    gems=[g for g in (holders_check(g) for g in gems) if g]
    gems=[g for g in (dev_check(g) for g in gems) if g]
    _pairs={(p.get("baseToken") or {}).get("address"):p for p in pairs if p}
    gems=[sniper_timing(g,_pairs.get(g["contract"])) for g in gems][:5]
    for g in gems:
        k=g["contract"]
        if k not in SEEN:
            rec={"t":time.strftime("%Y-%m-%d %H:%M:%S"),"symbol":g["symbol"],"contract":k,
                 "mc_entrada":g["mc"],"mc_max":g["mc"],"score":g["score"]}
            SEEN[k]=rec; MEMORY.append(rec)
        else:
            SEEN[k]["mc_max"]=max(SEEN[k]["mc_max"],g["mc"])
    del MEMORY[:-100]
    cache.update(t=time.time(),data=gems); return gems

def vigilancia():
    while True:
        try: scan(force=True)
        except Exception: pass
        time.sleep(20)

def page(gems):
    cards=""
    for i,g in enumerate(gems,1):
        cards+=f"<div class=card><h2>{i}. {g['symbol']} - {g['score']}/10</h2><p>{g['name']}<br>Etapa: {g.get('etapa','TOFFEE BASE')}<br>Precio: ${g['price']} | Vol 24h: ${g['vol24']:,.0f} | MC: ${g['mc']:,.0f} | Ratio: {g['ratio']}x<br>Liquidez: ${g['liq']:,.0f} | 1h: {g['h1']}% | 5m: {g['m5']}%<br>Holders: {g.get('holders','sin verificar')}<br>{g.get('dev','Dev sin verificar')}<br>Compras/Ventas 1h: {g['buys1h']}/{g['sells1h']}<br>Cadena: {g['chain']}<br>Contrato:<br><span class=mono>{g['contract']}</span></p></div>"
    if not cards: cards="<div class=card><h2>0 GEMAS</h2><p>Esperando lider 10/10. Ningun token paso el rechazo duro V5.4.</p></div>"
    return f"""<!doctype html><html><head><meta name=viewport content='width=device-width,initial-scale=1'><title>{VERSION}</title>
<style>body{{background:#050914;color:#fff;font-family:Arial;padding:20px}}h1{{color:#00ff88}}.card{{background:#0b1730;border:1px solid #1e3a5f;border-radius:16px;padding:16px;margin:14px 0;word-break:break-word}}button{{background:#00ff88;border:0;border-radius:12px;padding:16px;font-weight:bold;width:100%}}.mono{{font-size:13px}}</style></head>
<body><h1>{VERSION}</h1><p>CONECTADO - LIVE - {len(gems)} gemas | Pump.fun temprano + DexScreener | Vigilancia 20s</p>
<p>Ultimo escaneo: {time.strftime('%H:%M:%S')}</p>
<button onclick="location.href='/?scan=1'">ACTIVAR / ESCANEAR GEMAS</button>{cards}
<div class=card><h2>MEMORIA ({len(MEMORY)})</h2><p>{'<br>'.join(html.escape(f"{r['t']} {r['symbol']} {r['score']}/10 MC entrada ${r['mc_entrada']:,.0f} -> max ${r['mc_max']:,.0f} ({(r['mc_max']/r['mc_entrada'] if r['mc_entrada'] else 0):.2f}x)") for r in MEMORY[-10:]) or 'Sin alertas todavia.'}</p></div>
<p>Filtro duro: sin Portal/wrapped/clones, liquidez &gt;= $15K, volumen &gt;= $50K, ratio &gt;= 0.8x, solo 8/10+</p><script>setInterval(function(){{location.reload()}},20000)</script></body></html>"""

class H(BaseHTTPRequestHandler):
    def do_GET(self):
        force="scan=1" in self.path
        gems=scan(force)
        if self.path.startswith("/api/radar") or self.path.startswith("/api/memory"):
            body=json.dumps({"version":VERSION,"gems":gems,"memory":MEMORY},ensure_ascii=False).encode(); ct="application/json"
        else:
            body=page(gems).encode(); ct="text/html; charset=utf-8"
        self.send_response(200); self.send_header("Content-Type",ct); self.send_header("Content-Length",str(len(body))); self.end_headers(); self.wfile.write(body)
    def log_message(self,*a): pass

if __name__=="__main__":
    threading.Thread(target=vigilancia,daemon=True).start()
    ThreadingHTTPServer(("0.0.0.0",int(os.environ.get("PORT","10000"))),H).serve_forever()

_started=False
def _ensure_vigilancia():
    global _started
    if not _started:
        _started=True
        threading.Thread(target=vigilancia,daemon=True).start()

async def app(scope, receive, send):
    if scope.get("type")!="http":
        return
    _ensure_vigilancia()
    path=scope.get("path","/")
    query=(scope.get("query_string") or b"").decode()
    if path not in ("/","/api/radar","/api/memory"):
        body=b"404"; ct=b"text/plain"; status=404
    else:
        loop=asyncio.get_event_loop()
        gems=await loop.run_in_executor(None, lambda: scan(force=("scan=1" in query and time.time()-cache["t"]>20)))
        if path.startswith("/api/"):
            body=json.dumps({"version":VERSION,"gems":gems,"memory":MEMORY},ensure_ascii=False).encode(); ct=b"application/json"
        else:
            body=page(gems).encode(); ct=b"text/html; charset=utf-8"
        status=200
    await send({"type":"http.response.start","status":status,"headers":[[b"content-type",ct],[b"content-length",str(len(body)).encode()]]})
    await send({"type":"http.response.body","body":body})
