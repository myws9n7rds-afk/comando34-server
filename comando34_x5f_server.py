from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import httpx, time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'], allow_credentials=False)
HTML = '<!DOCTYPE html><html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>COMANDO 34 - 10/10</title><style>body{background:#0a0f0a;color:#e8ffe8;font-family:system-ui;padding:14px}h1{color:#7CFC00;text-align:center}button{background:#7CFC00;border:0;padding:14px;border-radius:10px;font-weight:800;width:100%;font-size:17px}.card{background:#141f14;border:1px solid #2f4f2f;border-radius:12px;padding:12px;margin:10px 0}.score{font-size:32px;font-weight:900;color:#7CFC00}.muted{color:#9ca3af;font-size:12px}.pill{display:inline-block;background:#1e3a1e;padding:4px 8px;border-radius:20px;font-size:12px;margin:2px}.warn{color:#fbbf24}.good{color:#4ade80}</style></head><body><h1>⚡ COMANDO 34 ⚡</h1><p style="text-align:center">CAZANDO LA QUE MÁS SE ACERCA AL 10/10</p><p id="status" style="text-align:center">DESPERTANDO SERVIDOR...</p><button onclick="scan()">ACTIVAR ESCANEO</button><div class="card"><b>Cómo califica:</b> No es pasa/no pasa. Es nota por cercanía. 10/10 perfecta, 8-9 muy cerca, 6-7 se acerca, menos de 6 no sale.<br><b>Prioridad con peso:</b> 1. Entrar temprano 2. Liquidez bloqueada 3. Holders repartidos 4. Comunidad + narrativa 5. Volumen real explotando. Después: contrato, sin clones, red, volumen.</div><div id="list"></div><script>let n=0;async function scan(){n=0;tryScan()}async function tryScan(){n++;document.getElementById(\'status\').textContent=\'DESPERTANDO SERVIDOR... Intento \'+n+\' de 5...\';try{const r=await fetch(\'/scan?t=\'+Date.now());const d=await r.json();if(d.count>0){document.getElementById(\'status\').innerHTML=\'✅ CONECTADO - LIVE - \'+d.count+\' candidatas - Fuente: \'+d.source;document.getElementById(\'list\').innerHTML=d.tokens.map(t=>`<div class="card"><div style="display:flex;justify-content:space-between"><b>${t.name} ${t.symbol}</b><span class="score">${t.score}/10</span></div><span class="pill">${t.chain}</span> <span class="pill">${t.source_detail||\'\'}</span><br>Precio: $${t.price}<br>Volumen 24h: $${t.volume}<br>Market Cap / FDV: $${t.marketCap}<br>Ratio Vol/MC: ${t.ratio}x<br>Momentum 1h: ${t.momentum1h}% | 24h: ${t.momentum24h}%<br>Liquidez: $${t.liquidity}<br><b>${t.verdict}</b><br><span class="warn">${t.missing||\'\'}</span><br><span class="muted">${t.note||\'\'}</span><br><span class="muted">Contrato: ${t.contract||\'no disponible\'}</span></div>`).join(\'\');return}throw new Error(\'count 0\')}catch(e){if(n<5){setTimeout(tryScan,8000)}else{document.getElementById(\'status\').textContent=\'SIN CONEXIÓN - Toca ACTIVAR ESCANEO.\'}}}scan()</script></body></html>'

def fmt(x):
    try:
        v=float(x or 0)
        if v==0: return '0'
        if v<1: return f'{v:.4f}'.rstrip('0').rstrip('.')
        if v<1000: return f'{v:.2f}'
        if v<1000000: return f'{v/1000:.1f}K'
        if v<1000000000: return f'{v/1000000:.1f}M'
        return f'{v/1000000000:.2f}B'
    except: return '0'

