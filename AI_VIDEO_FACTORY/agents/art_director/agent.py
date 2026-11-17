"""AGENTE 3 - Diretor de Arte 3D: ambiente, objetos, materiais e luz de cada cena."""
import json
from pathlib import Path
from production.scripts.lib import claude_json

SYSTEM = (Path(__file__).parent / "prompt.md").read_text(encoding="utf-8")


def _marte(i, n):
    verm, neon = [0.55, 0.18, 0.08], [0.1, 0.8, 1.0]
    torres = [{"tipo": "torre", "cor": [0.7, 0.7, 0.8], "pos": [x, y, 0], "escala": e, "brilho": b}
              for x, y, e, b in ((-2.5, 1.5, 0.45, 0), (2.8, 2.0, 0.6, 0), (4.5, -1, 0.4, 0), (-4.5, 2.5, 0.5, 0))]
    if i == 0:
        return {"ambiente": {"cor_fundo": [0.75, 0.38, 0.2], "cor_chao": verm}, "luz": "dramatica",
                "objetos": [{"tipo": "domo", "cor": [0.6, 0.75, 0.9], "pos": [0, 1, 0], "escala": 2.2, "brilho": 0.4}] + torres[:3]}
    if i == 1:
        return {"ambiente": {"cor_fundo": [0.7, 0.35, 0.18], "cor_chao": verm}, "luz": "dia",
                "objetos": torres + [{"tipo": "rover", "cor": [0.9, 0.9, 0.9], "pos": [0, -1.5, 0], "escala": 1.0},
                                     {"tipo": "anel", "cor": neon, "pos": [0, 2.5, 4], "escala": 1.2, "brilho": 6}]}
    return {"ambiente": {"cor_fundo": [0.01, 0.01, 0.05], "cor_chao": [0.25, 0.08, 0.05]}, "luz": "noite",
            "objetos": [{"tipo": "domo", "cor": neon, "pos": [0, 1, 0], "escala": 2.2, "brilho": 3}] +
                       [dict(t, brilho=2.5, cor=neon) for t in torres] +
                       [{"tipo": "esfera", "cor": [0.2, 0.5, 1], "pos": [-5, 7, 5], "escala": 0.7, "brilho": 4}]}


def _generico(i, n):
    cores = [[0.1, 0.4, 1], [1, 0.4, 0.1], [0.2, 0.9, 0.4]]
    return {"ambiente": {"cor_fundo": [0.03, 0.04, 0.1], "cor_chao": [0.15, 0.15, 0.2]}, "luz": ["dia", "dramatica", "suave"][i % 3],
            "objetos": [{"tipo": ["esfera", "cubo", "toro"][i % 3], "cor": cores[i % 3], "pos": [0, 0, 1], "escala": 1.2}]}


def design(plan, scenes, cfg):
    r = claude_json(SYSTEM, json.dumps({"tema": cfg["tema"], "estilo": plan["estilo"], "cenas": [s["narracao"] for s in scenes]},
                                       ensure_ascii=False), cfg)
    vis = r.get("cenas") if isinstance(r, dict) else None
    for i, s in enumerate(scenes):
        v = vis[i] if vis and i < len(vis) else (_marte if "marte" in cfg["tema"].lower() else _generico)(i, len(scenes))
        s.update({k: v[k] for k in ("ambiente", "objetos", "luz") if k in v})
    return scenes
