import os, json, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

def get(u):
    try:
        r = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        return json.loads(urllib.request.urlopen(r, timeout=8).read())
    except Exception:
        return None

def scan():
    addrs = []
    for u in ["https://api.dexscreener.com/token-profiles/latest/v1", "https://api.dexscreener.com/token-boosts/latest/v1"]:
        d = get(u) or []
        for x in d:
            if x.get("chainId") == "solana" and x.get("tokenAddress") not in addrs:
                addrs.append(x["tokenAddress"])
    out = []
    now = time.time() * 1000
    for i in range(0, min(len(addrs), 60), 30):
        d = get("https://api.dexscreener.com/latest/dex/tokens/" + ",".join(addrs[i:i+30])) or {}
        for p in d.get("pairs") or []:
            if p.get("chainId") != "solana":
                continue
            mc = p.get("marketCap") or p.get("fdv") or 0
            liq = (p.get("liquidity") or {}).get("usd") or 0
            v = p.get("volume") or {}
            v5 = v.get("m5") or 0
            v1 = v.get("h1") or 0
            tx = (p.get("txns") or {}).get("m5") or {}
            buys = tx.get("buys") or 0
            sells = tx.get("sells") or 0
            age = max(0, (now - (p.get("pairCreatedAt") or now)) / 60000)
            ratio = (v1 / mc) if mc else 99
            score = 0
            why = []
            if age <= 5:
                score += 2; why.append(f"edad {age:.0f}m temprana")
            elif age <= 30:
                score += 1; why.append(f"edad {age:.0f}m")
            else:
                why.append(f"edad {age:.0f}m tarde")
            if 1000 <= mc <= 30000:
                score += 2; why.append(f"MC ${mc:,.0f} temprano")
            elif mc > 100000:
                score -= 2; why.append(f"MC ${mc:,.0f} tarde")
            if liq >= 3000:
                score += 2; why.append(f"liquidez ${liq:,.0f}")
            elif liq > 0:
                score += 1; why.append(f"liquidez baja ${liq:,.0f}")
            else:
                why.append("liquidez $0")
            if v5 > 500:
                score += 2; why.append(f"vol5m ${v5:,.0f} vivo")
            elif v5 > 50:
                score += 1; why.append(f"vol5m ${v5:,.0f}")
            else:
                why.append(f"vol5m ${v5:,.0f} muerto")
            if buys > sells and buys >= 5:
                score += 1; why.append(f"compras {buys} vs ventas {sells}")
            if ratio > 11:
                score -= 4; why.append(f"vol {ratio:.0f}x MC lavado")
            elif ratio > 5:
                score -= 2; why.append(f"vol {ratio:.0f}x MC sospechoso")
            if liq == 0:
                score = min(score, 3)
            if liq == 0 and ratio > 5:
                score = min(score, 1)
            score = max(0, min(10, score))
            if score >= 8 and age <= 15 and liq > 0:
                color, inten = "VERDE", 2
            elif score >= 7:
                color, inten = "AMARILLO", 4
            elif score >= 5:
                color, inten = "AMARILLO", 3
            elif score >= 4:
                color, inten = "AMARILLO", 2
            elif score >= 3:
                color, inten = "AMARILLO", 1
            elif age > 60 or mc > 150000:
                color, inten = "NARANJA", 1
            else:
                color, inten = "ROJO", 1
            out.append({"t": (p.get("baseToken") or {}).get("symbol", "?"), "c": (p.get("baseToken") or {}).get("address", ""), "mc": mc, "liq": liq, "v5": v5, "v1": v1, "buys": buys, "sells": sells, "age": round(age), "score": score, "color": color, "inten": inten, "why": ", ".join(why)})
    seen = {}
    for x in out:
        if x["c"] not in seen or x["v5"] > seen[x["c"]]["v5"]:
            seen[x["c"]] = x
    out = sorted(seen.values(), key=lambda x: -x["score"])
    return {"ok": True, "ts": int(time.time()), "revisados": len(addrs), "descartados": sum(1 for x in out if x["color"] in ("ROJO", "NARANJA")), "observacion": sum(1 for x in out if x["color"] == "AMARILLO"), "verdes": sum(1 for x in out if x["color"] == "VERDE"), "tokens": out[:30]}

