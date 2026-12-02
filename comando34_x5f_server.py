from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
import httpx, time

app = FastAPI()
app.add_middleware(CORSMiddleware, allow_origins=['*'], allow_methods=['*'], allow_headers=['*'], allow_credentials=False)

def fmt(x):
    try:
        x = float(x)
    except:
        return 'N/D'
    if x == 0:
        return '0'
    a = abs(x)
    if a >= 1000000000:
        return f'{x/1000000000:.2f}B'
    if a >= 1000000:
        return f'{x/1000000:.2f}M'
    if a >= 1000:
        return f'{x/1000:.1f}K'
    if a >= 100:
        return f'{x:.2f}'
    if a >= 1:
        return f'{x:.2f}'
    if a >= 0.01:
        return f'{x:.4f}'
    return f'{x:.6f}'

def score_pair(p):
    v = 0
    missing = []
    try:
        vol = float((p.get('volume') or {}).get('h24') or 0)
    except:
        vol = 0
    try:
        fdv = float(p.get('fdv') or p.get('marketCap') or 0)
    except:
        fdv = 0
    try:
        liq = float((p.get('liquidity') or {}).get('usd') or 0)
    except:
        liq = 0
    pc = p.get('priceChange') or {}
    try:
        m1 = float(pc.get('h1') or 0)
    except:
        m1 = 0
    try:
        m24 = float(pc.get('h24') or 0)
    except:
        m24 = 0
    tx = p.get('txns') or {}
    h24 = tx.get('h24') or {}
    try:
        buys = int(h24.get('buys') or 0)
        sells = int(h24.get('sells') or 0)
    except:
        buys = sells = 0
    total_tx = buys + sells
    ratio = (vol / fdv) if fdv > 0 else 0
    # 1. Entrar temprano - FDV bajo (max 3 pts)
    if fdv > 0 and fdv < 2000000:
        v += 3
    elif fdv > 0 and fdv < 10000000:
        v += 2
    elif fdv > 0 and fdv < 50000000:
        v += 1
    else:
        missing.append('Ya no esta tan temprano (FDV alto)')
    # 2. Liquidez (max 2 pts)
    if liq >= 100000:
        v += 2
    elif liq >= 30000:
        v += 1
    else:
        missing.append('Liquidez baja / verificar bloqueo en explorador')
    # 3. Holders repartidos - proxy operaciones (max 2 pts)
    if total_tx >= 1000:
        v += 2
    elif total_tx >= 300:
        v += 1
    else:
        missing.append('Pocas operaciones - holders pueden estar concentrados')
    # 4. Comunidad + narrativa - momentum + operaciones (max 1 pt)
    if m24 > 10 and total_tx >= 300:
        v += 1
    else:
        missing.append('Comunidad todavia debil')
    # 5. Volumen real explotando - ratio (max 2 pts)
    if ratio >= 1.8:
        v += 2
    elif ratio >= 1.0:
        v += 1
    else:
        missing.append(f'Ratio Vol/MC {ratio:.2f}x - falta para 1.8x')
    if m1 <= 0 and m24 <= 0:
        missing.append('Momentum no positivo en 1h y 24h')
    if v >= 10:
        verdict = '10/10 PERFECTA - Candidata fuerte'
    elif v >= 8:
        verdict = 'MUY CERCA - Candidata para entrar, revisar lo que falta'
    elif v >= 6:
        verdict = 'SE ACERCA - Vigilar, todavia le falta'
    else:
        verdict = 'LEJOS - No entra'
    note = 'Falta: ' + ' | '.join(missing) if missing else 'Cumple todos los parametros visibles. Verificar contrato y liquidez bloqueada en explorador antes de entrar.'
    return v, ratio, verdict, ' | '.join(missing), note, m1, m24, total_tx, vol, fdv, liq

