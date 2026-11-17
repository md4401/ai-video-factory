"""AGENTE 2 - Roteirista: roteiro, narracao e divisao em cenas."""
import json
from pathlib import Path
from production.scripts.lib import claude_json

SYSTEM = (Path(__file__).parent / "prompt.md").read_text(encoding="utf-8")

MARTE = ["No ano de dois mil cento e cinquenta, a primeira grande cidade de Marte desperta sob um ceu alaranjado.",
         "Torres de vidro e cupulas pressurizadas abrigam milhares de pessoas, enquanto rovers cruzam as planicies vermelhas.",
         "Quando a noite chega, a cidade brilha como uma promessa: a humanidade encontrou um novo lar."]


def write(plan, cfg):
    r = claude_json(SYSTEM, json.dumps({"tema": cfg["tema"], "n_cenas": plan["n_cenas"], "duracao": plan["duracao"],
                                        "idioma": cfg["idioma"], "estilo": plan["estilo"]}, ensure_ascii=False), cfg)
    if r and isinstance(r.get("cenas"), list) and r["cenas"]:
        return [{"narracao": c["narracao"], "duracao": float(c.get("duracao", plan["duracao"] / len(r["cenas"])))}
                for c in r["cenas"]]
    # offline
    d = plan["duracao"] / plan["n_cenas"]
    if "marte" in cfg["tema"].lower():
        txt = MARTE
    else:
        txt = [f"Hoje vamos falar sobre {cfg['tema']}."] + \
              ["Cada detalhe revela algo novo sobre o assunto."] * (plan["n_cenas"] - 2) + ["Obrigado por assistir."]
    return [{"narracao": t, "duracao": d} for t in txt[:plan["n_cenas"]]]
