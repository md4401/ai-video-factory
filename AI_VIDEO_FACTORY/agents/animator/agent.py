"""AGENTE 4 - Animador: movimento de camera, animacao de objetos e transicoes."""
import json
from pathlib import Path
from production.scripts.lib import claude_json

SYSTEM = (Path(__file__).parent / "prompt.md").read_text(encoding="utf-8")
CAMERAS = ["aproximar", "orbita", "afastar", "panoramica"]
ANIM = {"rover": "andar", "anel": "girar", "esfera": "girar", "toro": "girar", "cubo": "girar", "boneco": "pular", "domo": "pulsar"}


def animate(plan, scenes, cfg):
    r = claude_json(SYSTEM, json.dumps({"estilo": plan["estilo"], "cenas": [
        {"narracao": s["narracao"], "objetos": [o["tipo"] for o in s["objetos"]]} for s in scenes]}, ensure_ascii=False), cfg)
    mov = r.get("cenas") if isinstance(r, dict) else None
    for i, s in enumerate(scenes):
        m = mov[i] if mov and i < len(mov) else {}
        s["camera"] = m.get("camera", CAMERAS[i % len(CAMERAS)])
        s["transicao"] = m.get("transicao", "fade")
        anims = m.get("animacoes", [])
        for j, o in enumerate(s["objetos"]):
            o["animacao"] = anims[j] if j < len(anims) else ANIM.get(o["tipo"], "nenhuma")
    return scenes
