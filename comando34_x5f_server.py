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
    out = []
    debug = ""
    try:
        async with httpx.AsyncClient(timeout=20) as c:
            # Intento 1: CoinGecko
            try:
                r = await c.get("https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=volume_desc&per_page=50&page=1&sparkline=false", headers={"User-Agent": "Mozilla/5.0"})
                data = r.json()
                debug = f"gecko type={type(data).__name__} status={r.status_code}"
                if isinstance(data, list):
                    for t in data:
                        try:
                            vol = float(t.get("total_volume") or 0)
                            mc = float(t.get("market_cap") or 0)
                            if vol > 5000000:
                                out.append({"symbol": str(t.get("symbol","")).upper() + "/USDT", "name": t.get("name"), "price": str(t.get("current_price")), "volume24h": vol, "marketCap": mc, "change24h": str(t.get("price_change_percentage_24h"))})
                        except:
                            pass
            except Exception as e:
                debug = f"gecko error {e}"
            # Intento 2: si CoinGecko viene vacio, usar CoinPaprika
            if not out:
                try:
                    r2 = await c.get("https://api.coinpaprika.com/v1/tickers?limit=50", headers={"User-Agent": "Mozilla/5.0"})
                    data2 = r2.json()
                    debug += f" | paprika type={type(data2).__name__} status={r2.status_code}"
                    if isinstance(data2, list):
                        for t in data2:
                            try:
                                q = t.get("quotes", {}).get("USD", {})
                                vol = float(q.get("volume_24h") or 0)
                                mc = float(q.get("market_cap") or 0)
                                if vol > 5000000:
                                    out.append({"symbol": str(t.get("symbol","")).upper() + "/USDT", "name": t.get("name"), "price": str(q.get("price")), "volume24h": vol, "marketCap": mc, "change24h": str(q.get("percent_change_24h"))})
                            except:
                                pass
                except Exception as e:
                    debug += f" paprika error {e}"
            out = sorted(out, key=lambda x: x["volume24h"], reverse=True)[:20]
            return {"source": "multi-public", "count": len(out), "tokens": out, "debug": debug, "ts": time.time()}
    except Exception as e:
        return {"source": "multi-public", "error": str(e), "tokens": []}
