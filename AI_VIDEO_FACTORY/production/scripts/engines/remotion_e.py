"""Motor Remotion (React): titulos animados e graficos de dados."""
import json, tempfile
from pathlib import Path
from production.scripts.lib import ROOT
from production.scripts.engines.common import sh, visual, titulo_de


def render(scene, dur, w, h, fps, out, cfg):
    dados = visual(scene, "dados")
    comp = "Chart" if dados else "Motion"
    props = {"titulo": titulo_de(scene), "subtitulo": visual(scene, "subtitulo", ""), "cor1": visual(scene, "cor1", "#0b1026"),
             "cor2": visual(scene, "cor2", "#ff6a3d"), "duracao": dur, "largura": w, "altura": h}
    if dados: props["dados"] = dados
    p = Path(tempfile.gettempdir()) / f"rm_props_{abs(hash(str(out)))}.json"
    p.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
    sh(["cmd", "/c", "npx", "remotion", "render", "src/index.ts", comp, str(out), f"--props={p}"], cwd=ROOT / "remotion")
    return out
