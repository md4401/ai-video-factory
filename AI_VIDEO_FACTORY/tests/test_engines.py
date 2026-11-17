"""Teste INDIVIDUAL de cada motor: renderiza uma cena de 3 s (1280x720, qualidade baixa) e verifica o MP4."""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from production.scripts.lib import ROOT, config, duration, ffmpeg, run
from production.scripts.engines.registry import MOTORES, disponiveis
from skills.quality_control import qc

cfg = config(); cfg["qualidade"] = "baixa"; disp = disponiveis(cfg)
escolha = sys.argv[1:] or list(MOTORES)
cena = {"narracao": "Inteligência artificial transforma ideias em vídeos.", "duracao": 3,
        "visual": {"titulo": "IA transforma ideias", "subtitulo": "do roteiro ao vídeo", "pontos": ["roteiro", "imagens", "voz"],
                   "marca": "AI FACTORY", "cor1": "#0b1026", "cor2": "#ff6a3d",
                   "dados": [{"rotulo": "2023", "valor": 20}, {"rotulo": "2024", "valor": 55}, {"rotulo": "2025", "valor": 90}]}}
res = {}
for m in escolha:
    if not disp.get(m): res[m] = "INDISPONIVEL"; continue
    c = dict(cena);
    if m != "remotion": c["visual"] = {k: v for k, v in cena["visual"].items() if k != "dados"}
    out = ROOT / "tests" / f"engine_{m}.mp4"; t = time.time()
    try:
        MOTORES[m]["render"](c, 3, 1280, 720, 30, out, cfg)
        d = duration(out); run([ffmpeg(), "-v", "error", "-i", out, "-f", "null", "-"])
        probs = [p[0] for p in qc.check_render(out, 3) if p[0] in ("render_corrompido", "fix_quadro_vazio")]
        res[m] = f"OK {d:.1f}s em {time.time()-t:.0f}s" + (f" PROBLEMAS {probs}" if probs else "")
    except Exception as e:
        res[m] = f"FALHOU: {e}"
for k, v in res.items(): print(f"{k:12s} {v}")
