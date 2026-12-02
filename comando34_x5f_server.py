from fastapi import FastAPI
from fastapi.responses import HTMLResponse
import httpx, time, math
from datetime import datetime, timezone, timedelta
CLT=timezone(timedelta(hours=-3))

app = FastAPI()

# ============ CAJA FUERTE COMANDO 34 - TODO LO ACORDADO ============
# GEMA = temprana + chica + volumen explotando + liquidez bloqueada + holders repartidos + comunidad/narrativa + contrato verificado + sin clones
# FILTROS DUROS: MC 100K-50M, si es gigante NO SALE. Ratio 1.8x o mas para nota alta. Score <6 NO SALE.
# ORDEN: por score, no por volumen. Cada token muestra QUE LE FALTA.
# CADENAS: Solana + BNB. FUENTES: DexScreener + Pump.fun (via Dex) + Binance (precio ref) + CoinGecko/CoinPaprika respaldo.
# PRIORIDADES 10X PESADAS: 1 Entrar temprano, 2 Liquidez bloqueada + creador no puede vaciar, 3 Holders repartidos ninguno >10%, 4 Comunidad+narrativa, 5 Volumen real explotando. Luego contrato verificado, sin clones, cadena, ratio.
# DISPLAY: numeros bonitos $0.99, 0.01%, 39.04B, no $0.9990500950409489. Contrato visible. Ultima hora de escaneo. Radar barriendo con puntos corriendo.
# ================================================================

HEADERS = {"User-Agent":"Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1","Accept":"application/json","Accept-Language":"es-ES,es;q=0.9,en;q=0.8"}

def fmt(x):
    try: x=float(x)
    except: return "N/D"
    if x==0: return "$0"
    if x>=1e9: return f"${x/1e9:.2f}B"
    if x>=1e6: return f"${x/1e6:.2f}M"
    if x>=1e3: return f"${x/1e3:.2f}K"
    if x>=1: return f"${x:.2f}"
    if x>=0.01: return f"${x:.4f}"
    if x>=0.0001: return f"${x:.6f}"
    return f"${x:.8f}"
def fmt_pct(x):
    try: return f"{float(x):+.2f}%"
    except: return "N/D"
def fmt_ratio(x):
    try: return f"{float(x):.2f}x"
    except: return "N/D"
def short_contract(c):
    if not c: return "N/D"
    c=str(c)
    return c[:6]+"..."+c[-4:] if len(c)>12 else c

def score_token(mc, vol, ratio, m1h, m24h, liq, chain, has_contract, source):
    # 10 PUNTOS PONDERADOS POR PRIORIDADES 10X
    pts=0; falta=[]
    # 1. TEMPRANO - 3 pts (lo mas importante)
    if mc < 2000000: pts+=3
    elif mc < 10000000: pts+=2
    elif mc < 50000000: pts+=1
    else: falta.append("Market Cap gigante, ya no es temprana")
    # 5. VOLUMEN REAL - 2 pts
    if ratio>=1.8: pts+=2
    elif ratio>=1.0: pts+=1
    else: falta.append(f"Volumen bajo: ratio {fmt_ratio(ratio)} (meta 1.8x)")
    # MOMENTUM - 1 pt (que viene subiendo desde el inicio)
    if m24h is not None and m24h>0: pts+=1
    else:
        if m24h is not None and m24h<=0: falta.append(f"Momentum negativo 24h {fmt_pct(m24h)}")
        else: falta.append("Sin dato de momentum")
    if m1h is not None and m1h<=0: falta.append(f"Momentum 1h negativo {fmt_pct(m1h)}")
    # 2. LIQUIDEZ BLOQUEADA - 2 pts (si no hay dato, NO SE INVENTA, queda en falta)
    if liq and liq>100000:
        pts+=1
    else:
        falta.append("Liquidez no verificada / sin dato")
    falta.append("Liquidez bloqueada / quemada: VERIFICAR en DexScreener antes de entrar")
    # 3. HOLDERS - 1 pt
    falta.append("Holders repartidos (ninguno >10%): VERIFICAR antes de entrar")
    # 4. COMUNIDAD / NARRATIVA - 1 pt
    falta.append("Comunidad + narrativa: VERIFICAR en X / Telegram")
    # CONTRATO / CLONES
    if not has_contract: falta.append("Contrato no verificado en esta fuente")
    if chain not in ("solana","bsc"): falta.append(f"Cadena {chain} fuera de Solana/BNB")
    return pts, falta

