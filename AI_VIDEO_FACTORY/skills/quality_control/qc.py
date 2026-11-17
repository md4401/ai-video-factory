"""Sistema de qualidade. Cada verificacao devolve lista de (codigo, mensagem). Codigos 'fix_*' sao recuperaveis."""
import re
from production.scripts.lib import duration, ffmpeg, ffprobe, run

TIPOS = {"cubo", "esfera", "cilindro", "cone", "toro", "anel", "torre", "domo", "rover", "boneco", "texto"}
LUZES = {"dia", "noite", "dramatica", "suave"}
CAMERAS = {"orbita", "aproximar", "afastar", "panoramica", "estatica"}


def fix_spec(s):
    """Verifica e CORRIGE a especificacao da cena antes do render. Devolve lista de problemas achados."""
    p = []
    s["objetos"] = [o for o in s.get("objetos", []) if o.get("tipo") in TIPOS]
    if not s["objetos"]:
        p.append(("fix_cena_vazia", "cena sem objetos -> objeto padrao adicionado"))
        s["objetos"] = [{"tipo": "esfera", "cor": [0.6, 0.6, 0.9], "pos": [0, 0, 1], "escala": 1.2, "animacao": "girar"}]
    for o in s["objetos"]:
        if not o.get("cor"):
            p.append(("fix_material", f"{o['tipo']} sem material -> cor padrao")); o["cor"] = [0.8, 0.8, 0.8]
        pos = o.setdefault("pos", [0, 0, 0])
        if max(abs(pos[0]), abs(pos[1])) > 12:
            p.append(("fix_posicao", f"{o['tipo']} fora do enquadramento -> reposicionado")); o["pos"] = [0, 0, pos[2]]
    if s.get("luz") not in LUZES:
        p.append(("fix_luz", "luz invalida -> dia")); s["luz"] = "dia"
    if s.get("camera") not in CAMERAS:
        p.append(("fix_camera", "camera invalida -> orbita")); s["camera"] = "orbita"
    return p


def _stats(video, ss):
    out = run([ffmpeg(), "-v", "error", "-ss", f"{ss}", "-i", video, "-frames:v", "1", "-vf",
               "signalstats,metadata=print:file=-", "-f", "null", "-"], check=False)
    g = lambda k: float(re.search(rf"lavfi\.signalstats\.{k}=([\d.]+)", out).group(1))
    return g("YAVG"), g("YMAX") - g("YMIN")


def check_render(video, dur):
    """Render existe, decodifica, nao esta vazio nem estourado/escuro demais."""
    p = []
    try:
        d = duration(video)
        if abs(d - dur) > 0.6: p.append(("render_duracao", f"duracao {d:.2f}s != {dur:.2f}s"))
        run([ffmpeg(), "-v", "error", "-i", video, "-f", "null", "-"])
        for ss in (d * 0.2, d * 0.8):
            yavg, rng = _stats(video, ss)
            if rng < 12: p.append(("fix_quadro_vazio", f"quadro sem contraste (faixa {rng:.0f})")); break
            if yavg < 18: p.append(("fix_escuro", f"muito escuro (YAVG {yavg:.0f})")); break
            if yavg > 235: p.append(("fix_claro", f"estourado (YAVG {yavg:.0f})")); break
    except Exception as e:
        p.append(("render_corrompido", str(e)))
    return p


def _srt_cues(f):
    t = lambda x: sum(float(v.replace(",", ".")) * m for v, m in zip(x.split(":"), (3600, 60, 1)))
    return [(t(a), t(b)) for a, b in re.findall(r"(\d\d:\d\d:\d\d,\d+) --> (\d\d:\d\d:\d\d,\d+)", f.read_text(encoding="utf-8"))]


def check_audio_subs(mp3, srt):
    p = []
    d = duration(mp3)
    out = run([ffmpeg(), "-i", mp3, "-af", "volumedetect", "-f", "null", "-"], check=False)
    m = re.search(r"max_volume: (-?[\d.]+|-inf)", out)
    if not m or m.group(1) == "-inf" or float(m.group(1)) < -50:
        p.append(("fix_audio_mudo", "narracao silenciosa/ausente"))
    cues = _srt_cues(srt)
    if not cues or any(b <= a for a, b in cues) or any(c2[0] < c1[1] - 0.06 for c1, c2 in zip(cues, cues[1:])):
        p.append(("legenda_invalida", "legendas vazias ou sobrepostas"))
    elif abs(cues[-1][1] - d) > 0.5:
        p.append(("legenda_dessincronizada", f"ultima legenda {cues[-1][1]:.1f}s vs audio {d:.1f}s"))
    return p


def check_final(video, esperado, res):
    p = []
    try:
        d = duration(video)
        if abs(d - esperado) > 1.5: p.append(("final_duracao", f"{d:.1f}s vs esperado {esperado:.1f}s"))
        run([ffmpeg(), "-v", "error", "-i", video, "-f", "null", "-"])
        info = run([ffprobe(), "-v", "error", "-show_entries", "stream=codec_type,codec_name,width,height", "-of", "csv=p=0", video])
        if "h264" not in info: p.append(("final_codec", "sem video H.264"))
        if "aac" not in info: p.append(("final_audio", "sem audio AAC"))
        if f"{res[0]},{res[1]}" not in info: p.append(("final_resolucao", f"resolucao != {res[0]}x{res[1]}"))
    except Exception as e:
        p.append(("final_corrompido", str(e)))
    return p
