"""AGENTE 6 - Editor e Revisor: render no Blender, montagem com FFmpeg e controle de qualidade."""
import json
from pathlib import Path
from production.scripts.lib import ROOT, blender, ffmpeg, log, run
from skills.quality_control import qc

BLENDER_SCRIPT = ROOT / "blender" / "scripts" / "cena.py"


def render_scene(spec, video, w, h, cfg, q, samples=None):
    """Roda o Blender em background. Devolve stdout (contem avisos de autocorrecao)."""
    sp = video.with_suffix(".json")
    sp.write_text(json.dumps(spec, ensure_ascii=False), encoding="utf-8")
    return run([blender(), "-b", "-P", BLENDER_SCRIPT, "--", sp, video, w, h, cfg["fps"], samples or q["samples"], q["escala"]])


def finalize_scene(video, mp3, srt, out, dur, w, h, cfg):
    """Video + narracao + legenda queimada + fade, na resolucao final."""
    vf = f"scale={w}:{h}:flags=lanczos,tpad=stop_mode=clone:stop_duration=3,fade=t=in:d=0.3,fade=t=out:st={max(0, dur - 0.3):.2f}:d=0.3"
    if cfg["legendas"]:
        # libass converte SRT num espaco de 288 linhas de altura: FontSize/MarginV nao sao pixels
        vf += f",subtitles={srt.name}:force_style='FontSize={12 if w >= h else 13},Outline=1,Alignment=2,MarginV={14 if w >= h else 34}'"
    run([ffmpeg(), "-y", "-i", video, "-i", mp3, "-vf", vf, "-t", f"{dur:.2f}", "-c:v", "libx264", "-pix_fmt", "yuv420p",
         "-r", cfg["fps"], "-c:a", "aac", "-b:a", "192k", "-ar", "44100", "-ac", "2", "-af", f"apad=whole_dur={dur:.2f}", out],
        cwd=srt.parent)


def assemble(clips, music, sfx, out, cfg, tmp):
    lista = tmp / "concat.txt"
    lista.write_text("".join(f"file '{Path(c).as_posix()}'\n" for c in clips), encoding="utf-8")
    run([ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", lista, "-i", music, "-i", sfx, "-filter_complex",
         f"[1:a]volume={cfg['volume_musica']}[m];[2:a]volume={cfg['volume_sfx']}[s];"
         f"[0:a][m][s]amix=inputs=3:duration=first:normalize=0[a]",
         "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out])


def review_scene(spec, bruto, mp3, srt, dur):
    """Revisa render + audio + legenda. Devolve problemas."""
    return qc.check_render(bruto, spec["duracao"]) + qc.check_audio_subs(mp3, srt)


def apply_fix(spec, problems):
    """Corrige o que for recuperavel; devolve True se algo mudou (vale repetir a etapa)."""
    cod = {c for c, _ in problems}
    if "fix_escuro" in cod: spec["exposicao"] = spec.get("exposicao", 0) + 1.2
    elif "fix_claro" in cod: spec["exposicao"] = spec.get("exposicao", 0) - 1.2
    elif "fix_quadro_vazio" in cod: spec["camera"] = "estatica"; spec["exposicao"] = spec.get("exposicao", 0) + 0.5
    else: return False
    log.info("correcao aplicada: %s", sorted(cod))
    return True
