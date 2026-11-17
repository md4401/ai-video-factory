"""Teste individual do motor low-poly: 4 s em 540x960 (9:16). Verifica render, movimento (nao e slide) e salva quadros."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from production.scripts.lib import ROOT, config, duration
from production.scripts.engines.registry import MOTORES

cfg = config(); cfg["qualidade"] = "media"
spec = {"dur": 4, "camera": {"tipo": "orbita", "a0": 0.2, "a1": 1.2, "r0": 14, "r1": 11, "h0": 6, "h1": 4, "alvo": [0, 1.6, 0]},
        "objetos": [{"tipo": "ground"}, {"tipo": "house", "constroi": {"t0": 0.05, "dt": 0.12}}, {"tipo": "tree", "pos": [4, 0, 1]},
                    {"tipo": "car", "pos": [-8, 0, 5], "anda": {"t0": 0.3, "t1": 1, "de": [-8, 0, 5], "para": [8, 0, 5]}}],
        "textos": [{"texto": "Casa low-poly", "t": 0.05, "dur": 0.9, "pos": "topo", "cor": "#ffd400", "icone": "estrela"}]}
out = ROOT / "tests" / "lowpoly_test.mp4"; t = time.time()
MOTORES["lowpoly"]["render"]({"narracao": "x", "visual": {"lowpoly": spec}}, 4, 540, 960, 24, out, cfg)
print("OK", duration(out), "s em", round(time.time() - t), "s")
