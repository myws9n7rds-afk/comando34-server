
import json, re, urllib.request
from concurrent.futures import ThreadPoolExecutor, as_completed
from fastapi import FastAPI
from fastapi.responses import HTMLResponse, JSONResponse

app = FastAPI(title="COMANDO 34 FRANCOTIRADOR")

def get_json(url, timeout=4):
    req = urllib.request.Request(url, headers={"User-Agent":"Mozilla/5.0","Accept":"application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8","ignore"))

@app.get("/api/meta")
def meta(uri: str = ""):
    cid = ""
    m = re.search(r"(?:ipfs://|/ipfs/)([A-Za-z0-9]+)", uri or "")
    if m: cid = m.group(1)
    urls = [uri] if uri.startswith("http") else []
    if cid:
        urls += [f"https://cf-ipfs.com/ipfs/{cid}", f"https://ipfs.io/ipfs/{cid}",
                 f"https://dweb.link/ipfs/{cid}", f"https://gateway.pinata.cloud/ipfs/{cid}"]
    urls = list(dict.fromkeys([u for u in urls if u]))
    if not urls: return JSONResponse({"ok":False})
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = [ex.submit(get_json, u, 4) for u in urls]
        for f in as_completed(futs):
            try:
                d = f.result()
                img = d.get("image") or d.get("image_uri") or ""
                mm = re.search(r"(?:ipfs://|/ipfs/)([A-Za-z0-9]+)", img)
                if mm: img = f"https://cf-ipfs.com/ipfs/{mm.group(1)}"
                return {"ok":True,"image":img,"twitter":d.get("twitter") or d.get("x") or "",
                        "telegram":d.get("telegram") or "","website":d.get("website") or "",
                        "description":d.get("description") or ""}
            except Exception:
                pass
    return JSONResponse({"ok":False})

@app.get("/api/jup")
def jup(mint: str = ""):
    try:
        d = get_json(f"https://lite-api.jup.ag/tokens/v2/search?query={mint}", 5)
        t = d[0] if isinstance(d, list) and d else (d if isinstance(d, dict) else {})
        a = t.get("audit") or {}
        return {"ok":bool(t),"holders":t.get("holderCount"),"devMints":a.get("devMints"),
                "devPct":a.get("devBalancePercentage"),"mcap":t.get("mcap"),
                "liquidity":t.get("liquidity"),"organic":t.get("organicScore")}
    except Exception:
        return {"ok":False}

@app.get("/api/sol")
def sol():
    try:
        d = get_json("https://lite-api.jup.ag/price/v3?ids=So11111111111111111111111111111111111111112", 5)
        v = list(d.values())[0]
        return {"ok":True,"price":float(v.get("usdPrice") or v.get("price"))}
    except Exception:
        return {"ok":False}

