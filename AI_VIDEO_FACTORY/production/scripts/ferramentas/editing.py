"""Edicao local (gratis): remover silencios, reenquadrar vertical, legendar com Whisper, dublar."""
import re
from pathlib import Path
from production.scripts.lib import ROOT, config, claude_json, duration, ffmpeg, log, run

WHISPER_DIR = ROOT / "models"


def transcrever(media, idioma=None, modelo="tiny"):
    """Whisper local (faster-whisper, CPU int8). Baixa o modelo na 1a vez (tiny ~75 MB). Devolve (segmentos, idioma)."""
    from faster_whisper import WhisperModel
    m = WhisperModel(modelo, device="cpu", compute_type="int8", download_root=str(WHISPER_DIR))
    segs, info = m.transcribe(str(media), language=idioma, vad_filter=True)
    return [(s.start, s.end, s.text.strip()) for s in segs], info.language


def _t(s): return f"{int(s // 3600):02}:{int(s % 3600 // 60):02}:{s % 60:06.3f}".replace(".", ",")


def salvar_srt(segs, saida):
    Path(saida).write_text("\n".join(f"{i}\n{_t(a)} --> {_t(b)}\n{t}\n" for i, (a, b, t) in enumerate(segs, 1)), encoding="utf-8")


def remover_silencios(src, dst, db=-35, minimo=0.5, folga=0.12):
    """Corta pausas: detecta silencio com FFmpeg e mantem so os trechos falados."""
    total = duration(src)
    out = run([ffmpeg(), "-i", src, "-af", f"silencedetect=noise={db}dB:d={minimo}", "-f", "null", "-"], check=False)
    ini = [float(x) for x in re.findall(r"silence_start: ([\d.]+)", out)]
    fim = [float(x) for x in re.findall(r"silence_end: ([\d.]+)", out)]
    manter, pos = [], 0.0
    for a, b in zip(ini, fim):
        if a - pos > 0.1: manter.append((pos, min(total, a + folga)))
        pos = max(0, b - folga)
    if total - pos > 0.1: manter.append((pos, total))
    if not manter: raise RuntimeError("nada falado detectado")
    expr = "+".join(f"between(t,{a:.3f},{b:.3f})" for a, b in manter)
    fv, fa = Path(str(dst) + ".v.txt"), Path(str(dst) + ".a.txt")
    fv.write_text(f"select='{expr}',setpts=N/FRAME_RATE/TB", encoding="utf-8")
    fa.write_text(f"aselect='{expr}',asetpts=N/SR/TB", encoding="utf-8")
    run([ffmpeg(), "-y", "-i", src, "-/filter:v", fv, "-/filter:a", fa, "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "aac", dst])
    fv.unlink(); fa.unlink()
    log.info("silencios removidos: %.1fs -> %.1fs", total, duration(dst))
    return dst


def vertical(src, dst):
    """Recorta o centro em 9:16 e escala para 1080x1920."""
    run([ffmpeg(), "-y", "-i", src, "-vf", "crop=ih*9/16:ih,scale=1080:1920:flags=lanczos", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-c:a", "copy", dst])
    return dst


def legendar(src, srt, dst, vertical_=False):
    # libass converte SRT num espaco fixo de 288 linhas de altura: FontSize/MarginV sao nessa escala, nao em pixels
    estilo = "FontSize=10,Outline=1,Alignment=2,MarginV=40" if vertical_ else "FontSize=12,Outline=1,Alignment=2,MarginV=14"
    run([ffmpeg(), "-y", "-i", src, "-vf", f"subtitles={Path(srt).name}:force_style='{estilo}'",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "copy", dst], cwd=Path(srt).parent)
    return dst


def dublar(src, idioma_destino, dst, cfg=None):
    """Transcreve (Whisper) -> traduz (Claude, exige ANTHROPIC_API_KEY) -> narra (ElevenLabs se houver chave, senao edge-tts) -> troca o audio."""
    import asyncio
    cfg = cfg or config()
    segs, _ = transcrever(src)
    tr = claude_json("Traduza cada item mantendo o sentido e o tamanho. Responda SOMENTE JSON: {\"textos\": [\"...\"]}",
                     f"Idioma destino: {idioma_destino}\n" + str([t for _, _, t in segs]), cfg)
    if not tr: raise RuntimeError("traducao exige ANTHROPIC_API_KEY (nenhuma traducao offline instalada)")
    texto = " ".join(tr["textos"]); wav = Path(str(dst) + ".mp3")
    from production.scripts.ferramentas.audio import narrar
    narrar(texto, idioma_destino, wav, cfg)
    run([ffmpeg(), "-y", "-i", src, "-i", wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy", "-c:a", "aac", "-shortest", dst])
    return dst
