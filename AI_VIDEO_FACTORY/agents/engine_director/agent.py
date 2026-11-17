"""VIDEO ENGINE DIRECTOR: analisa o briefing e cada cena e escolhe o motor de producao mais adequado.
Motores: hyperframes | remotion | collage | onetake | lemo | blender. Pode combinar varios (video hibrido).
Respeita disponibilidade real (instalado) e licenca (One Take e Noncommercial: bloqueado se cfg.uso_comercial)."""
import json, re
from pathlib import Path
from production.scripts.lib import claude_json
from production.scripts.engines.registry import MOTORES, disponiveis

SYSTEM = (Path(__file__).parent / "prompt.md").read_text(encoding="utf-8")

# palavras-chave -> motor preferido (ordem de prioridade para o motor PRINCIPAL do projeto)
REGRAS = [
    ("lowpoly",     r"low.?poly|\bcasas?\b|constru[cç][aã]o|constru[ií]d|explicativo 3d|arquitetura|reels 3d|anima[cç][aã]o 3d educativa"),
    ("blender",     r"\b3d\b|personagem 3d|ambiente 3d|simula[cç][aã]o|tridimensional|blender"),
    ("remotion",    r"gr[aá]fico|dados|estat[ií]stic|infogr[aá]fico|dashboard|barras|apresenta[cç][aã]o"),
    ("collage",     r"colagem|recortes?|b-?roll|not[ií]cia|document[aá]rio|vox|mapa|hist[oó]ria de|explicativo com imagens"),
    ("onetake",     r"produto|lan[cç]amento|launch|trailer|teaser|cinematogr[aá]fic|filme|comercial|an[uú]ncio"),
    ("lemo",        r"estilo|noir|aquarela|ukiyo|cinema|dire[cç][aã]o de arte|filme estilizado"),
    ("hyperframes", r"reels?|tiktok|shorts?|texto animado|motion|t[ií]tulo|cita[cç][aã]o|explicativo|explica|tutorial|educativ"),
]
HIBRIDO = r"h[ií]brido|combine|misture|v[aá]rios motores|multi.?motor"
DADOS = r"\d+\s*(%|mil|milh|bilh|por cento)|gr[aá]fico|cresc|estat[ií]stic"
TRES_D = r"\b3d\b|planeta|cidade|rob[oô]|personagem|ambiente tridimensional"


def _livre(k, disp): return disp.get(k, False)


def _principal(briefing, disp):
    for motor, rx in REGRAS:
        if re.search(rx, briefing, re.I) and _livre(motor, disp):
            return motor
    # fallback por disponibilidade: onetake/lemo para "cinematografico", senao hyperframes
    for k in ("hyperframes", "remotion", "collage"):
        if _livre(k, disp): return k
    raise RuntimeError("nenhum motor disponivel")


def _cena(scene, principal, i, n, hibrido, disp, briefing=""):
    t = scene["narracao"]
    if scene.get("engine") and _livre(scene["engine"], disp):
        return scene["engine"], "definido na cena"
    if (scene.get("visual") or {}).get("dados") and _livre("remotion", disp):
        return "remotion", "cena com dados -> grafico animado"
    if re.search(TRES_D, t, re.I) and _livre("blender", disp) and principal == "blender":
        return "blender", "3D necessario"
    if hibrido:
        # projeto hibrido: cada cena vai para o motor que melhor faz AQUELE papel narrativo
        if re.search(DADOS, t, re.I) and _livre("remotion", disp): return "remotion", "numeros/crescimento -> grafico Remotion"
        if i == 0:
            for m in ("onetake", "lemo"):
                if _livre(m, disp) and re.search(r"cinematogr|filme|trailer|lan[cç]amento|produto", briefing, re.I): return m, "abertura cinematografica"
            return principal, "abertura no motor principal"
        if i == n - 1 and _livre("hyperframes", disp): return "hyperframes", "fechamento explicativo (texto cinetico + pontos)"
        if _livre("collage", disp) and (i % 2 == 0): return "collage", "cena ilustrativa -> colagem"
        if _livre("hyperframes", disp): return "hyperframes", "cena de texto -> HyperFrames"
    return principal, "motor principal do projeto"


def _visual_offline(scene, i, cfg):
    """Campos visuais minimos derivados da narracao (o Claude, com API ou via skills, produz algo muito mais rico)."""
    v = dict(scene.get("visual") or {}); t = scene["narracao"]
    clauses = [c.strip(" .") for c in re.split(r"[,;:]| e | mas ", t) if len(c.strip()) > 8][:3]
    v.setdefault("titulo", " ".join(t.split()[:5]).rstrip(",.;:"))
    v.setdefault("subtitulo", clauses[0] if clauses else "")
    v.setdefault("pontos", clauses[1:] if len(clauses) > 1 else [])
    pal = [("#0b1026", "#ff6a3d"), ("#101a2e", "#35d0ba"), ("#1b1030", "#ff4d8d"), ("#0e1f1a", "#ffd166")][i % 4]
    v.setdefault("cor1", pal[0]); v.setdefault("cor2", pal[1])
    return v


def planejar(briefing, cenas, cfg):
    disp = disponiveis(cfg)
    avisos = []
    if cfg.get("uso_comercial") and not disp.get("onetake") and any(k in briefing.lower() for k in ("produto", "lançamento", "cinematogr")):
        avisos.append("One Take bloqueado: licenca Noncommercial (compre o Pro em onetakemotion.com para uso comercial)")
    principal = _principal(briefing, disp)
    hibrido = bool(re.search(HIBRIDO, briefing, re.I)) or (len({m for m, rx in REGRAS if re.search(rx, briefing, re.I) and disp.get(m)}) >= 2)
    r = claude_json(SYSTEM, json.dumps({"briefing": briefing, "disponiveis": [k for k, v in disp.items() if v],
                                        "cenas": [c["narracao"] for c in cenas]}, ensure_ascii=False), cfg)
    out = []
    for i, c in enumerate(cenas):
        ia = (r or {}).get("cenas", [])
        if i < len(ia) and ia[i].get("engine") in MOTORES and _livre(ia[i]["engine"], disp):
            motor, porque = ia[i]["engine"], ia[i].get("porque", "escolha do Claude")
            c["visual"] = {**ia[i].get("visual", {}), **(c.get("visual") or {})}
        else:
            motor, porque = _cena(c, principal, i, len(cenas), hibrido, disp, briefing)
        c["engine"] = motor; c["visual"] = _visual_offline(c, i, cfg)
        out.append({"cena": i + 1, "motor": motor, "porque": porque})
    return {"motor_principal": principal, "hibrido": len({o["motor"] for o in out}) > 1, "cenas": out, "avisos": avisos,
            "licencas": {m: MOTORES[m]["licenca"] for m in {o["motor"] for o in out}}}, cenas
