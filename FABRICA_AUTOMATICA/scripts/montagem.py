"""Etapas 9-11: junta video + narracao + legenda por cena, concatena, mistura trilha, exporta MP4."""
import glob
from pathlib import Path
from util import ROOT, ffmpeg, run, log


def cena_final(video, mp3, srt, saida, cfg, w, h):
    """Une video+audio da cena e queima a legenda (cwd = pasta da legenda, evita escape de caminho no Windows)."""
    vf = "fade=t=in:d=0.3"
    if cfg["legendas"]:
        tam = 44 if w >= h else 52
        vf += (f",subtitles={srt.name}:force_style='FontSize={tam},Outline=2,Alignment=2,"
               f"MarginV={60 if w >= h else 220}'")
    run([ffmpeg(), "-y", "-i", video, "-i", mp3, "-vf", vf, "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-r", cfg["fps"], "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-shortest", saida],
        cwd=srt.parent)


def juntar(clipes, saida, cfg):
    lista = ROOT / "logs" / "concat.txt"
    lista.write_text("".join(f"file '{Path(c).as_posix()}'\n" for c in clipes), encoding="utf-8")
    musicas = sorted(glob.glob(str(ROOT / "audios" / "*.mp3")) + glob.glob(str(ROOT / "audios" / "*.wav")))
    if not musicas:
        run([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", lista, "-c", "copy",
             "-movflags", "+faststart", saida])
        return
    log.info("trilha: %s", musicas[0])
    run([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", lista, "-stream_loop", "-1", "-i", musicas[0],
         "-filter_complex", f"[1:a]volume={cfg['volume_musica']}[m];[0:a][m]amix=inputs=2:duration=first[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-movflags", "+faststart", saida])
