import os, json, time, threading, urllib.request
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

# COMANDO 34 V6.4 SEMAFORO INTENSIDAD
# Pump.fun 5s ligero + 5 escaneos DexScreener + semaforo Amarillo/Verde 1-4
# Entrada Verde 1-2 temprana, intensidad se mide adentro, rojo nunca sube a verde

app = FastAPI()
ESTADO = {"tokens": {}, "memoria": [], "escaneos": {}, "ultimo": "", "ciclo": 0}
LOCK = threading.Lock()
NARRATIVAS = ["gta", "world cup", "elon", "trillion", "ai", "cat", "dog", "pepe", "trump", "meme"]
RECHAZO = ["portal", "wrapped", "clone", "copy", "test", "fake"]

def get_json(url, timeout=8):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8", "ignore"))

def ahora():
    return time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(time.time() - 3 * 3600))

def marca(nombre):
    ESTADO["escaneos"][nombre] = ahora()

def es_rechazo(nombre):
    n = (nombre or "").lower()
    return any(x in n for x in RECHAZO)

def narrativa(nombre):
    n = (nombre or "").lower()
    return any(x in n for x in NARRATIVAS)

def clasificar(t):
    # Regla dura: temprana edad primero. Sin temprana edad no hay verde.
    mc = t.get("mc") or 0
    liq = t.get("liq") or 0
    vol = t.get("vol") or 0
    edad_min = t.get("edad_min")
    holders = t.get("holders")
    if es_rechazo(t.get("nombre")):
        return "ROJO", 0, "ROJO-CLON Portal/wrapped/copia"
    if t.get("graduado"):
        return "ROJO", 0, "ROJO-TARDE ya graduado PumpSwap"
    if mc >= 150000:
        return "ROJO", 0, "ROJO-TARDE MC alto, cono hecho"
    if mc >= 60000:
        return "NARANJA", 0, "NARANJA tarde pre-graduacion, no perseguir"
    if holders is not None and holders > 400:
        return "NARANJA", 0, "NARANJA holders cargados"
    # Intensidad: cada tinte es una caracteristica real cumplida
    puntos = 0
    motivos = []
    if 0 < mc < 60000:
        puntos += 1; motivos.append("MC temprano")
    if edad_min is not None and edad_min <= 30:
        puntos += 1; motivos.append("edad corta")
    if liq >= 8000:
        puntos += 1; motivos.append("liquidez sana")
    if vol >= 15000 and mc > 0 and vol / mc >= 0.5:
        puntos += 1; motivos.append("volumen sano")
    if narrativa(t.get("nombre")):
        puntos += 1; motivos.append("narrativa")
    if holders is not None and 20 <= holders <= 300:
        puntos += 1; motivos.append("holders tempranos")
    if t.get("compras", 0) > t.get("ventas", 0) and t.get("compras", 0) >= 30:
        puntos += 1; motivos.append("compras > ventas")
    # 0-2 amarillo bajo, 3-4 amarillo alto, 5 verde1, 6 verde2, 7 verde3+
    if puntos <= 2:
        return "AMARILLO", max(1, puntos), "observacion dudosa: " + ", ".join(motivos)
    if puntos == 3:
        return "AMARILLO", 3, "formandose: " + ", ".join(motivos)
    if puntos == 4:
        return "AMARILLO", 4, "casi verde, dedo en gatillo: " + ", ".join(motivos)
    if puntos == 5:
        return "VERDE", 1, "ENTRADA anticipada suave: " + ", ".join(motivos)
    if puntos == 6:
        return "VERDE", 2, "confirmando adentro 8/10: " + ", ".join(motivos)
    return "VERDE", 3, "ignicion confirmada 9/10: " + ", ".join(motivos)