HTML = """<!DOCTYPE html><html lang='es'><head><meta charset='utf-8'><meta name='viewport' content='width=device-width,initial-scale=1'><title>COMANDO 34 - RADAR V4</title><style>
body{background:#030703;color:#e8ffe8;font-family:system-ui;padding:12px;max-width:560px;margin:0 auto}
.top{background:linear-gradient(180deg,#122a12,#030703);border:1px solid #2f4f2f;border-radius:18px;padding:16px;text-align:center}
h1{color:#7CFC00;margin:4px 0;font-size:30px;letter-spacing:2px}
.ver{font-size:12px;color:#9ca3af}
.radar{width:210px;height:210px;border-radius:50%;margin:14px auto;position:relative;background:radial-gradient(circle,#0a1f0a 0%,#030703 70%);border:2px solid #2f4f2f;overflow:hidden}
.radar:before{content:'';position:absolute;inset:0;border-radius:50%;background:repeating-radial-gradient(circle,transparent 0 32px,rgba(124,252,0,.12) 33px 34px)}
.radar:after{content:'';position:absolute;left:50%;top:50%;width:50%;height:2px;background:linear-gradient(90deg,#7CFC00,transparent);transform-origin:left center;animation:sweep 3s linear infinite}
@keyframes sweep{from{transform:rotate(0deg)}to{transform:rotate(360deg)}}
.dot{position:absolute;width:10px;height:10px;border-radius:50%;background:#7CFC00;box-shadow:0 0 12px #7CFC00;animation:blink 1.2s infinite}
@keyframes blink{0%,100%{opacity:1}50%{opacity:.2}}
button{background:#7CFC00;border:0;padding:15px;border-radius:12px;font-weight:900;width:100%;font-size:18px;color:#000}
.card{background:#101c10;border:1px solid #2f4f2f;border-radius:14px;padding:13px;margin:12px 0}
.score{font-size:34px;font-weight:900;color:#7CFC00}
.pill{display:inline-block;background:#1e3a1e;padding:4px 9px;border-radius:20px;font-size:12px;margin:2px}
.muted{color:#9ca3af;font-size:12px}.warn{color:#fbbf24}.good{color:#4ade80}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin-top:8px}.box{background:#0a150a;border:1px solid #234023;border-radius:10px;padding:8px;font-size:13px}.box b{display:block;color:#9ca3af;font-size:11px}
.bar{height:10px;background:#222;border-radius:20px;overflow:hidden}.fill{height:100%;background:#7CFC00}
</style></head><body>
<div class='top'><h1>COMANDO 34</h1><div>CAZANDO LA QUE MAS SE ACERCA AL 10/10</div><div class='ver'>V4.3 CON HEADERS + COINPAPRIKA - Si ves V4.3 CON HEADERS + COINPAPRIKA es el nuevo. Si no lo ves, es cache viejo.</div>
<div class='radar'><div class='dot' style='left:30%;top:35%'></div><div class='dot' style='left:62%;top:28%'></div><div class='dot' style='left:55%;top:62%'></div><div class='dot' style='left:38%;top:68%'></div></div>
<div id='status'>DESPERTANDO SERVIDOR...</div><p></p><button onclick='scan()'>ACTIVAR ESCANEO</button></div>
<div class='card'><b>Parametros acordados - Como califica:</b><br>1. Entrar temprano (FDV bajo) - 3 pts<br>2. Liquidez bloqueada / alta - 2 pts<br>3. Holders repartidos (operaciones altas) - 2 pts<br>4. Comunidad + narrativa (momentum) - 1 pt<br>5. Volumen real explotando - Ratio Vol/MC 1.8x o mas - 2 pts<br>Total 10 pts. 10 perfecta, 8-9 muy cerca, 6-7 se acerca, menos de 6 no sale. Ordenado por nota, no por volumen.</div>
<div id='list'></div>
<script>
let n=0;
async function scan(){n=0;tryScan()}
async function tryScan(){
 n++;
 document.getElementById('status').textContent='DESPERTANDO SERVIDOR... Intento '+n+' de 12 - Render tarda hasta 50s en despertar, no cierres tarda 10-20s, no cierres la pagina...';
 try{
  const r=await fetch('/scan?t='+Date.now());
  const d=await r.json();
  if(d.count>0){
   document.getElementById('status').innerHTML='CONECTADO - LIVE - '+d.count+' candidatas - Fuente: '+d.source+'<br><span style="font-size:12px;color:#9ca3af">Actualizado: '+new Date().toLocaleTimeString()+'</span>';
   document.getElementById('list').innerHTML=d.tokens.map(t=>'<div class="card"><div style="display:flex;justify-content:space-between"><b>'+t.name+' '+t.symbol+'</b><span class="score">'+t.score+'/10</span></div><span class="pill">'+t.chain+'</span> <span class="pill">'+(t.source_detail||'')+'</span><div class="bar"><div class="fill" style="width:'+(t.score*10)+'%"></div></div><div class="grid"><div class="box"><b>Precio</b>$'+t.price+'</div><div class="box"><b>Volumen 24h</b>$'+t.volume+'</div><div class="box"><b>Market Cap / FDV</b>$'+t.marketCap+'</div><div class="box"><b>Ratio Vol/MC</b>'+t.ratio+'x</div><div class="box"><b>Momentum 1h</b>'+t.momentum1h+'%</div><div class="box"><b>Momentum 24h</b>'+t.momentum24h+'%</div><div class="box"><b>Liquidez</b>$'+t.liquidity+'</div><div class="box"><b>Operaciones 24h</b>'+t.txns+'</div></div><p><b>'+t.verdict+'</b><br><span class="warn">'+(t.missing||'')+'</span><br><span class="muted">'+(t.note||'')+'</span><br><span class="muted">Contrato: '+(t.contract||'no disponible')+'</span></p></div>').join('');
   return;
  }
  document.getElementById('status').innerHTML='CONECTADO - LIVE - 0 pasaron el filtro 6/10 - Fuente: '+d.source+'<br><span style="font-size:12px;color:#9ca3af">Debug: '+(d.debug||[]).join(' | ')+'</span>';return;
 }catch(e){
  if(n<12){setTimeout(tryScan,5000)}else{document.getElementById('status').textContent='SIN CONEXION - Toca ACTIVAR ESCANEO.'}
 }
}
scan();
</script></body></html>"""

