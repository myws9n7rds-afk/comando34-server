import os, json, urllib.request, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PAGE = r"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>COMANDO 34</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#000;color:#eaffef;font-family:Arial,sans-serif;padding:14px}
.wrap{max-width:560px;margin:auto;background:#021207;border:1px solid #123d1e;border-radius:22px;padding:16px}
.head{display:flex;gap:12px;align-items:center;border-bottom:1px solid #164d27;padding-bottom:14px}
canvas{width:112px;height:112px;flex:0 0 112px}
h1{margin:0;font-size:29px;line-height:1;white-space:nowrap}h2{margin:4px 0;color:#2ee66b;font-size:27px;white-space:nowrap}
.sub{color:#ffc400;font-weight:800;letter-spacing:3px}
.estado{margin:16px 0;border:2px solid #2ee66b;border-radius:14px;padding:14px;background:#052b12;font-weight:700;font-size:18px}
.row{display:flex;gap:12px}button{flex:1;border:0;border-radius:16px;padding:18px 8px;font-size:20px;font-weight:900;cursor:pointer}
#btn{background:#22e05e;color:#000}#btn.activo{background:#ff3b30;color:#fff}
#scan{background:#22e05e;color:#000}
.resumen{margin:14px 2px;color:#c8f7d4;font-weight:700;line-height:1.4}
.card{border:2px solid #ffc400;border-left:10px solid #ffc400;border-radius:18px;padding:16px;margin:14px 0;background:#052b12}
.card.vencida{opacity:.55;border-color:#666;border-left-color:#666}
.top{display:flex;align-items:center;gap:10px;min-width:0}
.foto{width:54px;height:54px;flex:0 0 54px;border-radius:14px;object-fit:cover;background:#0a2e16;border:2px solid #2ee66b}
.nombre{font-size:21px;font-weight:900;line-height:1.15;overflow:hidden}
.ticker{font-size:15px;color:#7dff9e;font-weight:800}
.etiqueta{color:#ffc400;font-weight:900;font-size:13px}
.etiqueta.roja{color:#ff8a80}
.score{margin-left:auto;flex:0 0 auto;font-size:28px;font-weight:900}
.bars{display:flex;gap:6px;margin:14px 0}.bar{height:14px;flex:1;border-radius:8px;background:#173d24}.bar.on{background:#ffc400}
.grid{display:grid;grid-template-columns:1fr 1fr;gap:10px;font-size:17px}
.chips{margin-top:12px;display:flex;flex-wrap:wrap;gap:8px}
.chip{border:1px solid #2ee66b;color:#7dff9e;border-radius:999px;padding:6px 10px;font-weight:800;font-size:14px}
.chip.malo{border-color:#ff3b30;color:#ff8a80}
.chip.tema{border-color:#ffc400;color:#ffd94d}
.nota{margin-top:12px;color:#c8f7d4;line-height:1.35}
.contract{margin-top:12px;background:#000;border:1px solid #315c3d;border-radius:12px;padding:12px;word-break:break-all;font-family:monospace}
.copy{width:100%;margin-top:12px;background:#22e05e;color:#000}
.vacio{color:#c8f7d4;padding:18px 4px;font-weight:700}
</style></head><body><div class="wrap">
<div class="head"><canvas id="radar" width="224" height="224"></canvas>
<div><h1>COMANDO 34</h1><h2>V1.9.5 SOMBRA</h2><div class="sub">FRANCOTIRADOR</div></div></div>
<div class="estado" id="estado">Radar detenido. Toca ACTIVAR RADAR.</div>
<div class="row"><button id="btn" onclick="alternar()">ACTIVAR RADAR</button>
<button id="scan" onclick="escanear()">ESCANEAR<br>AHORA</button></div>
<div class="resumen" id="resumen">Nacidos 0 · Verdes 0 · Observación 0 · Descartados 0</div>
<div id="lista"><div class="vacio">Sin nacimientos en observación todavía.</div></div>
</div>
<script>
let ws=null,activo=false,total=0,obs=0,desc=0,angulo=0,tokens=[],blips=[],
vistos={},devs={},palabras={},solUsd=0,ultimoMotivo='',ultimoDato=0,
descPump=0,descMc=0,ultimoPintar=0;
const btn=document.getElementById('btn'),estado=document.getElementById('estado'),
resumen=document.getElementById('resumen'),lista=document.getElementById('lista'),
cv=document.getElementById('radar'),ctx=cv.getContext('2d');
const TEMAS=[
 ['IA',['AI','AGENT','GPT','BOT','NEURAL','ROBOT']],
 ['POLÍTICA',[' TRUMP','MAGA',' BIDEN',' MILEI','PRESIDENT','ELECTION']],
 [' ELON/X',[' ELON',' MUSK',' TESLA',' SPACEX','GROK']],
 ['GATO',['CAT','GATO','MEOW','KITTY','NEKO']],
 ['PERRO',['DOG','PERRO','SHIB','DOGE','PUPPY','BONK']],
 ['RANA',['PEPE','FROG','RANA','TOAD']],
 ['NAVIDAD',['SANTA','XMAS','CHRISTMAS','NAVIDAD','GRINCH']],
 ['DEPORTE',['CRICKET','FOOTBALL','SOCCER',' NBA',' NFL','GOAL','TOP']],
 ['DINERO',['MOON','RICH','MILLION','GOLD','MONEY','PUMP']],
 ['MEME',['WOJAK','CHAD','BASED','SIGMA','GIGACHAD']]
];
function precioSol(){
 fetch('https://api.binance.com/api/v3/ticker/price?symbol=SOLUSDT')
 .then(r=>r.json()).then(d=>{solUsd=Number(d.price||solUsd)}).catch(()=>{});
}
precioSol();setInterval(precioSol,30000);
function ipfs(u){
 if(!u)return '';
 u=String(u);
 if(u.indexOf('ipfs://')===0)return 'https://ipfs.io/ipfs/'+u.slice(7);
 return u;
}
function chipsSocial(t){
 let c='';
 if(t.mayhem)c+='<span class="chip malo">MAYHEM</span>';
 if(t.redes.twitter)c+='<span class="chip">CON X</span>';
 else if(t.fuentes>=2)c+='<span class="chip malo">SIN X</span>';
 else c+='<span class="chip tema">X SIN CONFIRMAR</span>';
 if(t.redes.website)c+='<span class="chip">CON WEB</span>';
 if(t.redes.telegram)c+='<span class="chip">CON TELEGRAM</span>';
 return c;
}
function cargarMeta(t,uri){
 if(!uri)return;
 fetch('/meta?uri='+encodeURIComponent(uri)).then(r=>r.json()).then(function(m){
  if(!m||typeof m!=='object'||!Object.keys(m).length)return;
  if(!t.metaOk){t.metaOk=true;t.fuentes++}
  if(m.image&&!t.imagen)t.imagen=ipfs(m.image);
  if(m.twitter)t.redes.twitter=m.twitter;
  if(m.website)t.redes.website=m.website;
  if(m.telegram)t.redes.telegram=m.telegram;
  pintarSuave();
 }).catch(function(){});
}
function cargarPump(t){
 fetch('/coin?mint='+t.mint)
 .then(r=>r.json()).then(function(d){
  if(!d||!d.mint)return;
  if(!t.pumpOk){t.pumpOk=true;t.fuentes++}
  if(d.image_uri&&!t.imagen)t.imagen=ipfs(d.image_uri);
  if(d.twitter)t.redes.twitter=d.twitter;
  if(d.website)t.redes.website=d.website;
  if(d.telegram)t.redes.telegram=d.telegram;
  if(d.mayhem_mode||d.is_mayhem_mode)t.mayhem=true;
  if(d.usd_market_cap&&Number(d.usd_market_cap)>0)
   t.mcUsd=Number(d.usd_market_cap);
  pintarSuave();
 }).catch(function(){});
}
function seguirDex(t){
 if(Date.now()-t.nacio>180000)return;
 fetch('https://api.dexscreener.com/latest/dex/tokens/'+t.mint)
 .then(r=>r.json()).then(function(d){
  const pares=(d&&d.pairs)||[];
  if(!pares.length)return;
  if(!t.dexOk){t.dexOk=true;t.fuentes++}
  const p=pares[0];
  if(p.info){
   if(p.info.imageUrl&&!t.imagen)t.imagen=p.info.imageUrl;
   if(p.info.socials)p.info.socials.forEach(function(x){t.redes[x.type]=x.url});
   if(p.info.websites&&p