def score_pair(p):
    # p es un pair de DexScreener
    vol=float((p.get('volume') or {}).get('h24') or 0)
    fdv=float(p.get('fdv') or p.get('marketCap') or 0)
    liq=float((p.get('liquidity') or {}).get('usd') or 0)
    pc=(p.get('priceChange') or {})
    h1=float(pc.get('h1') or 0); h24=float(pc.get('h24') or 0)
    tx=(p.get('txns') or {}).get('h24') or {}
    buys=int(tx.get('buys') or 0); sells=int(tx.get('sells') or 0); total=buys+sells
    ratio=round(vol/fdv,2) if fdv>0 else 0
    score=0; missing=[]; good=[]
    # 1. Entrar temprano - peso alto: FDV bajo + pair joven = mas puntos (aprox por FDV)
    if fdv>0 and fdv<5000000: score+=2; good.append('temprano')
    elif fdv>0 and fdv<50000000: score+=1; good.append('temprano medio')
    else: missing.append('Ya no esta tan temprano (FDV alto)')
    # 2. Liquidez - peso alto: liquidez real presente
    if liq>=100000: score+=2; good.append('liquidez fuerte')
    elif liq>=20000: score+=1
    else: missing.append('Liquidez baja / verificar bloqueo en explorador')
    # 3. Holders repartidos - estimado por txns: muchas compras distintas = repartido (DexScreener no da holders exactos)
    if total>=500: score+=1; good.append('muchas operaciones')
    else: missing.append('Pocas operaciones - holders pueden estar concentrados')
    # 4. Comunidad/narrativa - estimado por volumen + txns
    if total>=1000 and vol>=500000: score+=1; good.append('comunidad activa')
    else: missing.append('Comunidad todavia debil')
    # 5. Volumen real explotando - ratio
    if ratio>=1.8: score+=2; good.append('volumen 1.8x+ MC')
    elif ratio>=1.0: score+=1
    else: missing.append(f'Ratio Vol/MC {ratio}x - falta para 1.8x')
    # 6. Momentum
    if h1>0 and h24>0: score+=1; good.append('momentum positivo')
    else: missing.append('Momentum no positivo en 1h y 24h')
    # 7. Contrato / sin clones - DexScreener solo muestra contrato, verificacion completa en explorador
    score_capped=min(score,10)
    if score_capped>=8: verdict='MUY CERCA - Candidata para entrar, revisar lo que falta'
    elif score_capped>=6: verdict='SE ACERCA - Mirarla con cuidado'
    else: verdict='LEJOS - No entra'
    return score_capped, ratio, verdict, ' | '.join(missing), 'Estimado: liquidez y holders son aproximados por datos de DexScreener. Verificar bloqueo y holders en explorador antes de entrar. No es consejo financiero.'

@app.get('/', response_class=HTMLResponse)
def root():
    return HTML

@app.get('/scan')
async def scan():
    out=[]; debug=[]
    # Fuente 1: DexScreener - pares nuevos Solana + BNB (Pump.fun sale aqui cuando tiene liquidez)
    for q in ['solana','bnb','pump']:
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                r=await c.get(f'https://api.dexscreener.com/latest/dex/search?q={q}', headers={'User-Agent':'Mozilla/5.0'})
                debug.append(f'dexscreener {q} status={r.status_code}')
                data=r.json()
                for p in (data.get('pairs') or [])[:30]:
                    chain=p.get('chainId','')
                    if chain not in ('solana','bsc'): continue
                    sc,ratio,verdict,missing,note=score_pair(p)
                    if sc<6: continue
                    base=p.get('baseToken') or {}
                    out.append({'name': base.get('name') or 'Sin nombre', 'symbol': (base.get('symbol') or '').upper(), 'price': fmt(p.get('priceUsd')), 'volume': fmt((p.get('volume') or {}).get('h24')), 'marketCap': fmt(p.get('fdv')), 'ratio': ratio, 'momentum1h': p.get('priceChange',{}).get('h1'), 'momentum24h': p.get('priceChange',{}).get('h24'), 'liquidity': fmt((p.get('liquidity') or {}).get('usd')), 'score': sc, 'verdict': verdict, 'missing': ('Le falta: '+missing) if missing else 'Cumple lo principal', 'note': note, 'chain': chain.upper() if chain!='bsc' else 'BNB', 'contract': base.get('address') or 'no disponible', 'source_detail': 'DexScreener'})
        except Exception as e:
            debug.append(f'dexscreener {q} error={str(e)[:100]}')
    out=sorted(out, key=lambda x: x['score'], reverse=True)[:20]
    # Respaldo: si DexScreener viene vacio, CoinGecko top volumen con nota baja honesta
    if len(out)==0:
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                r=await c.get('https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=volume_desc&per_page=10&page=1&sparkline=false', headers={'User-Agent':'Mozilla/5.0'})
                data=r.json()
                for t in data:
                    vol=float(t.get('total_volume') or 0); mc=float(t.get('market_cap') or 0); ratio=round(vol/mc,2) if mc else 0
                    sc=6 if ratio>=1.0 else 0
                    if sc<6: continue
                    out.append({'name': t.get('name'), 'symbol': (t.get('symbol') or '').upper(), 'price': fmt(t.get('current_price')), 'volume': fmt(vol), 'marketCap': fmt(mc), 'ratio': ratio, 'momentum1h': 'n/d', 'momentum24h': t.get('price_change_percentage_24h'), 'liquidity': 'n/d', 'score': sc, 'verdict': 'SE ACERCA - Respaldo CoinGecko, no es meme nueva', 'missing': 'Le falta: es moneda grande, no meme nueva / verificar Pump.fun', 'note': 'Respaldo: DexScreener vino vacio, se muestran grandes por volumen.', 'chain': 'N/D', 'contract': 'no disponible', 'source_detail': 'CoinGecko respaldo'})
        except Exception as e:
            debug.append(f'coingecko error={str(e)[:100]}')
    return {'source':'DexScreener + CoinGecko respaldo','count':len(out),'tokens':out,'ts':time.time(),'debug':debug}
