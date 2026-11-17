"""Motor HyperFrames (HTML + GSAP -> MP4): texto cinetico / explicativo. Gera a composicao a partir da cena e renderiza."""
import hashlib, html, shutil
from pathlib import Path
from production.scripts.lib import ROOT
from production.scripts.engines.common import sh, visual, titulo_de

HF = ROOT / "hyperframes"


def _html(scene, dur, w, h):
    t = html.escape(titulo_de(scene)); pts = [html.escape(p) for p in (visual(scene, "pontos") or [])][:4]
    c1, c2 = visual(scene, "cor1", "#0b1026"), visual(scene, "cor2", "#ff6a3d"); sub = html.escape(visual(scene, "subtitulo", ""))
    u = w / 1920 if w >= h else w / 1080
    lis = "".join(f'<li class="pt">{p}</li>' for p in pts)   # itens de fluxo dentro de UM clip (class=clip vira posicao absoluta)
    return f"""<!doctype html><html lang="pt"><head><meta charset="UTF-8"><meta name="viewport" content="width={w}, height={h}">
<script src="gsap.min.js"></script><style>
*{{margin:0;padding:0;box-sizing:border-box}}html,body{{width:{w}px;height:{h}px;overflow:hidden;background:{c1}}}
#root{{width:100%;height:100%;font-family:Arial,Helvetica,sans-serif;color:#fff;
 background:radial-gradient(circle at 20% 15%,{c2}55,transparent 55%),{c1}}}
#box{{position:absolute;left:{int(110*u)}px;right:{int(110*u)}px;top:0;bottom:0;display:flex;flex-direction:column;justify-content:center}}
#t{{font-size:{int(118*u)}px;font-weight:800;line-height:1.05;letter-spacing:-.02em}}
#bar{{height:{int(10*u)}px;width:{int(520*u)}px;background:{c2};border-radius:6px;margin:{int(34*u)}px 0;transform-origin:left}}
#s{{font-size:{int(52*u)}px;color:#d8d6e6}}
ul{{list-style:none;margin-top:{int(36*u)}px}}.pt{{font-size:{int(54*u)}px;margin:{int(14*u)}px 0;padding-left:{int(34*u)}px;border-left:{int(8*u)}px solid {c2}}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{dur}" data-width="{w}" data-height="{h}">
<div id="box" class="clip" data-start="0" data-duration="{dur}" data-track-index="0">
<h1 id="t">{t}</h1><div id="bar"></div><p id="s">{sub}</p><ul>{lis}</ul></div></div>
<script>const tl=gsap.timeline({{paused:true}});
tl.fromTo("#t",{{opacity:0,y:60,filter:"blur(10px)"}},{{opacity:1,y:0,filter:"blur(0px)",duration:.7,ease:"power4.out"}},0.1);
tl.fromTo("#bar",{{scaleX:0}},{{scaleX:1,duration:.6,ease:"power3.out"}},0.5);
tl.fromTo("#s",{{opacity:0,y:30}},{{opacity:1,y:0,duration:.6,ease:"power3.out"}},0.7);
tl.fromTo(".pt",{{opacity:0,x:-50}},{{opacity:1,x:0,duration:.5,stagger:.35,ease:"power3.out"}},1.1);
window.__timelines["main"]=tl;tl.seek(0);</script></body></html>"""


def render(scene, dur, w, h, fps, out, cfg):
    d = HF / ("cena_" + hashlib.md5((str(scene) + f"{w}x{h}{dur}").encode()).hexdigest()[:8]); d.mkdir(exist_ok=True)
    shutil.copy2(HF / "node_modules" / "gsap" / "dist" / "gsap.min.js", d / "gsap.min.js")
    for f in ("hyperframes.json", "meta.json", "package.json"): shutil.copy2(HF / "piloto" / f, d / f)
    (d / "index.html").write_text(_html(scene, dur, w, h), encoding="utf-8")
    sh(["node", HF / "node_modules" / "hyperframes" / "bin" / "hyperframes.mjs", "render", d, "-o", out, "--fps", fps, "-q", "draft" if cfg["qualidade"] == "baixa" else "looks", "--quiet"], cwd=HF)
    return out
