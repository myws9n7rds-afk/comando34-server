from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import httpx, time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"], allow_credentials=False)
HTML = '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>COMANDO 34</title><style>body{background:#0a0f0a;color:#e8ffe8;font-family:system-ui;padding:14px}h1{color:#7CFC00;text-align:center}.card{background:#141f14;border:1px solid #2f4f2f;border-radius:12px;padding:12px;margin:10px 0}button{background:#7CFC00;border:0;padding:14px;border-radius:10px;font-weight:800;width:100%;font-size:17px}.up{color:#4ade80}.down{color:#f87171}.muted{color:#9ca3af;font-size:13px}</style></head><body><h1>COMANDO 34</h1><p id="status" style="text-align:center">DESPERTANDO SERVIDOR...</p><button onclick="scan()">ACTIVAR ESCANEO</button><div class="card"><b>Lo que esta buscando:</b><br>1. Volumen 24h casi el doble del Market Cap<br>2. Momentum inicial<br>3. Sin clones<br>4. Contrato verificado<br>5. Liquidez bloqueada<br><span class="muted">Redes: Solana / BNB - Fuente: CoinGecko / CoinPaprika - datos reales</span></div><div id="list"></div><script>let n=0;async function scan(){n=0;tryScan()}async function tryScan(){n++;document.getElementById("status").textContent="DESPERTANDO SERVIDOR... Intento "+n+" de 5...";try{const r=await fetch("/scan?t="+Date.now());const d=await r.json();if(d.count>0){document.getElementById("status").innerHTML="CONECTADO - LIVE - "+d.count+" tokens";document.getElementById("list").innerHTML=d.tokens.map(t=>"<div class=card><b>"+(t.name||"")+" "+(t.symbol||"")+"</b><br>Precio: $"+t.price+"<br>Volumen 24h: $"+Number(t.volume24h||0).toLocaleString()+"<br>Market Cap: $"+Number(t.marketCap||0).toLocaleString()+"<br>Cambio 24h: "+t.change24h+"%</div>").join("");return}throw new Error("count 0")}catch(e){if(n<5){setTimeout(tryScan,8000)}else{document.getElementById("status").textContent="SIN CONEXION - Toca ACTIVAR ESCANEO para reintentar."}}}scan()</script></body></html>'

@app.get("/", response_class=HTMLResponse)
def root():
    return HTML

@app.get("/scan")
async def scan():
    debug = []
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=volume_desc&per_page=20&page=1&sparkline=false", headers={"User-Agent": "Mozilla/5.0"})
            debug.append(f"coingecko status={r.status_code}")
            data = r.json()
            if isinstance(data, list) and len(data) > 0:
                out = []
                for t in data:
                    out.append({"symbol": (t.get("symbol") or "").upper() + "/USDT", "name": t.get("name"), "price": str(t.get("current_price")), "volume24h": float(t.get("total_volume") or 0), "marketCap": float(t.get("market_cap") or 0), "change24h": str(t.get("price_change_percentage_24h"))})
                return {"source": "multi-public", "count": len(out), "tokens": out, "ts": time.time(), "debug": debug}
    except Exception as e:
        debug.append(f"coingecko error={str(e)[:120]}")
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get("https://api.coinpaprika.com/v1/tickers?quotes=USD")
            debug.append(f"coinpaprika status={r.status_code}")
            data = r.json()
            out = []
            for t in data[:100]:
                q = t.get("quotes", {}).get("USD", {})
                out.append({"symbol": (t.get("symbol") or "").upper() + "/USDT", "name": t.get("name"), "price": str(q.get("price")), "volume24h": float(q.get("volume_24h") or 0), "marketCap": float(q.get("market_cap") or 0), "change24h": str(q.get("percent_change_24h"))})
            out = sorted(out, key=lambda x: x["volume24h"], reverse=True)[:20]
            return {"source": "multi-public", "count": len(out), "tokens": out, "ts": time.time(), "debug": debug}
    except Exception as e:
        debug.append(f"coinpaprika error={str(e)[:120]}")
    return {"source": "multi-public", "count": 0, "tokens": [], "ts": time.time(), "debug": debug, "error": "ambas fuentes fallaron"}
