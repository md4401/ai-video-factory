"""Motor Lemo-Opuscar (biblioteca de 99 estilos cinematograficos em codigo). Adaptador generico: renderiza qualquer filme
(pasta com index.html expondo window.READY, window.DUR e window.render(t)) com o toolkit da biblioteca (~/lemo-opuscar).
Os estilos ricos sao AUTORADOS pelo Claude via skill `lemo-opuscar`; sem isso, usa um template noir parametrico.
Licenca: codigo conforme LICENSE da biblioteca; docs CC BY-NC; midia de terceiros mantem licenca propria (ver CREDITS)."""
import hashlib, json
from pathlib import Path
from production.scripts.lib import ROOT
from production.scripts.engines.common import sh, chrome_shell, visual, titulo_de

LIB = Path.home() / "lemo-opuscar"
TPL = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>html,body{margin:0;background:#0b0b10;overflow:hidden}canvas{display:block}</style></head><body>
<canvas id="c" width="%(W)d" height="%(H)d"></canvas><script>
const c=document.getElementById('c'),g=c.getContext('2d'),DUR=%(dur).2f,W=%(W)d,H=%(H)d,u=Math.min(W,H)/1080;
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x),T=%(t)s,S=%(s)s,AC='%(ac)s';
function wrap(txt,x,y,maxw,lh){const ws=txt.split(' ');let l='';for(const w of ws){const t=l?l+' '+w:w;if(g.measureText(t).width>maxw&&l){g.fillText(l,x,y);l=w;y+=lh}else l=t}g.fillText(l,x,y);return y}
function noise(t){for(let i=0;i<900;i++){g.fillStyle=`rgba(255,255,255,${Math.abs(Math.sin(i*12.9898+Math.floor(t*24)*78.233))*0.05})`;g.fillRect((i*977)%%W,(i*613)%%H,2,2)}}
window.render=t=>{const gr=g.createLinearGradient(0,0,W,H);gr.addColorStop(0,'#0b0b10');gr.addColorStop(1,`hsl(${220+t*10},45%%,${14+t*2}%%)`);g.fillStyle=gr;g.fillRect(0,0,W,H);
 for(let k=0;k<5;k++){const r=(120+ease((t-k*.25)/2.2)*700)*u;g.strokeStyle=AC+Math.round(128*(1-ease((t-k*.25)/2.2))).toString(16).padStart(2,'0');g.lineWidth=4*u;g.beginPath();g.arc(W/2,H/2,r,0,7);g.stroke()}
 const a=ease((t-.5)/.8);g.globalAlpha=a;g.textAlign='center';g.fillStyle='#f4f1ea';g.font=`bold ${96*u}px Georgia`;const y=wrap(T,W/2,H/2-30*u+(1-a)*40,W*.86,110*u);
 g.font=`${38*u}px Arial`;g.fillStyle=AC;g.fillText(S,W/2,y+80*u);g.globalAlpha=1;noise(t);return true};
window.READY=true;window.DUR=DUR;</script></body></html>"""


def render_dir(demo, w, h, fps, out, workers=3):
    sh(["node", "core/render/video.mjs", demo, "--fps", fps, "--workers", workers, "--size", f"{w}x{h}", "--out", out],
       cwd=LIB, env={"PLAYWRIGHT_CHROME": chrome_shell()})
    return out


def render(scene, dur, w, h, fps, out, cfg):
    d = ROOT / "engines" / "lemo_demo" / ("c_" + hashlib.md5((str(scene) + f"{w}{h}{dur}").encode()).hexdigest()[:8])
    d.mkdir(parents=True, exist_ok=True)
    (d / "index.html").write_text(TPL % dict(W=w, H=h, dur=dur, t=json.dumps(titulo_de(scene, 6), ensure_ascii=False),
                                              s=json.dumps(visual(scene, "subtitulo", "") or "", ensure_ascii=False),
                                              ac=visual(scene, "cor2", "#ff6a3d")), encoding="utf-8")
    return render_dir(d, w, h, fps, out)