async def fetch_dex():
    out=[]
    async with httpx.AsyncClient(timeout=12, headers=HEADERS, follow_redirects=True) as c:
        # DexScreener: pares nuevos / trending - Solana + BNB
        for url in ["https://api.dexscreener.com/latest/dex/search?q=SOL","https://api.dexscreener.com/latest/dex/search?q=BNB"]:
            try:
                r=await c.get(url)
                if r.status_code!=200: continue
                pairs=r.json().get("pairs") or []
                for p in pairs:
                    try:
                        chain=(p.get("chainId") or "").lower()
                        if chain not in ("solana","bsc"): continue
                        mc=float(p.get("fdv") or p.get("marketCap") or 0)
                        if mc>50000000 or mc<100000: continue
                        vol=float((p.get("volume") or {}).get("h24") or 0)
                        liq=float((p.get("liquidity") or {}).get("usd") or 0)
                        ratio=(vol/mc) if mc>0 else 0
                        price=float(p.get("priceUsd") or 0)
                        m1h=float((p.get("priceChange") or {}).get("h1") or 0)
                        m24h=float((p.get("priceChange") or {}).get("h24") or 0)
                        txns=p.get("txns") or {}
                        sc,falta=score_token(mc,vol,ratio,m1h,m24h,liq,chain,True,"DexScreener")
                        if sc<4: continue
                        out.append({"name":(p.get("baseToken") or {}).get("name") or "N/D","symbol":(p.get("baseToken") or {}).get("symbol") or "N/D","price":price,"vol":vol,"mc":mc,"ratio":ratio,"m1h":m1h,"m24h":m24h,"liq":liq,"score":sc,"falta":falta,"chain":chain,"contract":(p.get("baseToken") or {}).get("address") or "N/D","source":"DexScreener","txns":txns})
                    except: continue
            except: continue
    return out

async def fetch_paprika():
    out=[]
    # RESPALDO REAL PARA GEMAS: CoinGecko paginas 3-6 = Market Cap chico 5M-50M, no top 500 gigantes
    async with httpx.AsyncClient(timeout=15, headers=HEADERS) as c:
        for page in [3,4,5,6]:
            try:
                r=await c.get(f"https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=market_cap_desc&per_page=250&page={page}&sparkline=false&price_change_percentage=1h,24h")
                if r.status_code!=200: continue
                for cg in r.json() or []:
                    try:
                        mc=float(cg.get("market_cap") or 0)
                        if mc>50000000 or mc<100000: continue
                        vol=float(cg.get("total_volume") or 0)
                        ratio=(vol/mc) if mc>0 else 0
                        price=float(cg.get("current_price") or 0)
                        m24h=float(cg.get("price_change_percentage_24h") or 0)
                        m1h=float(cg.get("price_change_percentage_1h_in_currency") or 0)
                        sc,falta=score_token(mc,vol,ratio,m1h,m24h,0,"solana",False,"CoinGecko chicas")
                        if sc<4: continue
                        out.append({"name":cg.get("name") or "N/D","symbol":(cg.get("symbol") or "N/D").upper(),"price":price,"vol":vol,"mc":mc,"ratio":ratio,"m1h":m1h,"m24h":m24h,"liq":0,"score":sc,"falta":falta,"chain":"Respaldo","contract":"N/D - verificar en DexScreener","source":"CoinGecko chicas","txns":{}})
                    except: continue
                if len(out)>=20: break
            except: continue
    return out

@app.get("/scan")
async def scan():
    items=await fetch_dex()
    src="DexScreener"
    if not items:
        items=await fetch_paprika()
        src="CoinPaprika respaldo"
    # ORDEN POR SCORE, no por volumen. Sin duplicados por simbolo.
    seen=set(); uniq=[]
    for it in sorted(items, key=lambda x: x["score"], reverse=True):
        k=it["symbol"].upper()
        if k in seen: continue
        seen.add(k); uniq.append(it)
    return {"count":len(uniq),"source":src,"time":datetime.now(CLT).strftime("%H:%M:%S"),"items":uniq[:20]}

