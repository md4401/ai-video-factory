"""AGENTE 5 - Sonoplasta: narracao (edge-tts), legendas SRT, trilha ORIGINAL sintetizada e efeitos.
A trilha e gerada localmente com FFmpeg (sem direitos autorais de terceiros)."""
import asyncio
from production.scripts.lib import duration, ffmpeg, log, retry, run


async def _tts(texto, voz, saida):
    import edge_tts
    await edge_tts.Communicate(texto, voz).save(str(saida))


def _t(s):
    return f"{int(s // 3600):02}:{int(s % 3600 // 60):02}:{s % 60:06.3f}".replace(".", ",")


def write_srt(texto, dur, saida, por_bloco=6):
    # ponytail: blocos de palavras com tempo uniforme; troque por word-boundaries do TTS se precisar de sincronia fina
    p = texto.split()
    b = [" ".join(p[i:i + por_bloco]) for i in range(0, len(p), por_bloco)] or [""]
    passo = dur / len(b)
    saida.write_text("\n".join(f"{i + 1}\n{_t(i * passo)} --> {_t((i + 1) * passo - 0.05)}\n{x}\n" for i, x in enumerate(b)),
                     encoding="utf-8")


def silence(dur, saida):
    run([ffmpeg(), "-y", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-t", f"{dur:.2f}", "-q:a", "9", saida])


def narrate(scene, i, jobdir, cfg):
    """Devolve (mp3, duracao). Reutiliza arquivo existente (retomada)."""
    mp3, srt = jobdir / f"narr_{i}.mp3", jobdir / f"legenda_{i}.srt"
    if not mp3.exists():
        voz = cfg["vozes"].get(cfg["idioma"], {}).get(cfg["narracao"])
        try:
            if not voz: raise RuntimeError("narracao desativada/sem voz para o idioma")
            retry(lambda: asyncio.run(_tts(scene["narracao"], voz, mp3)), cfg["max_tentativas"], f"tts {i}")
        except Exception as e:
            log.warning("sem TTS (%s) -> silencio na cena %d", e, i)
            silence(max(scene["duracao"], len(scene["narracao"].split()) / 2.5), mp3)
    d = duration(mp3)
    write_srt(scene["narracao"], d, srt)
    return mp3, d


def music(total, saida):
    if saida.exists(): return saida
    T = f"{total + 1:.1f}"
    notas = (110, 164.81, 220, 261.63)
    ins = [x for f in notas for x in ("-f", "lavfi", "-i", f"sine=f={f}:d={T}")]
    run([ffmpeg(), "-y", *ins, "-filter_complex",
         f"[0][1][2][3]amix=inputs=4:normalize=0,tremolo=f=0.25:d=0.5,lowpass=f=900,volume=1.5,"
         f"afade=t=in:d=2,afade=t=out:st={total - 1:.1f}:d=2", "-ar", "44100", saida])
    return saida


def sfx(offsets, total, saida, tmp):
    """Whoosh sintetizado no inicio de cada cena (exceto a primeira)."""
    if saida.exists(): return saida
    w = tmp / "whoosh.wav"
    run([ffmpeg(), "-y", "-f", "lavfi", "-i", "anoisesrc=d=0.9:c=pink:r=44100", "-af",
         "highpass=f=300,lowpass=f=3500,afade=t=in:d=0.45,afade=t=out:st=0.45:d=0.45,volume=0.9", w])
    pts = [o for o in offsets if o > 0.1]
    if not pts:
        silence(total, saida); return saida
    ins = [x for _ in pts for x in ("-i", w)]
    fc = "".join(f"[{k}]adelay={int(max(0, p - 0.3) * 1000)}|{int(max(0, p - 0.3) * 1000)}[a{k}];" for k, p in enumerate(pts))
    fc += "".join(f"[a{k}]" for k in range(len(pts))) + f"amix=inputs={len(pts)}:normalize=0,apad=whole_dur={total:.2f}[o]"
    run([ffmpeg(), "-y", *ins, "-filter_complex", fc, "-map", "[o]", "-t", f"{total:.2f}", saida])
    return saida
