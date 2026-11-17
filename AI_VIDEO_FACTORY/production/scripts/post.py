"""Pos-producao com FFmpeg: exporta o master em outros formatos (horizontal 16:9, vertical 9:16, quadrado 1:1) com fundo desfocado."""
from pathlib import Path
from production.scripts.lib import duration, ffmpeg, ffprobe, log, run

ALVOS = {"horizontal": {"res": (1920, 1080), "pasta": "horizontal"},
         "vertical": {"res": (1080, 1920), "pasta": "vertical"},
         "quadrado": {"res": (1080, 1080), "pasta": "completed"}}


def exportar(master, alvo, saida):
    """Encaixa o master no formato alvo: o video original centralizado sobre uma copia desfocada que preenche o quadro."""
    w, h = ALVOS[alvo]["res"]; saida = Path(saida); saida.parent.mkdir(parents=True, exist_ok=True)
    if alvo == "quadrado": saida = saida.with_name(saida.stem + "_1x1.mp4")
    fc = (f"[0:v]split[a][b];[a]scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h},boxblur=28:4[bg];"
          f"[b]scale={w}:{h}:force_original_aspect_ratio=decrease[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]")
    run([ffmpeg(), "-y", "-i", master, "-filter_complex", fc, "-map", "[v]", "-map", "0:a", "-c:v", "libx264", "-c:a", "copy",
         "-movflags", "+faststart", saida])
    log.info("exportado %s: %s (%.1fs)", alvo, saida, duration(saida))
    return saida