HTML = """<!doctype html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>COMANDO 34 V6.5.1 ARMA MORTAL</title>
<style>
* { box-sizing: border-box; }
body { margin: 0; background: #03130a; color: #e7fff0; font-family: system-ui, -apple-system, "Segoe UI", sans-serif; }
header { display: flex; align-items: center; gap: 14px; padding: 16px; border-bottom: 2px solid #14532d; background: #072416; }
#radar { width: 104px; height: 104px; flex: 0 0 auto; }
h1 { margin: 0; font-size: 30px; line-height: 1.05; letter-spacing: 1px; }
h1 .ver { color: #4ade80; }
h1 .arma { display: block; color: #facc15; font-size: 20px; letter-spacing: 4px; margin-top: 4px; }
#feedback { margin: 14px 16px 0; padding: 13px 14px; border: 2px solid #14532d; border-radius: 12px; background: #0a2f1c; font-weight: 700; overflow-wrap: anywhere; }
#feedback.ok { border-color: #22c55e; color: #bbf7d0; }
#feedback.err { border-color: #ef4444; color: #fecaca; }
.controls { display: flex; gap: 10px; padding: 14px 16px 4px; }
.controls button { flex: 1; min-height: 64px; border: 0; border-radius: 14px; font-size: 19px; font-weight: 900; letter-spacing: 1px; cursor: pointer; }
#activar { background: #facc15; color: #1a1400; }
#activar.on { background: #ef4444; color: #fff; }
#escanear { background: #22c55e; color: #02120a; }
#escanear:disabled { opacity: .55; }
#resumen { padding: 10px 16px 0; color: #9fd8b4; font-weight: 700; overflow-wrap: anywhere; }
main { display: grid; gap: 12px; padding: 14px 16px 28px; }
.card { background: #072416; border: 2px solid #14532d; border-left-width: 10px; border-radius: 16px; padding: 14px; cursor: pointer; }
.card .top { display: flex; align-items: center; gap: 10px; }
.dot { width: 24px; height: 24px; border-radius: 50%; flex: 0 0 auto; box-shadow: 0 0 14px currentColor; }
.sym { font-size: 26px; font-weight: 900; overflow-wrap: anywhere; }
.color { font-weight: 900; letter-spacing: 1px; }
.score { margin-left: auto; font-size: 30px; font-weight: 900; white-space: nowrap; }
.score small { font-size: 15px; color: #9fd8b4; }
.bars { display: flex; gap: 5px; margin: 12px 0; }
.bars span { height: 14px; flex: 1; border-radius: 4px; background: #123d26; }
.datos { display: grid; grid-template-columns: 1fr 1fr; gap: 6px 14px; color: #c9f5d8; font-size: 16px; }
.datos b { color: #fff; }
.why { margin-top: 10px; color: #9fd8b4; overflow-wrap: anywhere; }
.contrato { margin-top: 12px; padding: 10px; background: #03130a; border: 1px solid #14532d; border-radius: 10px; font-family: ui-monospace, Menlo, Consolas, monospace; font-size: 14px; overflow-wrap: anywhere; }
.copiar { width: 100%; min-height: 54px; margin-top: 10px; border: 0; border-radius: 12px; background: #22c55e; color: #02120a; font-size: 18px; font-weight: 900; letter-spacing: 1px; cursor: pointer; }
#ficha { margin: 0 16px 30px; padding: 16px; background: #0a2f1c; border: 2px solid #22c55e; border-radius: 16px; }
#ficha h2 { margin: 0 0 4px; font-size: 28px; overflow-wrap: anywhere; }
#ficha h3 { margin: 18px 0 6px; color: #4ade80; letter-spacing: 2px; font-size: 16px; }
#ficha p { margin: 0; font-size: 17px; line-height: 1.45; overflow-wrap: anywhere; }
.cerrar { width: 100%; min-height: 50px; margin-top: 18px; border: 2px solid #14532d; border-radius: 12px; background: transparent; color: #e7fff0; font-size: 16px; font-weight: 900; cursor: pointer; }
.vacio { color: #9fd8b4; font-weight: 700; padding: 8px 2px; }
</style>
</head>
<body>
<header>
<canvas id="radar" width="140" height="140"></canvas>
<h1>COMANDO 34 <span class="ver">V6.5.1</span><span class="arma">ARMA MORTAL</span></h1>
</header>
<div id="feedback">Listo. Pulsa ESCANEAR AHORA o ACTIVAR.</div>
<div class="controls">
<button id="activar" onclick="toggleAuto()">ACTIVAR</button>
<button id="escanear" onclick="escanear()">ESCANEAR AHORA</button>
</div>
<div id="resumen"></div>
<main id="cards"><div class="vacio">Sin escaneo todavía.</div></main>
<section id="ficha" hidden></section>
<script>
var datos = [];
var auto = null;
var angulo = 0;
var COLORES = { VERDE: "#22c55e", AMARILLO: "#facc15", NARANJA: "#fb923c", ROJO: "#ef4444" };
function feedback(msg, clase) {
    var f = document.getElementById("feedback");
    f.textContent = msg;
    f.className = clase || "";
}
function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
}
function fmt(n) {
    return "$" + Math.round(n || 0).toLocaleString("en-US");
}
function dibujarRadar() {
    var cv = document.getElementById("radar");
    var ctx = cv.getContext("2d");
    var cx = 70, cy = 70;
    ctx.clearRect(0, 0, 140, 140);
    ctx.strokeStyle = "#22c55e";
    ctx.lineWidth = 2;
    var radios = [66, 48, 30, 12];
    for (var i = 0; i < radios.length; i++) {
        ctx.beginPath();
        ctx.arc(cx, cy, radios[i], 0, Math.PI * 2);
        ctx.stroke();
    }
    ctx.beginPath();
    ctx.moveTo(cx - 66, cy); ctx.lineTo(cx + 66, cy);
    ctx.moveTo(cx, cy - 66); ctx.lineTo(cx, cy + 66);
    ctx.stroke();
    var grad = ctx.createConicGradient ? null : null;
    ctx.strokeStyle = "#4ade80";
    ctx.lineWidth = 4;
    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(cx + 66 * Math.cos(angulo), cy + 66 * Math.sin(angulo));
    ctx.stroke();
    for (var j = 0; j < datos.length; j++) {
        var a = ((j * 137) % 360) * Math.PI / 180;
        var r = 14 + ((j * 29) % 48);
        ctx.fillStyle = COLORES[datos[j].color] || "#fff";
        ctx.beginPath();
        ctx.arc(cx + r * Math.cos(a), cy + r * Math.sin(a), 4, 0, Math.PI * 2);
        ctx.fill();
    }
    angulo += 0.06;
}
setInterval(dibujarRadar, 50);
function barras(x) {
    var hex = COLORES[x.color] || "#fff";
    var h = "";
    for (var i = 1; i <= 4; i++) {
        h += '<span style="background:' + (i <= x.inten ? hex : "#123d26") + '"></span>';
    }
    return h;
}
function render(d) {
    datos = d.tokens || [];
    var hora = new Date((d.ts || 0) * 1000).toLocaleTimeString();
    document.getElementById("resumen").textContent =
        "Revisados " + d.revisados + " · Verdes " + d.verdes +
        " · Observación " + d.observacion + " · Descartados " + d.descartados +
        " · " + hora;
    if (!datos.length) {
        document.getElementById("cards").innerHTML = '<div class="vacio">Ningún token en este escaneo. Vuelve a escanear.</div>';
        return;
    }
    var h = "";
    for (var i = 0; i < datos.length; i++) {
        var x = datos[i];
        var hex = COLORES[x.color] || "#fff";
        h += '<article class="card" style="border-left-color:' + hex + '" onclick="abrirFicha(' + i + ')">';
        h += '<div class="top"><span class="dot" style="background:' + hex + ';color:' + hex + '"></span>';
        h += '<span class="sym">' + esc(x.t) + '</span>';
        h += '<span class="color" style="color:' + hex + '">' + esc(x.color) + "</span>";
        h += '<span class="score">' + x.score + "<small>/10</small></span></div>";
        h += '<div class="bars">' + barras(x) + "</div>";
        h += '<div class="datos">';
        h += "<span>MC <b>" + fmt(x.mc) + "</b></span>";
        h += "<span>Liquidez <b>" + fmt(x.liq) + "</b></span>";
        h += "<span>Vol 5m <b>" + fmt(x.v5) + "</b></span>";
        h += "<span>Edad <b>" + x.age + "m</b></span>";
        h += "<span>Compras <b>" + x.buys + "</b></span>";
        h += "<span>Ventas <b>" + x.sells + "</b></span>";
        h += "</div>";
        h += '<div class="why">' + esc(x.why) + "</div>";
        h += '<div class="contrato">' + esc(x.c) + "</div>";
        h += '<button class="copiar" onclick="event.stopPropagation();copiarContrato(' + i + ')">COPIAR CONTRATO</button>';
        h += "</article>";
    }
    document.getElementById("cards").innerHTML = h;
}
function copiarContrato(i) {
    var texto = datos[i].c;
    var ta = document.createElement("textarea");
    ta.value = texto;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.focus();
    ta.select();
    var ok = false;
    try { ok = document.execCommand("copy"); } catch (e) { ok = false; }
    document.body.removeChild(ta);
    if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(texto).catch(function () {});
    }
    feedback(ok ? "Contrato de " + datos[i].t + " copiado completo." : "No se pudo copiar. Mantén pulsado el contrato para copiarlo.", ok ? "ok" : "err");
}
function veredicto(x) {
    if (x.color === "VERDE") return "VERDE. Score " + x.score + "/10, temprano y con liquidez. Es el perfil que busca el radar; revisa la ficha antes de entrar.";
    if (x.color === "AMARILLO") return "AMARILLO. Score " + x.score + "/10. En observación: hay señales, pero falta confirmación.";
    if (x.color === "NARANJA") return "NARANJA. Score " + x.score + "/10. Tarde o ya grande; el tren probablemente ya salió.";
    return "ROJO. Score " + x.score + "/10. Descartado por el radar.";
}
function posibilidades(x) {
    if (x.score >= 8) return "Altas según el score (" + x.score + "/10): edad " + x.age + "m, liquidez " + fmt(x.liq) + " y volumen 5m de " + fmt(x.v5) + ".";
    if (x.score >= 5) return "Medias según el score (" + x.score + "/10). Puede mejorar si el volumen 5m sube y las compras superan a las ventas.";
    return "Bajas según el score (" + x.score + "/10). Necesitaría un cambio fuerte de volumen y liquidez para subir.";
}
function riesgo(x) {
    var r = [];
    if (!x.liq) r.push("liquidez $0: salir puede ser imposible");
    else if (x.liq < 3000) r.push("liquidez baja (" + fmt(x.liq) + "): el precio se mueve con poco dinero");
    if (x.mc && x.v1 / x.mc > 11) r.push("volumen 1h de " + Math.round(x.v1 / x.mc) + "x el MC: huele a lavado");
    else if (x.mc && x.v1 / x.mc > 5) r.push("volumen 1h de " + Math.round(x.v1 / x.mc) + "x el MC: sospechoso");
    if (x.sells > x.buys) r.push("más ventas (" + x.sells + ") que compras (" + x.buys + ") en 5m");
    if (x.age > 60) r.push("edad " + x.age + "m: ya no es temprano");
    if (x.mc > 150000) r.push("MC " + fmt(x.mc) + ": ya subió mucho");
    if (!r.length) r.push("sin alertas duras del radar, pero todo token nuevo puede caer a cero");
    return r.join("; ") + ".";
}
function abrirFicha(i) {
    var x = datos[i];
    var hex = COLORES[x.color] || "#fff";
    var h = "";
    h += "<h2>" + esc(x.t) + ' <span style="color:' + hex + '">' + esc(x.color) + " " + x.score + "/10</span></h2>";
    h += '<div class="bars">' + barras(x) + "</div>";
    h += "<h3>VEREDICTO</h3><p>" + esc(veredicto(x)) + "</p>";
    h += "<h3>COMO VA</h3><p>MC " + fmt(x.mc) + ", liquidez " + fmt(x.liq) +
        ", volumen 5m " + fmt(x.v5) + ", volumen 1h " + fmt(x.v1) +
        ", edad " + x.age + "m, compras " + x.buys + " contra ventas " + x.sells +
        " en 5m. " + esc(x.why) + ".</p>";
    h += "<h3>POSIBILIDADES</h3><p>" + esc(posibilidades(x)) + "</p>";
    h += "<h3>RIESGO</h3><p>" + esc(riesgo(x)) + "</p>";
    h += '<div class="contrato">' + esc(x.c) + "</div>";
    h += '<button class="copiar" onclick="copiarContrato(' + i + ')">COPIAR CONTRATO</button>';
    h += '<button class="cerrar" onclick="cerrarFicha()">CERRAR FICHA</button>';
    var f = document.getElementById("ficha");
    f.innerHTML = h;
    f.hidden = false;
    f.scrollIntoView({ behavior: "smooth", block: "start" });
}
function cerrarFicha() {
    document.getElementById("ficha").hidden = true;
}
function escanear() {
    var btn = document.getElementById("escanear");
    btn.disabled = true;
    btn.textContent = "ESCANEANDO...";
    feedback("Escaneando DexScreener...", "");
    fetch("/api/scan")
        .then(function (r) {
            if (!r.ok) throw new Error("HTTP " + r.status);
            return r.json();
        })
        .then(function (d) {
            render(d);
            feedback("Escaneo listo: " + d.verdes + " verdes, " + d.observacion + " en observación, " + d.descartados + " descartados.", "ok");
        })
        .catch(function (e) {
            feedback("Error escaneando: " + e.message + ". Reintenta en unos segundos.", "err");
        })
        .then(function () {
            btn.disabled = false;
            btn.textContent = "ESCANEAR AHORA";
        });
}
function toggleAuto() {
    var btn = document.getElementById("activar");
    if (auto) {
        clearInterval(auto);
        auto = null;
        btn.textContent = "ACTIVAR";
        btn.className = "";
        feedback("Radar automático apagado.", "");
    } else {
        escanear();
        auto = setInterval(escanear, 30000);
        btn.textContent = "DESACTIVAR";
        btn.className = "on";
        feedback("Radar activado: escaneo cada 30 segundos.", "ok");
    }
}
dibujarRadar();
""" + "</scr" + "ipt></body></html>"

class H(BaseHTTPRequestHandler):
    def _send(self, code, body, ctype):
        data = body.encode("utf-8") if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = self.path.split("?")[0]
        if path == "/ping":
            self._send(200, json.dumps({"ok": True, "service": "COMANDO 34 V6.5.1"}), "application/json; charset=utf-8")
        elif path == "/api/scan":
            try:
                self._send(200, json.dumps(scan()), "application/json; charset=utf-8")
            except Exception as e:
                self._send(500, json.dumps({"ok": False, "error": str(e)}), "application/json; charset=utf-8")
        elif path in ("/", "/index.html"):
            self._send(200, HTML, "text/html; charset=utf-8")
        else:
            self._send(404, json.dumps({"ok": False, "error": "no encontrado"}), "application/json; charset=utf-8")

    def log_message(self, format, *args):
        return

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8000"))
    print("COMANDO 34 V6.5.1 ARMA MORTAL en puerto", port, flush=True)
    ThreadingHTTPServer(("0.0.0.0", port), H).serve_forever()