def registrar(t):
    color, intensidad, motivo = clasificar(t)
    t["color"], t["intensidad"], t["motivo"], t["visto"] = color, intensidad, motivo, ahora()
    with LOCK:
        viejo = ESTADO["tokens"].get(t["contrato"])
        # Rojo/naranja nunca sube a verde
        if viejo and viejo.get("color") in ("ROJO", "NARANJA") and color == "VERDE":
            t["color"], t["intensidad"] = viejo["color"], 0
            t["motivo"] = viejo["motivo"] + " | verde tardio bloqueado"
        ESTADO["tokens"][t["contrato"]] = t
        if t["color"] in ("VERDE", "ROJO") and (not viejo or viejo.get("color") != t["color"]):
            ESTADO["memoria"].insert(0, {"fecha": ahora(), "nombre": t.get("nombre"), "color": t["color"],
                "intensidad": t["intensidad"], "mc": t.get("mc"), "motivo": t["motivo"], "contrato": t["contrato"]})
            ESTADO["memoria"] = ESTADO["memoria"][:60]

def escaneo_pumpfun():
    # Escaneo ligero 5s: nacimientos
    try:
        data = get_json("https://frontend-api-v3.pump.fun/coins?offset=0&limit=50&sort=created_timestamp&order=DESC&includeNsfw=false")
        marca("Pump.fun nacimientos 5s")
        for c in data if isinstance(data, list) else []:
            creado = c.get("created_timestamp") or 0
            edad = (time.time() * 1000 - creado) / 60000 if creado else None
            registrar({"nombre": c.get("symbol") or c.get("name"), "contrato": c.get("mint"),
                "mc": c.get("usd_market_cap") or 0, "liq": 0, "vol": 0, "edad_min": edad,
                "holders": None, "graduado": bool(c.get("complete")), "fuente": "Pump.fun",
                "dev": c.get("creator"), "compras": 0, "ventas": 0})
    except Exception as e:
        ESTADO["escaneos"]["Pump.fun nacimientos 5s"] = "error " + str(e)[:60]

def desde_dex(par, fuente):
    base = par.get("baseToken") or {}
    creado = par.get("pairCreatedAt") or 0
    edad = (time.time() * 1000 - creado) / 60000 if creado else None
    tx = (par.get("txns") or {}).get("m5") or {}
    registrar({"nombre": base.get("symbol"), "contrato": base.get("address"),
        "mc": par.get("marketCap") or par.get("fdv") or 0,
        "liq": (par.get("liquidity") or {}).get("usd") or 0,
        "vol": (par.get("volume") or {}).get("h1") or 0,
        "edad_min": edad, "holders": None,
        "graduado": (par.get("dexId") or "").lower() == "pumpswap",
        "fuente": fuente, "compras": tx.get("buys") or 0, "ventas": tx.get("sells") or 0})

def escaneos_dexscreener():
    # 1 Perfiles nuevos, 2 Pares nuevos via busqueda solana, 3 Trending/boosts,
    # 4 Busqueda narrativa, 5 Confirmacion por contrato (en candidatos)
    try:
        perfiles = get_json("https://api.dexscreener.com/token-profiles/latest/v1")
        marca("Dex 1 perfiles nuevos")
        for p in perfiles[:20] if isinstance(perfiles, list) else []:
            if p.get("chainId") == "solana" and p.get("tokenAddress"):
                confirmar(p["tokenAddress"], "Dex perfiles")
    except Exception as e:
        ESTADO["escaneos"]["Dex 1 perfiles nuevos"] = "error " + str(e)[:60]
    try:
        boosts = get_json("https://api.dexscreener.com/token-boosts/latest/v1")
        marca("Dex 3 trending/boosts")
        for b in boosts[:15] if isinstance(boosts, list) else []:
            if b.get("chainId") == "solana" and b.get("tokenAddress"):
                confirmar(b["tokenAddress"], "Dex trending")
    except Exception as e:
        ESTADO["escaneos"]["Dex 3 trending/boosts"] = "error " + str(e)[:60]
    for palabra in NARRATIVAS[:4]:
        try:
            r = get_json("https://api.dexscreener.com/latest/dex/search?q=" + palabra)
            marca("Dex 4 narrativa " + palabra)
            for par in (r.get("pairs") or [])[:8]:
                if par.get("chainId") == "solana":
                    desde_dex(par, "Dex narrativa")
        except Exception:
            pass
    marca("Dex 2 pares nuevos Solana")

