"""Reels SIN VOZ estilo neuronvisuals: muñecos blancos articulados sobre negro, A contra B, remate final.
Uso desde un script de lote:
    from muneco import Escena
    e = Escena(13.0)                       # duración
    a = e.muneco(300, 700, mira=1)         # x, y (cadera), devuelve id
    e.pose(a, 0, "sentado")                # pose instantánea en t=0
    e.ciclo(a, 1, 4, ["paso1", "paso2"], .3)
    e.mover(a, 2, 1.5, x=600, y=500)
    e.svg('<rect .../>') ; e.texto(...) ; e.contador(...) ; e.remate(...)
    e.render("motivacion/NOMBRE")
Los ángulos: 0 = miembro colgando; negativo = hacia delante (mirando a la derecha).
"""
import json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent

POSES = {
    "de_pie":     dict(torso=0, cab=0, biu=12, bil=-8, bdu=-12, bdl=-8, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "paso1":      dict(torso=4, cab=0, biu=28, bil=-20, bdu=-30, bdl=-30, piu=-28, pil=8, pdu=24, pdl=34, dy=4),
    "paso2":      dict(torso=4, cab=0, biu=-30, bil=-30, bdu=28, bdl=-20, piu=24, pil=34, pdu=-28, pdl=8, dy=4),
    "correr1":    dict(torso=14, cab=-6, biu=50, bil=-80, bdu=-60, bdl=-90, piu=-55, pil=30, pdu=35, pdl=80, dy=8),
    "correr2":    dict(torso=14, cab=-6, biu=-60, bil=-90, bdu=50, bdl=-80, piu=35, pil=80, pdu=-55, pdl=30, dy=8),
    "sentado":    dict(torso=8, cab=18, biu=-40, bil=-70, bdu=-46, bdl=-64, piu=-84, pil=96, pdu=-80, pdl=92, dy=74),
    "sentado_triste": dict(torso=22, cab=34, biu=-20, bil=-60, bdu=-26, bdl=-54, piu=-84, pil=96, pdu=-80, pdl=92, dy=74),
    "movil":      dict(torso=6, cab=30, biu=8, bil=-6, bdu=-42, bdl=-105, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "movil_sentado": dict(torso=10, cab=32, biu=-30, bil=-60, bdu=-44, bdl=-104, piu=-84, pil=96, pdu=-80, pdl=92, dy=74),
    "subir1":     dict(torso=10, cab=-4, biu=30, bil=-30, bdu=-40, bdl=-40, piu=-70, pil=70, pdu=10, pdl=10, dy=0),
    "subir2":     dict(torso=10, cab=-4, biu=-40, bil=-40, bdu=30, bdl=-30, piu=10, pil=10, pdu=-70, pdl=70, dy=0),
    "agachado":   dict(torso=60, cab=-30, biu=-70, bil=-10, bdu=-80, bdl=-20, piu=-60, pil=100, pdu=-40, pdl=90, dy=40),
    "colocar":    dict(torso=40, cab=-20, biu=-80, bil=-10, bdu=-95, bdl=-5, piu=-20, pil=30, pdu=10, pdl=20, dy=14),
    "celebrar":   dict(torso=0, cab=-12, biu=160, bil=10, bdu=-160, bdl=-10, piu=8, pil=0, pdu=-8, pdl=0, dy=0),
    "saludo":     dict(torso=0, cab=-4, biu=10, bil=-6, bdu=-150, bdl=-30, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "congelado":  dict(torso=-4, cab=10, biu=30, bil=-120, bdu=-30, bdl=-120, piu=6, pil=0, pdu=-6, pdl=0, dy=0),
    "señalar":    dict(torso=-6, cab=-6, biu=10, bil=0, bdu=-95, bdl=0, piu=6, pil=0, pdu=-6, pdl=0, dy=0),
    "reir":       dict(torso=18, cab=-25, biu=40, bil=-110, bdu=-40, bdl=-110, piu=6, pil=0, pdu=-6, pdl=0, dy=0),
    # vista de frente (gimnasio)
    "press_abajo": dict(torso=0, cab=0, biu=90, bil=90, bdu=-90, bdl=-90, piu=14, pil=-10, pdu=-14, pdl=10, dy=6),
    "press_arriba": dict(torso=0, cab=-6, biu=165, bil=15, bdu=-165, bdl=-15, piu=8, pil=0, pdu=-8, pdl=0, dy=0),
    "tiro_prep":  dict(torso=6, cab=-10, biu=-100, bil=-80, bdu=-110, bdl=-70, piu=-40, pil=60, pdu=-20, pdl=50, dy=22),
    "tiro":       dict(torso=-4, cab=-14, biu=-170, bil=-10, bdu=-175, bdl=-5, piu=0, pil=0, pdu=6, pdl=4, dy=-20),
    "llorar":     dict(torso=30, cab=40, biu=-130, bil=-110, bdu=-125, bdl=-115, piu=-84, pil=96, pdu=-80, pdl=92, dy=74),
    "teclear":    dict(torso=4, cab=12, biu=-70, bil=-40, bdu=-75, bdl=-35, piu=-88, pil=88, pdu=-86, pdl=86, dy=70),
    "telefono":   dict(torso=0, cab=-4, biu=10, bil=-6, bdu=-150, bdl=145, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "conducir":   dict(torso=-6, cab=0, biu=-80, bil=0, bdu=-85, bdl=5, piu=-88, pil=88, pdu=-86, pdl=86, dy=70),
    "guitarra":   dict(torso=2, cab=8, biu=-60, bil=-30, bdu=-20, bdl=-80, piu=6, pil=0, pdu=-6, pdl=0, dy=0),
    "guitarra2":  dict(torso=2, cab=4, biu=-60, bil=-30, bdu=-35, bdl=-60, piu=6, pil=0, pdu=-6, pdl=0, dy=0),
    "golpe1":     dict(torso=0, cab=0, biu=10, bil=-6, bdu=-90, bdl=-70, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "golpe2":     dict(torso=-4, cab=0, biu=10, bil=-6, bdu=-95, bdl=-10, piu=4, pil=0, pdu=-4, pdl=0, dy=0),
    "botar":      dict(torso=10, cab=-6, biu=20, bil=-20, bdu=-40, bdl=-50, piu=-20, pil=30, pdu=10, pdl=20, dy=10),
    "rendido":    dict(torso=0, cab=30, biu=8, bil=0, bdu=-8, bdl=0, piu=10, pil=-12, pdu=-10, pdl=12, dy=10),
}

RIG_JS = """
const POSES=%s;
const NS='http://www.w3.org/2000/svg';
function mk(p,t,a){const e=document.createElementNS(NS,t);for(const k in a)e.setAttribute(k,a[k]);p.appendChild(e);return e;}
function Muneco(root,o){
  const L={torso:118,cuello:16,cab:31,bu:62,bl:58,pu:74,pl:72};
  const col=o.color||'#f5f5f5', g=mk(root,'g',{}), fl=mk(g,'g',{transform:'scale('+(o.mira||1)+',1)'});
  const piel=o.piel||col, ilu=!!o.ilustrado, OSC='#1b1b22';
  if(ilu){const sh=mk(g,'ellipse',{cx:0,cy:L.pu+L.pl+8,rx:58,ry:10,fill:'#000',opacity:.35});}
  const lin=(p,len,c)=>mk(p,'line',{x1:0,y1:0,x2:0,y2:len,stroke:c||piel,'stroke-width':o.grosor||16,'stroke-linecap':'round'});
  const pier=()=>{const u=mk(fl,'g',{});lin(u,L.pu,o.pantalon||(ilu?OSC:null));const l=mk(u,'g',{});lin(l,L.pl,o.pantalon||(ilu?OSC:null));
    if(o.zapatos)mk(l,'ellipse',{cx:8,cy:L.pl+4,rx:16,ry:8,fill:o.zapatos});return[u,l];};
  const [piu,pil]=pier(),[pdu,pdl]=pier();
  const cu=mk(fl,'g',{}); const tor=ilu?mk(cu,'rect',{x:-42,y:-L.torso-16,width:84,height:L.torso+36,rx:40,fill:o.camiseta||'#3b82f6',stroke:OSC,'stroke-width':5})
    :mk(cu,'line',{x1:0,y1:0,x2:0,y2:-L.torso,stroke:o.camiseta||col,'stroke-width':(o.grosor||16)*1.25,'stroke-linecap':'round'});
  const bra=()=>{const u=mk(cu,'g',{});lin(u,L.bu,o.mangas||(ilu?OSC:null));const l=mk(u,'g',{});lin(l,L.bl,o.mangas_largas?o.mangas:(ilu?OSC:piel));
    if(ilu)mk(l,'circle',{cx:0,cy:L.bl+4,r:9,fill:piel,stroke:OSC,'stroke-width':3});return[u,l];};
  const [biu,bil]=bra(),[bdu,bdl]=bra();
  if(o.numero){const n=mk(cu,'text',{x:0,y:-48,'text-anchor':'middle','font-size':30,'font-family':'Arial Black',fill:o.color_numero||'#fff'});n.textContent=o.numero;}
  if(o.corbata) mk(cu,'path',{d:'M-10 -112 l10 6 l10 -6 v12 l-10 -6 l-10 6z',fill:o.corbata});
  const cab0=mk(cu,'g',{}); const cab=ilu?mk(cab0,'g',{transform:'translate(0,-8) scale(1.5)'}):cab0;
  mk(cab,'circle',{cx:0,cy:-L.cab,r:L.cab,fill:piel,stroke:ilu?OSC:'none','stroke-width':ilu?3.2:0});
  let boca=null,cejas=null;
  if(ilu){
    mk(cab,'ellipse',{cx:3,cy:-35,rx:3.4,ry:4.8,fill:OSC});mk(cab,'ellipse',{cx:19,cy:-35,rx:3.4,ry:4.8,fill:OSC});
    cejas=mk(cab,'path',{d:'',stroke:OSC,'stroke-width':2.6,fill:'none','stroke-linecap':'round'});
    boca=mk(cab,'path',{d:'',stroke:OSC,'stroke-width':2.6,fill:'none','stroke-linecap':'round'});
    if(o.gafas_sol){mk(cab,'rect',{x:-6,y:-41,width:16,height:10,rx:4,fill:OSC});mk(cab,'rect',{x:13,y:-41,width:16,height:10,rx:4,fill:OSC});}
  }
  const tp=o.pelo_tipo||(o.pelo?'largo':null);
  if(tp==='largo') mk(cab,'path',{d:'M-30 -40 q30 -45 60 0 q8 40 -4 70 l-6 -50 q-20 -20 -40 0 l-6 50 q-12 -30 -4 -70z',fill:o.pelo});
  if(tp==='corto') mk(cab,'path',{d:'M-31 -30 q0 -36 31 -36 q31 0 31 30 q-16 -14 -34 -12 q-18 0 -28 18z',fill:o.pelo});
  if(tp==='rizado'){[-22,-8,8,22,-15,0,15].forEach((x,i)=>mk(cab,'circle',{cx:x,cy:i<4?-52:-62,r:12,fill:o.pelo}));}
  if(tp==='canoso'){mk(cab,'path',{d:'M-31 -26 q-6 -18 4 -28 l6 20z M31 -26 q6 -18 -4 -28 l-6 20z M-18 -58 q18 -10 36 0 q-18 -4 -36 0z',fill:o.pelo});}
  if(tp==='despeinado') mk(cab,'path',{d:'M-31 -28 q-4 -40 30 -40 q38 0 32 34 l-8 -14 l-4 12 l-10 -16 l-6 12 l-10 -14 l-6 14 l-8 -12z',fill:o.pelo});
  if(o.gafas){mk(cab,'circle',{cx:16,cy:-36,r:9,fill:'none',stroke:'#111',"stroke-width":3.5});mk(cab,'line',{x1:7,y1:-37,x2:-24,y2:-40,stroke:'#111',"stroke-width":3});}
  if(o.perilla) mk(cab,'path',{d:'M4 -6 q10 18 22 0 q-4 -4 -22 0z',fill:o.perilla});
  if(o.bigote) mk(cab,'path',{d:'M8 -16 q10 -6 22 0 q-10 4 -22 0z',fill:o.bigote});
  if(o.barba) mk(cab,'path',{d:'M-28 -24 q4 30 28 30 q24 0 30 -26 q-8 10 -30 12 q-20 -2 -28 -16z',fill:o.barba});
  if(o.gorra) mk(cab,'path',{d:'M-30 -38 q30 -40 60 0 h22 v8 h-82z',fill:o.gorra});
  if(o.mano){const t=mk(bdl,'text',{x:-10,y:L.bl+30,'font-size':52});t.textContent=o.mano;}
  const s=Object.assign({},POSES[o.pose||'de_pie'],{x:o.x,y:o.y,esc:o.esc||1,gros:o.grosor||(ilu?11:16),brillo:0,cara:o.cara||0});
  if(o.brillo!==false&&!ilu) g.setAttribute('filter','url(#glow)');
  const all=g.querySelectorAll('line');
  const BOC=['M5 -18 q6 3 12 0','M3 -21 q8 12 16 0 z','M5 -14 q6 -6 12 0','M8 -22 a4 5 0 1 0 0.1 0 z'];
  const CEJ=['M-1 -44 l8 -1 M15 -45 l8 1','M-1 -46 l8 -2 M15 -48 l8 2','M-1 -42 l8 -4 M15 -46 l8 4','M-1 -48 l8 -2 M15 -50 l8 2'];
  function draw(){
    if(boca){const c=Math.max(0,Math.min(3,Math.round(s.cara||0)));boca.setAttribute('d',BOC[c]);boca.setAttribute('fill',c===1?'#7f1d1d':c===3?OSC:'none');cejas.setAttribute('d',CEJ[c]);}
    g.setAttribute('transform',`translate(${s.x},${s.y+s.dy*s.esc}) scale(${s.esc})`);
    cu.setAttribute('transform',`rotate(${s.torso})`);
    cab0.setAttribute('transform',`translate(0,${-L.torso-L.cuello}) rotate(${s.cab})`);
    const sh=-L.torso+14;
    biu.setAttribute('transform',`translate(0,${sh}) rotate(${s.biu})`); bil.setAttribute('transform',`translate(0,${L.bu}) rotate(${s.bil})`);
    bdu.setAttribute('transform',`translate(0,${sh}) rotate(${s.bdu})`); bdl.setAttribute('transform',`translate(0,${L.bu}) rotate(${s.bdl})`);
    piu.setAttribute('transform',`rotate(${s.piu})`); pil.setAttribute('transform',`translate(0,${L.pu}) rotate(${s.pil})`);
    pdu.setAttribute('transform',`rotate(${s.pdu})`); pdl.setAttribute('transform',`translate(0,${L.pu}) rotate(${s.pdl})`);
    all.forEach(l=>l.setAttribute('stroke-width',l===tor?s.gros*(o.camiseta?2.4:1.25):s.gros));
  }
  draw(); return {s,draw};
}
"""

CSS = """html,body{margin:0;background:#000}
#stage{position:relative;width:1080px;height:1920px;overflow:hidden;background:#050507;font-family:"Consolas","Courier New",monospace}
#esc{position:absolute;inset:0;width:1080px;height:1920px}
.eti{font-family:Consolas,"Courier New",monospace;letter-spacing:6px;fill:#e5e7eb;font-size:34px}
#remate{position:absolute;left:60px;right:60px;top:300px;text-align:center;font-family:"Arial Black","Segoe UI",Arial;font-size:78px;line-height:1.08;color:#fff;
 text-transform:uppercase;text-shadow:0 6px 24px rgba(0,0,0,.9);opacity:0}
#remate b{color:#ffd23f}
.sn{position:absolute;left:50px;right:50px;top:240px;text-align:center;font-family:"Segoe UI",Arial;font-weight:600;font-size:62px;line-height:1.15;
 color:#b8bcc8;text-shadow:0 4px 16px rgba(0,0,0,.95);opacity:0}
.sn b{color:#fff;font-weight:900}
.sn span{display:inline-block;opacity:0;color:#b8bcc8}
.sn span.on{color:#fff;font-weight:800}
.sn span.k{color:#fff;font-weight:800;outline:3px solid #fff;outline-offset:3px;border-radius:5px;padding:0 6px}
.sn span.n{color:#ffcf3f;font-weight:900}
"""


class Escena:
    def __init__(self, total, fondo="#050507"):
        self.total, self.fondo = total, fondo
        self.capas, self.js, self.sfx, self.n = [], [], [], 0
        self.html_extra = ""
        self.fijos = []
        self.voz_wav = None

    # ----- dibujo -----
    def svg(self, s):
        self.capas.append(s)

    def fijo(self, s):
        """Elemento que no se mueve con la cámara (contadores, etiquetas de pantalla)."""
        self.fijos.append(s)

    def camara(self, t, dur, x, y, z=1.0, ease="power2.inOut"):
        """Mueve la cámara para centrar el punto (x, y) del mundo con zoom z (plano continuo, sin cortes)."""
        tr = f"translate({540 - x*z:.1f} {960 - y*z:.1f}) scale({z})"
        if t <= 0 and dur <= 0:
            self.js.append(f"document.getElementById('mundo').setAttribute('transform','{tr}');")
        else:
            self.js.append(f"tl.to('#mundo',{{attr:{{transform:'{tr}'}},duration:{dur},ease:'{ease}'}},{t:.3f});")

    def foco(self, x, y, ancho=520, alto=900, op=.10):
        self.svg(f'<polygon points="{x-60},{y-alto} {x+60},{y-alto} {x+ancho/2},{y} {x-ancho/2},{y}" fill="#fff8e1" opacity="{op}"/>'
                 f'<ellipse cx="{x}" cy="{y}" rx="{ancho/2}" ry="34" fill="#fff8e1" opacity="{op*1.6}"/>')

    def suelo(self, y, x0=0, x1=1080, col="#15161c"):
        self.svg(f'<rect x="{x0}" y="{y}" width="{x1-x0}" height="14" fill="{col}"/><rect x="{x0}" y="{y}" width="{x1-x0}" height="2" fill="#2c2f3a"/>')

    def etiqueta(self, x, y, texto, ancla="start"):
        self.svg(f'<text class="eti" x="{x}" y="{y}" text-anchor="{ancla}">{texto}</text>')

    def separador(self, y):
        self.svg(f'<line x1="60" y1="{y}" x2="1020" y2="{y}" stroke="#ffffff" stroke-opacity=".08" stroke-width="2"/>')

    # ----- muñecos -----
    def muneco(self, x, y, capa="capa", **o):
        self.n += 1
        mid = f"m{self.n}"
        self.js.append(f"const {mid}=Muneco(document.getElementById('{capa}'),{json.dumps({'x': x, 'y': y, **o}, ensure_ascii=False)});")
        return mid

    def pose(self, m, t, pose, dur=.25, ease="sine.inOut", **extra):
        p = {**POSES[pose], **extra}
        self.js.append(f"tl.to({m}.s,{{...{json.dumps(p)},duration:{dur},ease:'{ease}',onUpdate:{m}.draw}},{t:.3f});")

    def valores(self, m, t, dur=.4, ease="sine.inOut", **v):
        self.js.append(f"tl.to({m}.s,{{...{json.dumps(v)},duration:{dur},ease:'{ease}',onUpdate:{m}.draw}},{t:.3f});")

    def ciclo(self, m, t0, t1, poses, paso=.3):
        t, i = t0, 0
        while t < t1 - 1e-6:
            self.pose(m, t, poses[i % len(poses)], dur=paso)
            t += paso; i += 1

    def mover(self, m, t, dur, ease="none", **xy):
        self.valores(m, t, dur, ease, **xy)

    # ----- elementos animados -----
    def aparece(self, sel_id, t, desde="opacity:0", dur=.3, ease="back.out(2)"):
        self.js.append(f"tl.from('#{sel_id}',{{{desde},duration:{dur},ease:'{ease}'}},{t:.3f});")

    def tween(self, sel_id, t, dur, props, ease="sine.inOut"):
        self.js.append(f"tl.to('#{sel_id}',{{{props},duration:{dur},ease:'{ease}'}},{t:.3f});")

    def contador(self, cid, x, y, t, dur, desde, hasta, prefijo="", sufijo="", tam=64, col="#fff", ease="power1.inOut"):
        self.svg(f'<text id="{cid}" x="{x}" y="{y}" text-anchor="middle" font-size="{tam}" fill="{col}" font-family="Arial Black">{prefijo}{desde}{sufijo}</text>')
        self.js.append(f"(()=>{{const el=document.getElementById('{cid}'),o={{v:{desde}}};tl.to(o,{{v:{hasta},duration:{dur},ease:'{ease}',onUpdate:()=>el.textContent='{prefijo}'+Math.round(o.v).toLocaleString('es-ES')+'{sufijo}'}},{t:.3f});}})();")

    def bateria(self, bid, x, y, t, dur, desde, hasta, etiqueta=""):
        w = 150
        self.svg(f'<g id="{bid}"><text class="eti" x="{x + w/2}" y="{y-16}" text-anchor="middle" font-size="26">{etiqueta}</text>'
                 f'<rect x="{x}" y="{y}" width="{w}" height="60" rx="10" fill="none" stroke="#e5e7eb" stroke-width="5"/>'
                 f'<rect x="{x+w}" y="{y+18}" width="10" height="24" rx="3" fill="#e5e7eb"/>'
                 f'<rect id="{bid}f" x="{x+8}" y="{y+8}" width="{(w-16)*desde/100:.1f}" height="44" rx="5" fill="{self._colbat(desde)}"/>'
                 f'<text id="{bid}t" x="{x + w + 30}" y="{y+44}" font-size="34" fill="#e5e7eb" font-family="Arial Black">{desde}%</text></g>')
        self.js.append(f"(()=>{{const f=document.getElementById('{bid}f'),tx=document.getElementById('{bid}t'),o={{v:{desde}}};"
                       f"tl.to(o,{{v:{hasta},duration:{dur},ease:'sine.inOut',onUpdate:()=>{{f.setAttribute('width',({w-16})*o.v/100);"
                       f"f.setAttribute('fill',o.v<25?'#ef4444':o.v<60?'#f59e0b':'#22c55e');tx.textContent=Math.round(o.v)+'%';}}}},{t:.3f});}})();")

    @staticmethod
    def _colbat(v):
        return "#ef4444" if v < 25 else "#f59e0b" if v < 60 else "#22c55e"

    def remate(self, t, html_texto, sfx="riser"):
        self.html_extra += f'<div id="remate">{html_texto}</div>'
        self.js.append(f"tl.fromTo('#remate',{{opacity:0,y:30}},{{opacity:1,y:0,duration:.45,ease:'power2.out'}},{t:.3f});")
        self.js.append(f"tl.to('#capa',{{opacity:.35,duration:.5}},{t:.3f});")
        self.sonido(t, sfx, .4)

    def sonido(self, t, nombre, vol=.45):
        self.sfx.append((t, nombre, vol))

    def fundido_final(self, dur=.6):
        self.js.append(f"tl.to('#stage',{{opacity:0,duration:{dur}}},{self.total - dur:.3f});")

    # ----- salida -----
    def html(self):
        return f"""<!doctype html><html lang="es"><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div id="stage" data-composition-id="reel" data-start="0" data-duration="{self.total:.3f}" data-width="1080" data-height="1920" style="background:{self.fondo}">
<div class="clip" id="todo" data-start="0" data-duration="{self.total:.3f}" data-track-index="0" style="position:absolute;inset:0">
<svg id="esc" viewBox="0 0 1080 1920"><defs><filter id="glow" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="6" result="b"/>
<feMerge><feMergeNode in="b"/><feMergeNode in="SourceGraphic"/></feMerge></filter>
<radialGradient id="vin" cx=".5" cy=".5" r=".75"><stop offset=".6" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".7"/></radialGradient></defs>
<g id="mundo"><g id="capa">{''.join(self.capas)}</g></g><g id="fijo">{''.join(self.fijos)}</g><rect width="1080" height="1920" fill="url(#vin)"/></svg>{self.html_extra}</div>
<script src="https://cdn.jsdelivr.net/npm/gsap@3/dist/gsap.min.js"></script>
<script>{RIG_JS % json.dumps(POSES)}
const tl=gsap.timeline({{paused:true}});
{chr(10).join(self.js)}
tl.set({{}},{{}},{self.total:.3f});
window.__timelines=window.__timelines||{{}};window.__timelines.reel=tl;
</script></div></body></html>"""

    def render(self, nombre, musica=None, vol_musica=.55, pie=None):
        sys.path.insert(0, str(RAIZ))
        import reels as R
        p = RAIZ / "proyectos" / nombre
        trab, comp, sal = p / "trabajo", p / "composicion", p / "salida"
        for d in (trab, comp, sal):
            d.mkdir(parents=True, exist_ok=True)
        (comp / "index.html").write_text(self.html(), encoding="utf-8")
        visual, silencio = trab / "visual.mp4", trab / "silencio.wav"
        npx = "npx.cmd" if sys.platform == "win32" else "npx"
        R.run([npx, "hyperframes@0.8.145", "render", "-c", "index.html", "-o", visual], cwd=comp)
        if self.voz_wav:
            silencio = self.voz_wav
        else:
            R.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", f"{self.total:.3f}", silencio])
        g = {"volumen_musica": vol_musica}
        if musica:
            g["musica"] = musica
        final = sal / f"{Path(nombre).name}.mp4"
        R.mezclar(g, visual, silencio, self.sfx, self.total, final)
        R.hoja(final, sal / "hoja.jpg", self.total)
        if pie:
            (sal / "pie.txt").write_text(pie, encoding="utf-8")
        print(f"Listo: {final}")


class Narrada(Escena):
    """Reel NARRADO estilo referencias (gooldeoroo / resultaaquee / paralisisaldormir):
    un solo mundo grande, la cámara se mueve sin cortes, muñecos articulados, voz en off y subtítulos pequeños arriba.
        e = Narrada("motivacion/NOMBRE", ["frase 1", "frase 2", ...], resalta=[["clave1"], [...]])
        e.t(i) -> inicio de la frase i ; e.t(i, "palabra") -> instante de esa palabra
    """

    def __init__(self, nombre, frases, resalta=None, voz="es-MX-JorgeNeural", rate="+6%", fondo="#050507"):
        sys.path.insert(0, str(RAIZ))
        import reels as R
        self.nombre = nombre
        trab = RAIZ / "proyectos" / nombre / "trabajo"
        g = {"voz": voz, "rate": rate, "escenas": [{"texto": f, "pausa": .18} for f in frases]}
        self.beats, total = R.voz_escenas(g, trab)
        super().__init__(total + .5, fondo)
        self.voz_wav = trab / "voz.wav"
        res = resalta or [[] for _ in frases]
        k = 0
        for i, (t0, d, pal) in enumerate(self.beats):
            amar = {R.norm(w) for w in (res[i] if i < len(res) else [])}
            gs = R.grupos_sub(pal, 5, 28)
            for j, gr in enumerate(gs):
                a = gr[0][0]
                b = gs[j + 1][0][0] if j + 1 < len(gs) else t0 + d
                spans = []
                for j2, (tw, _, w) in enumerate(gr):
                    cls = "k" if R.norm(w) in amar else ("n" if any(ch.isdigit() for ch in w) else "")
                    sid = f"s{k}_{j2}"
                    spans.append(f'<span id="{sid}" class="{cls}">{R.esc(w)}</span>')
                    nxt = gr[j2 + 1][0] if j2 + 1 < len(gr) else b
                    self.js.append(f"tl.fromTo('#{sid}',{{opacity:0,y:14}},{{opacity:1,y:0,duration:.14,ease:'power2.out',immediateRender:false}},{tw:.3f});"
                                   f"tl.set('#{sid}',{{className:'{cls} on'}},{tw:.3f});tl.set('#{sid}',{{className:'{cls}'}},{nxt:.3f});")
                self.html_extra += f'<div class="sn" id="sn{k}">{" ".join(spans)}</div>'
                self.js.append(f"tl.set('#sn{k}',{{opacity:1}},{a:.3f});tl.set('#sn{k}',{{opacity:0}},{b:.3f});")
                k += 1

    def t(self, i, palabra=None, off=0.0):
        sys.path.insert(0, str(RAIZ))
        import reels as R
        t0, d, pal = self.beats[i]
        return (R.tiempo_palabra(pal, palabra, t0) if palabra else t0) + off

    def d(self, i):
        return self.beats[i][1]

    def render(self, nombre=None, musica=None, vol_musica=.09, pie=None):
        super().render(nombre or self.nombre, musica, vol_musica, pie)
