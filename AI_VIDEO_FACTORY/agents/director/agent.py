"""AGENTE 1 - Diretor de Producao: define estilo, duracao e numero de cenas."""
from pathlib import Path
from production.scripts.lib import claude_json

SYSTEM = (Path(__file__).parent / "prompt.md").read_text(encoding="utf-8")


def plan(cfg):
    dur = cfg["duracao_segundos"]
    mx = cfg["formatos"][cfg["formato"]].get("max_seg")
    if mx: dur = min(dur, mx)
    r = claude_json(SYSTEM, f"Tema: {cfg['tema']}\nDuracao: {dur}s\nEstilo: {cfg['estilo_visual']}\nIdioma: {cfg['idioma']}", cfg)
    if r and r.get("n_cenas"):
        n = max(2, min(10, int(r["n_cenas"])))
        return {"titulo": r.get("titulo", cfg["tema"]), "estilo": r.get("estilo", cfg["estilo_visual"]),
                "duracao": dur, "n_cenas": n}
    return {"titulo": cfg["tema"], "estilo": cfg["estilo_visual"], "duracao": dur,
            "n_cenas": 3 if dur <= 30 else max(3, round(dur / 8))}