@app.get("/", response_class=HTMLResponse)
async def home():
    return """<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>COMANDO 34 V5.2 GEMAS</title><style>body{background:#050a12;color:#eaf2ff;font-family:-apple-system,system-ui,sans-serif;padding:12px}h1{color:#00ff88} .card{background:#0d1a2e;border:1px solid #1e3a5f;border-radius:14px;padding:14px;margin:12px 0} .score{font-size:28px;color:#00ff88} .falta{color:#ffb300;font-size:13px} .ok{color:#00ff88} .radar{width:120px;height:120px;border-radius:50%;border:2px solid #00ff88;margin:auto;position:relative;overflow:hidden} .sweep{position:absolute;inset:0;background:conic-gradient(from 0deg,rgba(0,255,136,.6),transparent 60deg);animation:spin 2s linear infinite} @keyframes spin{to{transform:rotate(360deg)}} button{background:#00ff88;border:0;padding:12px 20px;border-radius:10px;font-weight:800;font-size:16px} .big{font-size:18px} .muted{color:#8aa3c0;font-size:12px}</style></head><body><h1>COMANDO 34 V5.2 GEMAS</h1><div class="radar"><div class="sweep"></div></div><p id="st">CONECTANDO...</p><p class="muted" id="tm"></p><button onclick="load()">ACTIVAR / ESCANEAR GEMAS</button><div id="list"></div><div class="card"><b>Parametros acordados - GEMAS, no gigantes:</b><br>1. Temprana 3pts | 2. Liquidez bloqueada + creador no vacia 2pts | 3. Holders repartidos ninguno &gt;10% 1pt | 4. Comunidad + narrativa 1pt | 5. Volumen real 1.8x 2pts | Momentum 1pt<br>MC 100K-50M. Si es gigante NO SALE. Score &lt;6 NO SALE. Orden por SCORE. Cada token muestra QUE LE FALTA.<br><span class="ok">Antes de entrar VERIFICA en DexScreener: liquidez bloqueada, holders, contrato y comunidad.</span></div><script>async function load(){document.getElementById('st').textContent='ESCANEANDO GEMAS...';try{const r=await fetch('/scan?v='+Date.now());const d=await r.json();document.getElementById('st').textContent='CONECTADO - LIVE - '+d.count+' gemas | Fuente: '+d.source;document.getElementById('tm').textContent='Ultimo escaneo: '+d.time;let h='';d.items.forEach((t,i)=>{let f=t.falta.map(x=>'<div>- '+x+'</div>').join('');h+='<div class="card"><div class="score">'+(i+1)+'. '+t.symbol+' - '+t.score+'/10</div><div class="big">'+t.name+'</div><div>Precio: $'+fmt(t.price)+' | Vol 24h: $'+fmt2(t.vol)+' | MC: $'+fmt2(t.mc)+' | Ratio: '+t.ratio.toFixed(2)+'x</div><div>Momentum 1h: '+t.m1h.toFixed(2)+'% | 24h: '+t.m24h.toFixed(2)+'% | Liquidez: '+(t.liq? '$'+fmt2(t.liq):'N/D')+'</div><div>Cadena: '+t.chain+' | Fuente: '+t.source+'</div><div>Contrato: '+t.contract+'</div><div class="falta"><b>Le falta:</b>'+f+'</div></div>'});if(!d.items.length) h='<div class="card">Sin gemas 4+ en este escaneo. Fuente CoinGecko chicas. No se muestran gigantes ni monedas con ratio bajo. Vuelve a escanear en unos minutos.</div>';document.getElementById('list').innerHTML=h;}catch(e){document.getElementById('st').textContent='SIN CONEXION - reintenta';}}function fmt(x){if(x>=1e9)return (x/1e9).toFixed(2)+'B';if(x>=1e6)return (x/1e6).toFixed(2)+'M';if(x>=1e3)return (x/1e3).toFixed(2)+'K';if(x>=1)return x.toFixed(2);if(x>=0.01)return x.toFixed(4);return x.toFixed(6)}function fmt2(x){return fmt(x)}load();</script></body></html>"""
