"""Motor Collage B-Roll (vox-studio, MIT, 100% local): colagem de papel com camera, recortes, mapas e contadores."""
import json, re
from pathlib import Path
from production.scripts.lib import ROOT
from production.scripts.engines.common import sh, visual, titulo_de

VOX = ROOT / "engines" / "vox-studio"
FORMATOS = {True: "16:9", False: "9:16"}
BGS = ["#c1121f", "#2a9d8f", "#f2b134", "#264653", "#e76f51"]


def _scene(i, scene, dur, landscape=False):
    t = titulo_de(scene, 4).upper(); words = t.split(); head = "\n".join([" ".join(words[:2]), " ".join(words[2:])]).strip()
    if landscape: head = " ".join(words[:3])   # em 16:9 o titulo de 2 linhas estoura o topo do quadro
    cx, cy, k = (960, 620, 0.75) if landscape else (540, 900, 1.0)   # a tela do vox-studio e 1080x1920 (9:16) ou 1920x1080 (16:9)
    el = []
    num = re.search(r"(\d+(?:[.,]\d+)?)\s*(%|mil|milh|bilh)?", scene["narracao"])
    dados = visual(scene, "dados")
    if dados or num:
        v = float(dados[0]["valor"]) if dados else float(num.group(1).replace(",", "."))
        el = [{"type": "paper", "shape": "circle", "r": int(330 * k), "x": cx, "y": cy, "color": "#e76f51", "ht": "#9d0208", "loop": {"anim": "pulse", "amp": 0.015}},
              {"type": "counter", "x": cx, "y": cy, "value": {"from": 0, "to": v, "at": 0.2, "dur": min(1.8, dur * .4), "ease": "out"}, "suffix": "%" if num and num.group(2) == "%" else "", "enter": "pop"}]
    else:
        el = [{"type": "halftone", "color": "#6a040f", "x": -200, "y": cy},
              {"type": "starburst", "x": cx, "y": cy, "r": int(300 * k), "color": "#ffd60a", "enter": {"anim": "pop", "at": 0.3}, "loop": {"anim": "spin", "speed": 0.3}},
              {"type": "newspaper", "x": cx, "y": cy, "rot": 0.1 * (-1) ** i, "enter": {"anim": "pop", "at": 0.6}}]
    return {"id": f"{i}-cena", "dur": dur, "bg": visual(scene, "bg", BGS[i % len(BGS)]), "camera": {"move": "push_in", "amount": 0.08},
            "headline": {"text": head, "style": "dark"}, "elements": el, **({"transition": "tear"} if i else {})}


def render(scene, dur, w, h, fps, out, cfg):
    landscape = w >= h
    story = {"title": "cena", "lang": "pt", "format": FORMATOS[landscape], "theme": visual(scene, "tema", "vox-news"), "audio": {"sfx": False},
             "sources": [], "scenes": [_scene(1, scene, dur, landscape)]}
    sp = Path(out).with_suffix(".story.json"); sp.write_text(json.dumps(story, ensure_ascii=False), encoding="utf-8")
    sh(["node", "src/cli.js", "render", sp, "-o", out, "--quality", "draft" if cfg["qualidade"] == "baixa" else "standard", "--no-voice"], cwd=VOX)
    return out