@app.get('/', response_class=HTMLResponse)
def root():
    return HTML

@app.get('/scan')
async def scan():
    out = []
    debug = []
    try:
        async with httpx.AsyncClient(timeout=10, headers={'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15', 'Accept': 'application/json'}) as c:
            r = await c.get('https://api.dexscreener.com/latest/dex/search?q=solana')
            data = r.json()
            pairs = data.get('pairs') or []
            debug.append(f'dex pairs={len(pairs)}')
            seen=set()
            for p in pairs[:30]:
                if (p.get('chainId') or '') not in ('solana', 'bsc'):
                    continue
                sc, ratio, verdict, missing, note, m1, m24, tx, vol, fdv, liq = score_pair(p)
                if sc < 6:
                    continue
                base = p.get('baseToken') or {}
                addr = base.get('address') or ''
                if addr in seen:
                    continue
                if addr:
                    seen.add(addr)
                out.append({'name': base.get('name') or 'N/D', 'symbol': base.get('symbol') or '', 'chain': p.get('chainId') or 'N/D', 'price': fmt(p.get('priceUsd') or 0), 'volume': fmt(vol), 'marketCap': fmt(fdv), 'ratio': round(ratio, 2), 'momentum1h': m1, 'momentum24h': m24, 'liquidity': fmt(liq), 'txns': tx, 'score': sc, 'verdict': verdict, 'missing': missing, 'note': note, 'contract': base.get('address') or 'no disponible', 'source_detail': 'DexScreener LIVE'})
            out.sort(key=lambda x: x['score'], reverse=True)
    except Exception as e:
        debug.append(f'dex error={str(e)[:100]}')
    if not out:
        try:
            async with httpx.AsyncClient(timeout=10, headers={'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15', 'Accept': 'application/json'}) as c:
                r = await c.get('https://api.coingecko.com/api/v3/coins/markets?vs_currency=usd&order=volume_desc&per_page=10&page=1&sparkline=false&price_change_percentage=1h,24h')
                arr = r.json()
                debug.append(f'coingecko={len(arr) if isinstance(arr, list) else 0}')
                if isinstance(arr, list):
                    for cg in arr:
                        vol = float(cg.get('total_volume') or 0)
                        mc = float(cg.get('market_cap') or 0)
                        ratio = (vol / mc) if mc > 0 else 0
                        sc = 6
                        if ratio >= 1.8:
                            sc = 8
                        elif ratio >= 1.0:
                            sc = 7
                        out.append({'name': cg.get('name') or 'N/D', 'symbol': (cg.get('symbol') or '').upper(), 'chain': 'N/D', 'price': fmt(cg.get('current_price') or 0), 'volume': fmt(vol), 'marketCap': fmt(mc), 'ratio': round(ratio, 2), 'momentum1h': round(float(cg.get('price_change_percentage_1h_in_currency') or 0), 2), 'momentum24h': round(float(cg.get('price_change_percentage_24h') or 0), 2), 'liquidity': 'N/D', 'txns': 'N/D', 'score': sc, 'verdict': 'SE ACERCA - Respaldo CoinGecko (sin DexScreener)', 'missing': 'DexScreener no respondio, dato de respaldo', 'note': 'Verificar contrato y liquidez en explorador antes de entrar.', 'contract': 'no disponible', 'source_detail': 'CoinGecko respaldo'})
        except Exception as e:
            debug.append(f'coingecko error={str(e)[:100]}')
    if not out:
        try:
            async with httpx.AsyncClient(timeout=10, headers={'User-Agent': 'Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15', 'Accept': 'application/json'}) as c:
                r = await c.get('https://api.coinpaprika.com/v1/tickers?limit=20')
                arr = r.json()
                debug.append(f'coinpaprika={len(arr) if isinstance(arr, list) else 0}')
                if isinstance(arr, list):
                    for cp in arr:
                        q = cp.get('quotes') or {}
                        usd = q.get('USD') or {}
                        vol = float(usd.get('volume_24h') or 0)
                        mc = float(usd.get('market_cap') or 0)
                        ratio = (vol / mc) if mc > 0 else 0
                        sc = 6
                        if ratio >= 1.8:
                            sc = 8
                        elif ratio >= 1.0:
                            sc = 7
                        out.append({'name': cp.get('name') or 'N/D', 'symbol': (cp.get('symbol') or '').upper(), 'chain': 'N/D', 'price': fmt(usd.get('price') or 0), 'volume': fmt(vol), 'marketCap': fmt(mc), 'ratio': round(ratio, 2), 'momentum1h': round(float(usd.get('percent_change_1h') or 0), 2), 'momentum24h': round(float(usd.get('percent_change_24h') or 0), 2), 'liquidity': 'N/D', 'txns': 'N/D', 'score': sc, 'verdict': 'SE ACERCA - Respaldo CoinPaprika', 'missing': 'DexScreener y CoinGecko bloquearon Render, dato de respaldo', 'note': 'Verificar contrato y liquidez en explorador antes de entrar.', 'contract': 'no disponible', 'source_detail': 'CoinPaprika respaldo'})
        except Exception as e:
            debug.append(f'coinpaprika error={str(e)[:100]}')
    return {'source': 'DexScreener + CoinGecko respaldo', 'count': len(out), 'tokens': out, 'ts': time.time(), 'debug': debug}
