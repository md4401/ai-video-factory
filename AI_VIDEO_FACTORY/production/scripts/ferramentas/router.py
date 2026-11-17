"""Orquestrador inteligente: le o pedido e escolhe a rota/ferramentas conforme o que esta DISPONIVEL agora.
Rotas: 3d (Blender) | motion (Remotion) | ia (geracao por IA, paga) | edicao (FFmpeg + Whisper [+ dublagem])."""
import os, re, shutil
from pathlib import Path
from production.scripts.lib import ROOT, blender, claude_json, ffmpeg
from production.scripts.ferramentas import ia_video

KW = {
    "motion": r"motion graphic|texto animad|t[ií]tulo animad|logo|intro\b|lower third|infogr[aá]fico|apresenta[cç][aã]o|title card|kinetic|slide",
    "ia": r"realista|live.?action|filmagem|fotorreal|trailer|comercial|propaganda|an[uú]ncio|gerad[oa] por ia|text.?to.?video|veo|kling|seedance|runway|ltx",
    "3d": r"\b3d\b|blender|personagem|cidade|cen[aá]rio|planeta|animal|rob[oô]|marte|espa[cç]o|futurista",
    "silencio": r"sil[eê]ncio|pausas?|silence|jump.?cut|corte inteligente",
    "legenda": r"legend|subtitle|caption|transcri",
    "vertical": r"vertical|tiktok|shorts?|reels?|9:16",
    "dublar": r"dubl|traduz|translate|dub\b|\bdub\b",
}


def _tem(k, txt): return bool(re.search(KW[k], txt, re.I))


def ferramentas(cfg):
    """Disponibilidade REAL de cada ferramenta neste computador."""
    def ok(f):
        try: f(); return True
        except Exception: return False
    try: import faster_whisper; whisper = True
    except ImportError: whisper = False
    return {"blender": ok(blender), "ffmpeg": ok(ffmpeg), "whisper": whisper,
            "remotion": (ROOT / "remotion" / "node_modules").exists() and bool(shutil.which("node")),
            "ia_video": ia_video.disponiveis(cfg),
            "elevenlabs": bool(os.environ.get("ELEVENLABS_API_KEY")) and "elevenlabs" in cfg.get("servicos_pagos_autorizados", []),
            "claude": bool(os.environ.get("ANTHROPIC_API_KEY"))}


def recomendar(pedido):
    """Categorias do catalogo acionadas pelo pedido -> skills/ferramentas para o Claude Code usar."""
    import json
    cat = json.loads((ROOT / "config" / "catalogo.json").read_text(encoding="utf-8"))["categorias"]
    return {k: {"skills": v.get("skills", []), "ferramentas": v.get("ferramentas", []), "status": v["status"]}
            for k, v in cat.items() if re.search(v["gatilho"], pedido, re.I)}


def decidir(pedido, entrada, cfg):
    """Devolve {rota, acoes, usa, pago, avisos}."""
    t, f, avisos = pedido, ferramentas(cfg), []
    r = claude_json('Classifique o pedido de video. Responda SOMENTE JSON: {"rota": "3d|motion|ia|edicao"}', pedido, cfg) if f["claude"] else None
    rota = (r or {}).get("rota")
    if entrada: rota = "edicao"
    elif rota not in ("3d", "motion", "ia"):
        rota = "motion" if _tem("motion", t) else "ia" if _tem("ia", t) and not _tem("3d", t) else "3d"
    acoes = []
    if rota == "edicao":
        if _tem("silencio", t): acoes.append("remover_silencios")
        if _tem("dublar", t): acoes.append("dublar")
        if _tem("vertical", t): acoes.append("vertical")
        if _tem("legenda", t): acoes.append("legendar")
        if not acoes: acoes = ["remover_silencios", "legendar"]; avisos.append("pedido sem acao clara -> padrao: remover silencios + legendar")
    if rota == "ia" and not f["ia_video"]:
        avisos.append("geracao por IA indisponivel (sem chave e/ou sem autorizacao de servico pago) -> motores locais"); rota = "multi"
    if rota in ("3d", "motion"): rota = "multi"   # o VIDEO ENGINE DIRECTOR escolhe o motor (Blender so quando 3D for realmente necessario)
    usa = {"multi": ["video-engine-director", "ffmpeg", "edge-tts"], "ia": f["ia_video"] + ["ffmpeg"],
           "edicao": ["ffmpeg"] + (["whisper"] if {"legendar", "dublar"} & set(acoes) else [])}[rota]
    return {"rota": rota, "acoes": acoes, "usa": usa, "pago": rota == "ia" or "dublar" in acoes and f["elevenlabs"],
            "avisos": avisos, "disponibilidade": f, "categorias": recomendar(pedido)}
