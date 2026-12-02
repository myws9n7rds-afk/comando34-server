from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx, time

app = FastAPI()
# PERMISO PARA QUE LA HERRAMIENTA PUEDA LLAMAR AL SERVIDOR DESDE CUALQUIER SITIO
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"], allow_credentials=False)

@app.get("/")
def root():
    return {"status": "ok", "service": "comando34-server"}

@app.get("/scan")
async def scan():
    debug = []
    # Intento 1: CoinGecko - top por volumen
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
    # Intento 2: CoinPaprika - respaldo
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
