"""Motor LOW-POLY 3D EXPLAINER: Three.js (WebGL) em Chrome headless, quadro a quadro, com a biblioteca low-poly reutilizavel
(AI-VIDEO-FACTORY/SYSTEM/LIBRARY/lowpoly). Cena = spec JSON: objetos da biblioteca + animacoes + camera + textos/icones.
Cada render COPIA a biblioteca para a pasta de trabalho do projeto (assets proprios; o projeto nao le a pasta compartilhada)."""
import hashlib, json, shutil
from production.scripts.lib import WORK
from production.scripts.engines.common import visual, titulo_de
from production.scripts.engines.lemo_e import render_dir
from pathlib import Path

LIB = Path(__file__).resolve().parents[3].parent / "AI-VIDEO-FACTORY" / "SYSTEM" / "LIBRARY" / "lowpoly"
PAGE = """<!DOCTYPE html><html><head><meta charset="utf-8"><style>
html,body{margin:0;background:#000;overflow:hidden}canvas{display:block;width:100vw;height:100vh}#ov{position:fixed;inset:0;pointer-events:none}
.tx{position:absolute;left:50%%;display:flex;align-items:center;gap:calc(var(--u)*18px);white-space:normal;text-align:center;width:90vw;justify-content:center;line-height:1.02;font-family:'Arial Black',Impact,Arial,sans-serif;font-weight:900;
 font-size:calc(var(--u)*100px);letter-spacing:.01em;text-transform:uppercase;-webkit-text-stroke:calc(var(--u)*12px) #111;paint-order:stroke fill;
 text-shadow:0 calc(var(--u)*10px) 0 #111;transform-origin:50%% 50%%;opacity:0}
.tx.topo{top:7%%}.tx.meio{top:42%%}.tx.baixo{top:56%%}.tx i{display:block;width:calc(var(--u)*130px);height:calc(var(--u)*130px)}.tx svg{width:100%%;height:100%%}
</style></head><body><canvas id="c"></canvas><div id="ov"></div>
<script>window.SPEC=%(spec)s;</script><script type="module" src="runtime.js"></script></body></html>"""


def _padrao(scene, dur):
    return {"dur": dur, "camera": {"tipo": "orbita", "a0": 0.2, "a1": 1.1, "r0": 14, "r1": 11, "h0": 6, "h1": 4, "alvo": [0, 1.6, 0]},
            "objetos": [{"tipo": "ground"}, {"tipo": "house", "constroi": {"fundacao": 0.05, "paredes": 0.2, "telhado": 0.4, "porta": 0.55, "janelas": 0.65, "chamine": 0.8}}, {"tipo": "tree", "pos": [4, 0, 1]}, {"tipo": "tree", "args": ["pinheiro"], "pos": [-4, 0, 2]}],
            "textos": [{"texto": titulo_de(scene, 4), "t": 0.05, "dur": 0.8, "pos": "topo", "cor": "#ffd400"}]}


def render(scene, dur, w, h, fps, out, cfg):
    spec = dict(visual(scene, "lowpoly") or _padrao(scene, dur)); spec["dur"] = dur
    d = WORK / ("lowpoly_" + hashlib.md5((json.dumps(spec, sort_keys=True) + f"{w}{h}").encode()).hexdigest()[:8]); d.mkdir(parents=True, exist_ok=True)
    for f in ("lib.js", "runtime.js"): shutil.copy2(LIB / f, d / f)
    (d / "index.html").write_text(PAGE % {"spec": json.dumps(spec, ensure_ascii=False)}, encoding="utf-8")
    sz = (w // 2, h // 2) if cfg["qualidade"] == "baixa" else (w, h)   # baixa: renderiza em meia resolucao (a montagem amplia)
    return render_dir(d, sz[0], sz[1], fps, out, workers=3)
