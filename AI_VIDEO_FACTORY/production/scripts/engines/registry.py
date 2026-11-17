"""Registro dos motores: capacidades, licencas, disponibilidade REAL e funcao de render."""
from production.scripts.lib import ROOT, blender
from production.scripts.engines import blender_e, collage_e, hyperframes_e, lemo_e, onetake_e, remotion_e, lowpoly_e


def _ok(f):
    try:
        f(); return True
    except Exception:
        return False


MOTORES = {
    "hyperframes": {"render": hyperframes_e.render, "licenca": "Apache-2.0", "comercial": True,
                    "forte": "texto cinetico, explicativos, reels, GSAP",
                    "disponivel": lambda: (ROOT / "hyperframes" / "node_modules" / "hyperframes").exists()},
    "remotion": {"render": remotion_e.render, "licenca": "Remotion License (gratis p/ individuos e equipes pequenas)", "comercial": True,
                 "forte": "graficos e dados, templates React, social",
                 "disponivel": lambda: (ROOT / "remotion" / "node_modules" / "remotion").exists()},
    "collage": {"render": collage_e.render, "licenca": "MIT (vox-studio)", "comercial": True,
                "forte": "b-roll em colagem, noticia/explicativo com recortes, mapas, contadores",
                "disponivel": lambda: (ROOT / "engines" / "vox-studio" / "node_modules").exists()},
    "onetake": {"render": onetake_e.render, "licenca": "PolyForm Noncommercial 1.0.0 (comercial = onetake Pro, US$79)", "comercial": False,
                "forte": "filmes de produto, lancamentos, camera continua",
                "disponivel": lambda: (onetake_e.SKILL / "lib" / "motion.js").exists()},
    "lemo": {"render": lemo_e.render, "licenca": "conforme LICENSE da biblioteca; midia de terceiros com licenca propria", "comercial": True,
             "forte": "99 estilos cinematograficos, direcao de arte",
             "disponivel": lambda: (lemo_e.LIB / "node_modules").exists()},
    "lowpoly": {"render": lowpoly_e.render, "licenca": "Three.js (MIT) + biblioteca propria", "comercial": True,
                "forte": "explicativos 3D low-poly estilo reels: casas, construcoes, cidades, personagens, camera cinematografica",
                "disponivel": lambda: (lemo_e.LIB / "node_modules" / "three").exists() and (lowpoly_e.LIB / "runtime.js").exists()},
    "blender": {"render": blender_e.render, "licenca": "GPL (Blender)", "comercial": True,
                "forte": "3D real, personagens, ambientes, simulacao",
                "disponivel": lambda: _ok(blender)},
}


def disponiveis(cfg):
    """Motor disponivel = instalado E permitido pela licenca para o uso configurado (uso_comercial)."""
    return {k: v["disponivel"]() and (v["comercial"] or not cfg.get("uso_comercial")) for k, v in MOTORES.items()}
