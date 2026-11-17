"""Remotion (animacoes programaticas). Licenca: gratis para individuos/equipes pequenas; empresas maiores precisam de licenca paga."""
import json, tempfile
from pathlib import Path
from production.scripts.lib import ROOT, log, run


def render_titulo(titulo, subtitulo, saida, w=1920, h=1080, seg=5, cor1="#0b1026", cor2="#ff6a3d"):
    p = Path(tempfile.gettempdir()) / "remotion_props.json"
    p.write_text(json.dumps({"titulo": titulo, "subtitulo": subtitulo, "cor1": cor1, "cor2": cor2, "duracao": seg,
                             "largura": w, "altura": h}), encoding="utf-8")
    # shell=True via cmd: no Windows 'npx' e um .cmd
    run(["cmd", "/c", "npx", "remotion", "render", "src/index.ts", "Motion", str(saida), f"--props={p}"], cwd=ROOT / "remotion")
    log.info("remotion ok: %s", saida)
    return saida
