"""Motor One Take (PolyForm Noncommercial 1.0.0!): palavras cineticas -> marca com letras caindo -> tag -> staccato -> cartao final.
Uso COMERCIAL exige a licenca onetake Pro (https://onetakemotion.com). Usa a biblioteca de movimentos (motion.js) da skill instalada."""
import hashlib, html, json, shutil, sys
from pathlib import Path
from production.scripts.lib import ROOT
from production.scripts.engines.common import sh, visual, titulo_de

SKILL = Path.home() / ".claude" / "skills" / "onetake"
TPL = """<!DOCTYPE html><html lang="pt"><head><meta charset="utf-8"><title>onetake</title><style>
:root{--bg:%(bg)s;--ink:#f4f1ea;--accent:%(ac)s}
html,body{margin:0;width:%(W)dpx;height:%(H)dpx;overflow:hidden;background:var(--bg)}body{font-family:Inter,system-ui,Arial,sans-serif;color:var(--ink)}
.abs{position:absolute;left:0;right:0;text-align:center;will-change:transform,opacity;padding:0 %(pad)dpx;box-sizing:border-box}
#w1{top:40%%;font-size:%(f1)dpx;font-weight:500;letter-spacing:-.02em}#w1 span{display:inline-block;margin:0 .14em}#w1 .hl{color:var(--accent)}
#mark{top:34%%;font-family:Georgia,serif;font-size:%(f2)dpx;white-space:nowrap}#mark span{display:inline-block;transform-origin:50%% 88%%}
#tag{top:56%%;font-size:%(f3)dpx;color:#b9b6c9}#tag b{color:var(--accent)}
#stac{top:42%%;font-size:%(f4)dpx;font-weight:800;letter-spacing:.03em;text-transform:uppercase}
#end{position:absolute;inset:0;background:#05060d;display:flex;align-items:center;justify-content:center;font-family:Georgia,serif;font-size:%(f2)dpx;text-align:center}
</style></head><body><div id="w1" class="abs">%(w1)s</div><div id="mark" class="abs"></div><div id="tag" class="abs">%(tag)s</div>
<div id="stac" class="abs"></div><div id="end">%(end)s</div><script src="motion.js"></script><script>
const FPS=%(fps)d,DUR=%(dur).2f,K=DUR/7; window.__meta={dur:DUR,fps:FPS,w:%(W)d,h:%(H)d};
const {sstep}=OM; const $=id=>document.getElementById(id);
const W1=[0.15,0.50,0.92,1.3].map(x=>x*K),W1_OUT=2.0*K,MARK_IN=2.1*K,TAG_IN=2.9*K,ST=%(st)s;
const STAC=ST.map((w,i)=>[(4.4+i*.3)*K,w]),STAC_END=5.9*K,END_T=5.9*K;
const mk=$('mark'); const L=[...%(marca)s].map(c=>{const s=document.createElement('span');s.innerHTML=c===' '?'&nbsp;':c;mk.appendChild(s);return s});
function seek(t){const o=sstep(W1_OUT,W1_OUT+.22,t);$('w1').style.opacity=1-o;$('w1').style.transform=`translateY(${-o*40}px)`;
 [...$('w1').children].forEach((s,i)=>{const w=OM.wordRise(t,W1[i]);s.style.opacity=w.op;s.style.transform=`translateY(${w.y}px) scale(${w.s})`});
 mk.style.opacity=(t>=MARK_IN&&t<STAC[0][0]-0.1)?1:0;L.forEach((s,i)=>{const d=OM.letterDrop(t,MARK_IN,i);s.style.opacity=d.op;s.style.transform=`translateY(${d.y}px) scale(${1+d.sq*.6},${1-d.sq})`});
 const tg=OM.wordRise(t,TAG_IN,{zeta:.55,omega:20,dist:18});$('tag').style.opacity=t<STAC[0][0]-0.1?tg.op:0;$('tag').style.transform=`translateY(${tg.y}px)`;
 const st=OM.staccato(t,STAC);$('stac').textContent=st.word;$('stac').style.opacity=(t>=STAC[0][0]&&t<STAC_END)?1:0;$('end').style.opacity=t>=END_T?1:0;return Promise.resolve()}
window.__seek=async t=>{await seek(t);return true};window.__ready=document.fonts.ready.then(()=>seek(0));
</script></body></html>"""


def render(scene, dur, w, h, fps, out, cfg):
    if cfg.get("uso_comercial"):
        raise PermissionError("One Take e Noncommercial: para uso comercial compre a licenca Pro (onetakemotion.com) ou use outro motor")
    d = ROOT / "engines" / "onetake_demo" / ("c_" + hashlib.md5((str(scene) + f"{w}{h}{dur}").encode()).hexdigest()[:8])
    d.mkdir(parents=True, exist_ok=True)
    shutil.copy2(SKILL / "lib" / "motion.js", d / "motion.js")
    words = (titulo_de(scene, 3) + " ").split()[:3]
    w1 = "".join(f"<span{' class=hl' if i == len(words) - 1 else ''}>{html.escape(x)}</span>" for i, x in enumerate(words))
    u = w / 1920 if w >= h else w / 1080
    p = dict(bg=visual(scene, "cor1", "#0e1020"), ac=visual(scene, "cor2", "#ff6a3d"), W=w, H=h, pad=int(60 * u), f1=int(76 * u),
             f2=int(150 * u), f3=int(40 * u), f4=int(96 * u), w1=w1, tag=html.escape(visual(scene, "subtitulo", "") or ""),
             end=html.escape(visual(scene, "marca", "") or ""), fps=fps, dur=dur,
             st=json.dumps(visual(scene, "palavras", ["ideia", "roteiro", "imagem", "vídeo"])[:4], ensure_ascii=False),
             marca=json.dumps((visual(scene, "marca", "") or titulo_de(scene, 2)).upper(), ensure_ascii=False))
    (d / "comp.html").write_text(TPL % p, encoding="utf-8")
    sh([sys.executable, SKILL / "scripts" / "render.py", "comp.html", "--out", out, "--fps", fps, "--shutter", 0,
        "--workers", 3, "--width", w, "--height", h], cwd=d)
    return out
