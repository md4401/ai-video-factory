"""Etapas 7-8: narracao (edge-tts) + legendas SRT. Falhou -> trilha de silencio (logado)."""
import asyncio
from util import ROOT, ffmpeg, duracao, log, run, tentar


async def _tts(texto, voz, saida):
    import edge_tts
    await edge_tts.Communicate(texto, voz).save(str(saida))


def srt_tempo(s):
    h, m, s = int(s // 3600), int(s % 3600 // 60), s % 60
    return f"{h:02}:{m:02}:{s:06.3f}".replace(".", ",")


def srt(texto, dur, saida, por_bloco=6):
    # ponytail: tempo distribuido por igual entre blocos de palavras; use word-timings do TTS se precisar de precisao
    p = texto.split()
    blocos = [" ".join(p[i:i + por_bloco]) for i in range(0, len(p), por_bloco)] or [""]
    passo = dur / len(blocos)
    saida.write_text("\n".join(f"{i + 1}\n{srt_tempo(i * passo)} --> {srt_tempo((i + 1) * passo - 0.05)}\n{b}\n"
                               for i, b in enumerate(blocos)), encoding="utf-8")


def narrar(cena, i, job, cfg):
    """Gera narracoes/<job>_i.mp3 e legendas/<job>_i.srt; devolve duracao do audio."""
    mp3 = ROOT / "narracoes" / f"{job}_{i}.mp3"
    try:
        tentar(lambda: asyncio.run(_tts(cena["narracao"], cfg["voz"], mp3)), cfg["max_tentativas"], f"tts cena {i}")
        d = duracao(mp3)
    except Exception as e:
        log.error("TTS indisponivel (%s) -> silencio na cena %d", e, i)
        d = max(cena["duracao"], len(cena["narracao"].split()) / 2.5)
        run([ffmpeg(), "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{d:.2f}", "-q:a", "9", mp3])
    srt(cena["narracao"], d, ROOT / "legendas" / f"{job}_{i}.srt")
    return mp3, d
