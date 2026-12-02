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
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            r = await c.get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=volume_desc&per_page=50&page=1&sparkline=false", headers={"User-Agent": "Mozilla/5.0"})
            data = r.json()
            out = []
            for t in data:
                try:
                    vol = float(t.get("total_volume") or 0)
                    mc = float(t.get("market_cap") or 0)
                    if vol > 5000000:
                        out.append({"symbol": str(t.get("symbol","")).upper() + "/USDT", "name": t.get("name"), "price": str(t.get("current_price")), "volume24h": vol, "marketCap": mc, "change24h": str(t.get("price_change_percentage_24h"))})
                except:
                    pass
            out = sorted(out, key=lambda x: x["volume24h"], reverse=True)[:20]
            return {"source": "coingecko-public", "count": len(out), "tokens": out, "ts": time.time()}
    except Exception as e:
        return {"source": "coingecko-public", "error": str(e), "tokens": []}
