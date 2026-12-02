from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import httpx, time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/")
def root():
    return {"status": "ok", "service": "comando34-server"}

@app.get("/scan")
async def scan():
    # Datos publicos de Binance - sin claves
    try:
        async with httpx.AsyncClient(timeout=15) as c:
            r = await c.get("https://api.binance.com/api/v3/ticker/24hr")
            data = r.json()
            out = []
            for t in data:
                try:
                    vol = float(t.get("quoteVolume", 0))
                    # filtro base: volumen alto
                    if vol > 5000000:
                        out.append({"symbol": t.get("symbol"), "price": t.get("lastPrice"), "volume24h": vol, "change24h": t.get("priceChangePercent")})
                except: pass
            out = sorted(out, key=lambda x: x["volume24h"], reverse=True)[:20]
            return {"source": "binance-public", "count": len(out), "tokens": out, "ts": time.time()}
    except Exception as e:
        return {"source": "binance-public", "error": str(e), "tokens": []}