HTML = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34 FRANCOTIRADOR</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#021207;color:#eaffef;font-family:Arial,sans-serif;padding:14px 14px 90px}
.top{display:flex;gap:14px;align-items:center}.blip{position:absolute;width:9px;height:9px;border-radius:50%;box-shadow:0 0 12px currentColor;z-index:3}.radar{width:92px;height:92px;border:3px solid #19ff6a;border-radius:50%;position:relative;overflow:hidden;background:radial-gradient(circle,#063d18 0 18%,transparent 19%),repeating-radial-gradient(circle,transparent 0 20px,#0a7a33 21px 23px)}
.radar:before{content:"";position:absolute;inset:0;background:conic-gradient(from 0deg,rgba(25,255,106,.55),transparent 70deg);animation:spin 2.4s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
h1{margin:0;font-size:34px}.ver{color:#19ff6a;font-size:28px;font-weight:900}.sub{color:#ffb300;letter-spacing:4px;font-weight:900}
.live{border:2px solid #19ff6a;border-radius:16px;padding:14px;margin:16px 0;font-size:20px;font-weight:800}
button{border:0;border-radius:16px;padding:18px;font-size:20px;font-weight:900;cursor:pointer}
.row{display:flex;gap:12px}.row button{flex:1}.on{background:#19ff6a;color:#001b08}.off{background:#ff3131;color:#fff}
.stats{font-size:18px;line-height:1.55;margin:16px 2px}
.card{border:3px solid #ffb300;border-left-width:12px;border-radius:20px;padding:16px;margin:16px 0;background:#04240f}
.card.verde{border-color:#19ff6a}.card.naranja{border-color:#ff8a00}.card.amarillo{border-color:#ffd400}.card.rojo{border-color:#ff3131;opacity:.82}
.head{display:flex;gap:12px;align-items:center}.pic{width:72px;height:72px;border:2px solid #19ff6a;border-radius:16px;object-fit:cover;background:#063d18}
.name{font-size:25px;font-weight:900;word-break:break-word}.sym{color:#19ff6a;font-weight:900;font-size:20px}
.score{margin-left:auto;font-size:34px;font-weight:900}.state{font-weight:900}
.bars{display:flex;gap:8px;margin:14px 0}.bar{height:16px;flex:1;border-radius:99px;background:#123d22}.bar.f{background:#ffd400}
.verde .bar.f{background:#19ff6a}.naranja .bar.f{background:#ff8a00}.rojo .bar.f{background:#ff3131}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:18px}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0}.chip{border:2px solid #19ff6a;border-radius:99px;padding:7px 12px;font-weight:900}
.chip.warn{border-color:#ffb300;color:#ffd400}.chip.bad{border-color:#ff3131;color:#ff6b6b}
.contract{word-break:break-all;font-size:14px;background:#021207;padding:10px;border-radius:12px}
.copy{width:100%;background:#19ff6a;color:#001b08;margin-top:10px;padding:14px}
.miss{color:#ffd9a0;font-size:15px;margin-top:10px;line-height:1.45}.upd{color:#9fe8b5;font-size:14px}
a{color:#54b9ff}
</style></head><body>
<div class="top"><div class="radar" id="radar"></div><div><h1>COMANDO 34</h1><div class="ver">V2.1 SOMBRA</div><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="live" id="live">⚪ SIN ACTIVAR</div>
<div class="row"><button id="toggle" class="on">ACTIVAR RADAR</button><button id="scan" class="on">ESCANEAR AHORA</button></div>
<div class="stats" id="stats"></div>
<div id="cards"></div>
<script>
let ws=null,active=false,solUsd=0,lastBirth=0,counts={born:0,green:0,obs:0,discard:0,nopump:0,mcout:0};
let tokens=new Map(),lastDiscard="—";
const $=id=>document.getElementById(id);
const fmt$=v=>v==null||isNaN(v)?"sin dato":(v>=1000?"$"+(v/1000).toFixed(2)+"K":"$"+Number(v).toFixed(v<10?2:0));
const now=()=>Date.now();
async function loadSol(){try{let d=await(await fetch("/api/sol")).json();if(d.ok)solUsd=d.price}catch(e){}}
loadSol();setInterval(loadSol,30000);
function stats(){
 $("stats").innerHTML=`Nacidos ${counts.born} · Verdes ${counts.green} · Observación ${counts.obs} · Descartados ${counts.discard}<br>`+
 `${new Date().toLocaleTimeString()} · SOL ${solUsd?"$"+solUsd.toFixed(2):"sin dato"}<br>`+
 `Descartes: no-pump ${counts.nopump} · MC fuera ${counts.mcout} · Último: ${lastDiscard}`;
 let age=lastBirth?Math.floor((now()-lastBirth)/1000):"—";
 $("live").innerHTML=active?`🟢 EN VIVO ${new Date().toLocaleTimeString()} · último nacimiento hace ${age}s`:"⚪ SIN ACTIVAR";
}
setInterval(()=>{stats();tokens.forEach(t=>{if(!t.dead)render(t)})},1000);
function connect(){
 ws=new WebSocket("wss://pumpportal.fun/api/data");
 ws.onopen=()=>ws.send(JSON.stringify({method:"subscribeNewToken"}));
 ws.onmessage=e=>{try{let d=JSON.parse(e.data);if(d.txType==="create")birth(d);else if(d.mint&&tokens.has(d.mint))trade(tokens.get(d.mint),d)}catch(x){}};
 ws.onclose=()=>{if(active)setTimeout(connect,1500)};
}
$("toggle").onclick=()=>{
 active=!active;
 $("toggle").textContent=active?"DESACTIVAR":"ACTIVAR RADAR";
 $("toggle").className=active?"off":"on";
 if(active)connect();else if(ws)ws.close();
 stats();
};
$("scan").onclick=()=>{if(!active)$("toggle").click();stats()};
function birth(d){
 counts.born++;lastBirth=now();
 let mint=d.mint||"";
 if(!mint.endsWith("pump")){counts.discard++;counts.nopump++;lastDiscard="contrato no termina en pump";stats();return}
 if(tokens.has(mint)){counts.discard++;lastDiscard="clon / repetido";stats();return}
 let mc=(d.marketCapSol||0)*solUsd;
 if(solUsd&&mc&&(mc<700||mc>25000)){counts.discard++;counts.mcout++;lastDiscard="MC fuera de rango "+fmt$(mc);stats();return}
 let initSol=d.solAmount||0;
 let t={mint,name:d.name||"sin nombre",symbol:d.symbol||"",uri:d.uri||"",dev:d.traderPublicKey||"",
  born:now(),updated:now(),lastTx:now(),mc:mc,maxMc:mc,init:initSol*solUsd,tx:initSol>0?1:0,
  buys:initSol>0?1:0,sells:0,vol:initSol*solUsd,holders:null,devMints:null,devPct:null,
  image:"",twitter:"",metaOk:false,jupOk:false,mayhem:!!d.is_mayhem_mode,buyers:new Set(),
  earlyBuys:0,bundle:0,sellStreak:0,dead:false,state:"amarillo",score:0,missing:[]};
 if(t.dev)t.buyers.add(t.dev);
 tokens.set(mint,t);
 if(ws&&ws.readyState===1)ws.send(JSON.stringify({method:"subscribeTokenTrade",keys:[mint]}));
 makeCard(t);let b=document.createElement("div");b.className="blip";let an=Math.random()*6.28,rr=12+Math.random()*30;b.style.left=(42+Math.cos(an)*rr)+"px";b.style.top=(42+Math.sin(an)*rr)+"px";b.style.background="#ffe600";b.style.color="#ffe600";$("radar").appendChild(b);t.blip=b;enrich(t);render(t);stats();
}
async function enrich(t){
 try{let m=await(await fetch("/api/meta?uri="+encodeURIComponent(t.uri))).json();
  if(m.ok){t.metaOk=true;t.image=m.image||"";t.twitter=m.twitter||""}}catch(e){}
 render(t);
 for(let i=0;i<20&&!t.dead;i++){
  try{let j=await(await fetch("/api/jup?mint="+t.mint)).json();
   if(j.ok){t.jupOk=true;if(j.holders!=null)t.holders=j.holders;if(j.devMints!=null)t.devMints=j.devMints;
    if(j.devPct!=null)t.devPct=j.devPct;if(j.mcap&&!t.mc)t.mc=j.mcap}}catch(e){}
  render(t);await new Promise(r=>setTimeout(r,3000));
 }
}
function trade(t,d){
 let sol=Math.abs(d.solAmount||0),usd=sol*solUsd;
 t.tx++;t.vol+=usd;t.lastTx=now();t.updated=now();
 if(d.marketCapSol&&solUsd)t.mc=d.marketCapSol*solUsd;
 if(t.mc>t.maxMc)t.maxMc=t.mc;
 let age=(now()-t.born)/1000;
 if(d.txType==="buy"){t.buys++;t.sellStreak=0;
   if(d.traderPublicKey){if(age<=2&&!t.buyers.has(d.traderPublicKey))t.earlyBuys++;t.buyers.add(d.traderPublicKey)}
   if(age<=1)t.bundle++;
 }else if(d.txType==="sell"){t.sells++;t.sellStreak++}
 render(t);
}
function evaluate(t){
 let age=Math.max(1,(now()-t.born)/1000),drop=t.maxMc?Math.max(0,(1-t.mc/t.maxMc)*100):0;
 let cold=(now()-t.lastTx)/1000,score=0,miss=[];
 if(t.init>=20)score+=2;else if(t.init>0)score+=1;else miss.push("compra inicial");
 if(t.tx>=8)score+=2;else if(t.tx>=4)score+=1;
 if(t.buys>t.sells*1.5&&t.buys>=3)score+=1;
 if(t.holders!=null){if(t.holders>=10)score+=2;else if(t.holders>=5)score+=1}else miss.push("titulares");
 if(t.devMints!=null){if(t.devMints<=3)score+=1;else if(t.devMints>50)score-=2}else miss.push("historial dev");
 if(t.devPct!=null){if(t.devPct>20)score-=2}else miss.push("% dev");
 if(t.twitter)score+=1;else miss.push(t.metaOk?"X no presente":"X sin confirmar");
 if(t.image)score+=0;else miss.push("foto");
 miss.push("top holder","TOFFEE/SEO");
 if(t.mc>=3000&&t.mc<=15000)score+=1;if(t.vol>=300)score+=1;if(t.tx>=15)score+=1;if(t.mayhem)score-=3;
 if(drop>=35)score-=3;else if(drop>=20)score-=2;else if(drop>=10)score-=1;
 if(t.sellStreak>=3)score-=3;else if(t.sellStreak===2)score-=1;
 if(t.bundle>=3)score-=2;
 if(t.earlyBuys>=4)score-=1;
 if(cold>45&&age>60)score-=3;
 if(t.tx===0)score=Math.min(score,1);
 if(t.holders==null||t.devMints==null)score=Math.min(score,7);
 score=Math.max(0,Math.min(10,Math.round(score)));
 let state=score>=8?"verde":score>=6?"naranja":score>=3?"amarillo":"rojo";
 if(t.mayhem||drop>=20||t.sellStreak>=2||(cold>15&&age>20)||(t.devPct!=null&&t.devPct>5))state="rojo";
 if(state==="verde"&&(!t.twitter||t.holders==null||t.tx<15||t.vol<300))state="naranja";
 t.score=score;t.state=state;t.missing=miss;t.drop=drop;t.cold=cold;
 return t;
}
function recount(){
 counts.green=0;counts.obs=0;let red=0;
 tokens.forEach(t=>{evaluate(t);if(t.state==="verde")counts.green++;else if(t.state==="rojo")red++;else counts.obs++});
 counts.discard=counts.nopump+counts.mcout+red;
}
function makeCard(t){
 let el=document.createElement("div");el.id="c-"+t.mint;$("cards").prepend(el);t.el=el;
}
function render(t){
 evaluate(t);recount();
 let age=Math.floor((now()-t.born)/1000),vel=t.tx/Math.max(1,age);
 let ticket=t.tx?t.vol/t.tx:0,bars=Math.max(0,Math.min(4,Math.ceil(t.score/2.5)));
 let label={verde:"VERDE CONFIRMADO",naranja:"CONFIRMACIÓN",amarillo:"OBSERVACIÓN",rojo:"DESCARTADO"}[t.state];
 let devChip=t.devMints==null?`<span class="chip warn">DEV SIN HISTORIAL</span>`:
   t.devMints<=1?`<span class="chip">DEV NUEVO VERIFICADO</span>`:`<span class="chip ${t.devMints>50?"bad":"warn"}">DEV ${t.devMints} MONEDAS</span>`;
 let xChip=t.twitter?`<span class="chip">X PRESENTE SIN VERIFICAR</span>`:
   `<span class="chip warn">${t.metaOk?"SIN X":"X SIN CONFIRMAR"}</span>`;
 t.el.className="card "+t.state;if(t.blip){let c={verde:"#19ff6a",naranja:"#ff8c00",amarillo:"#ffe600",rojo:"#ff2b2b"}[t.state];t.blip.style.background=c;t.blip.style.color=c}
 t.el.innerHTML=`
 <div class="head">${t.image?`<img class="pic" src="${t.image}">`:`<div class="pic"></div>`}
 <div><div class="name">${t.name}</div><div class="sym">${t.symbol} · <span class="state">${label}</span></div>
 <div class="upd">actualizado hace ${Math.floor((now()-t.updated)/1000)}s</div></div>
 <div class="score">${t.score}/10</div></div>
 <div class="bars">${[1,2,3,4].map(i=>`<div class="bar ${i<=bars?"f":""}"></div>`).join("")}</div>
 <div class="grid">
 <div>MC <b>${fmt$(t.mc)}</b></div><div>Edad <b>${age}s</b></div>
 <div>MC máximo <b>${fmt$(t.maxMc)}</b></div><div>Caída <b>-${t.drop.toFixed(1)}%</b></div>
 <div>Compra inicial <b>${fmt$(t.init)}</b></div><div>TX <b>${t.tx}</b></div>
 <div>Compras <b>${t.buys}</b> · Ventas <b>${t.sells}</b></div><div>Volumen <b>${fmt$(t.vol)}</b></div>
 <div>Ticket prom. <b>${fmt$(ticket)}</b></div><div>Velocidad <b>${vel.toFixed(1)}/s</b></div>
 <div>Titulares <b>${t.holders==null?"sin dato":t.holders}</b></div><div>Última TX <b>hace ${Math.floor(t.cold)}s</b></div>
 <div>Sniper temprano <b>${t.earlyBuys}</b></div><div>Bundle 1s <b>${t.bundle}</b></div>
 <div>% dev <b>${t.devPct==null?"sin dato":Number(t.devPct).toFixed(1)+"%"}</b></div>
 <div>Compradores únicos <b>${t.buyers.size}</b></div>
 </div>
 <div class="chips">${devChip}${xChip}${t.mayhem?`<span class="chip bad">MAYHEM -3</span>`:""}
 ${t.sellStreak>=2?`<span class="chip bad">VENTAS EN CASCADA ${t.sellStreak}</span>`:""}</div>
 <div class="contract">${t.mint}</div>
 <button class="copy" onclick="navigator.clipboard.writeText('${t.mint}');this.textContent='CONTRATO COPIADO ✅'">COPIAR CONTRATO</button>
 <div class="miss">Dato faltante = 0: ${t.missing.join(", ")}</div>`;
 stats();
}
stats();
</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML

if __name__ == "__main__":
    import os, uvicorn
    uvicorn.run(app, host="0.0.0.0", port=int(os.environ.get("PORT", 10000)))