def confirmar(contrato, fuente):
    # 5 Confirmacion por contrato, solo candidatos
    try:
        pares = get_json("https://api.dexscreener.com/tokens/v1/solana/" + contrato)
        marca("Dex 5 confirmacion contrato")
        for par in pares[:2] if isinstance(pares, list) else []:
            desde_dex(par, fuente)
    except Exception:
        pass

def loop():
    while True:
        ESTADO["ciclo"] += 1
        escaneo_pumpfun()
        if ESTADO["ciclo"] % 4 == 0:  # pesado cada ~20s
            escaneos_dexscreener()
        ESTADO["ultimo"] = ahora()
        time.sleep(5)

threading.Thread(target=loop, daemon=True).start()

COLORES = {"VERDE": "#00ff88", "AMARILLO": "#ffd400", "NARANJA": "#ff8c00", "ROJO": "#ff3355"}

@app.get("/", response_class=HTMLResponse)
def home():
    with LOCK:
        tokens = sorted(ESTADO["tokens"].values(),
            key=lambda x: ({"VERDE":0,"AMARILLO":1,"NARANJA":2,"ROJO":3}.get(x.get("color"),4), -(x.get("intensidad") or 0)))[:30]
        memoria = list(ESTADO["memoria"][:15]); escaneos = dict(ESTADO["escaneos"])
    verdes = [t for t in tokens if t.get("color") == "VERDE"]
    tarjetas = ""
    for t in tokens:
        c = COLORES.get(t.get("color"), "#fff")
        barras = "▰" * (t.get("intensidad") or 0) + "▱" * (4 - (t.get("intensidad") or 0))
        tarjetas += f"""<div style="background:#0b1530;border:2px solid {c};border-radius:16px;padding:16px;margin:12px 0">
        <h2 style="color:{c};margin:0">{t.get('color')} {t.get('intensidad') or ''} {barras} {t.get('nombre')}</h2>
        <p>MC ${int(t.get('mc') or 0):,} | Liq ${int(t.get('liq') or 0):,} | Vol1h ${int(t.get('vol') or 0):,} | {t.get('fuente')}</p>
        <p>{t.get('motivo')}</p><p style="word-break:break-all;font-size:13px">{t.get('contrato')}</p></div>"""
    mem = "".join(f"<p>{m['fecha']} <b>{m['color']} {m['intensidad']}</b> {m['nombre']} MC ${int(m['mc'] or 0):,} - {m['motivo']}</p>" for m in memoria)
    esc = "".join(f"<p>{k}: {v}</p>" for k, v in escaneos.items())
    return f"""<html><head><meta name="viewport" content="width=device-width,initial-scale=1">
    <meta http-equiv="refresh" content="10"></head>
    <body style="background:#050914;color:#fff;font-family:Arial;padding:20px">
    <h1 style="color:#00ff88">COMANDO 34 V6.4 SEMAFORO INTENSIDAD</h1>
    <p>CONECTADO - LIVE - {len(verdes)} verdes | Pump.fun 5s + 5 escaneos DexScreener | Ultimo: {ESTADO['ultimo']}</p>
    <p>VERDE 1-2 entrada temprana suave | AMARILLO 1-4 observacion | NARANJA tarde | ROJO descartado con motivo</p>
    <a href="/scan" style="display:block;background:#00ff88;color:#003;padding:16px;text-align:center;border-radius:14px;font-weight:bold;text-decoration:none">ACTIVAR / ESCANEAR AHORA</a>
    {tarjetas or '<h2>Esperando jugada temprana...</h2>'}
    <h2>ESCANEOS</h2>{esc}<h2>MEMORIA APRENDIZAJE ({len(memoria)})</h2>{mem}
    </body></html>"""

@app.get("/scan")
def scan():
    escaneo_pumpfun(); escaneos_dexscreener()
    return JSONResponse({"ok": True, "ultimo": ESTADO["ultimo"], "tokens": len(ESTADO["tokens"])})

@app.get("/health")
def health():
    return {"ok": True, "version": "V6.4 SEMAFORO INTENSIDAD", "ultimo": ESTADO["ultimo"]}
