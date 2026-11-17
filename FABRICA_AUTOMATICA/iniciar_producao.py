"""Ponto de entrada da fabrica de videos.
  python iniciar_producao.py                         # usa config/config.json
  python iniciar_producao.py --tema "..." --vertical # sobrescreve opcoes
  python iniciar_producao.py --checar                # diagnostico do ambiente
"""
import argparse, json, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "scripts"))
from util import ROOT, blender, config, duracao, ffmpeg, ffprobe, log, run, tentar  # noqa: E402


def checar():
    import os, platform
    log.info("Python %s | %s", platform.python_version(), platform.platform())
    for nome, fn in (("Blender", blender), ("FFmpeg", ffmpeg), ("FFprobe", ffprobe)):
        try: log.info("%s: %s", nome, fn())
        except Exception as e: log.error("%s AUSENTE: %s", nome, e)
    log.info("ANTHROPIC_API_KEY definida: %s", bool(os.environ.get("ANTHROPIC_API_KEY")))
    log.info(run([blender(), "-b", "--version"]).splitlines()[0])


def produzir(cfg):
    from planejador import planejar
    from narracao import narrar
    from montagem import cena_final, juntar
    job = time.strftime("%Y%m%d_%H%M%S")
    w, h = cfg["resolucoes"][cfg["formato"]]
    q = cfg["qualidades"][cfg["qualidade_render"]]
    n = cfg["max_tentativas"]
    log.info("== Job %s | %s | %dx%d @%dfps ==", job, cfg["tema"], w, h, cfg["fps"])

    sb = planejar(cfg)                                                   # etapas 2-4
    (ROOT / "roteiros" / f"{job}.json").write_text(json.dumps(sb, ensure_ascii=False, indent=2), encoding="utf-8")

    finais = []
    for i, cena in enumerate(sb["cenas"], 1):
        log.info("-- cena %d/%d", i, len(sb["cenas"]))
        mp3, dur_audio = narrar(cena, i, job, cfg)                       # etapas 7-8
        cena["duracao"] = round(max(cena["duracao"], dur_audio + 0.4), 2)  # cena dura ao menos a narracao
        spec = ROOT / "projetos_blender" / f"{job}_{i}.json"
        spec.write_text(json.dumps(cena, ensure_ascii=False), encoding="utf-8")
        bruto = ROOT / "renders" / f"{job}_{i}.mp4"
        tentar(lambda: run([blender(), "-b", "-P", ROOT / "scripts" / "blender_cena.py", "--", spec, bruto,
                            w, h, cfg["fps"], q["samples"], q["escala"]]), n, f"blender cena {i}")  # etapas 5-6
        if not bruto.exists():
            raise RuntimeError(f"render da cena {i} nao gerou arquivo")
        final = ROOT / "renders" / f"{job}_{i}_final.mp4"
        tentar(lambda: cena_final(bruto, mp3, ROOT / "legendas" / f"{job}_{i}.srt", final, cfg, w, h), n, f"montar cena {i}")
        finais.append(final)

    saida = ROOT / "videos_prontos" / f"{job}_{cfg['formato']}.mp4"
    juntar(finais, saida, cfg)                                           # etapas 9-12
    log.info("PRONTO: %s (%.1fs, %.1f MB)", saida, duracao(saida), saida.stat().st_size / 1e6)
    return saida


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--tema"); ap.add_argument("--duracao", type=int)
    ap.add_argument("--vertical", action="store_true"); ap.add_argument("--qualidade")
    ap.add_argument("--checar", action="store_true")
    a = ap.parse_args()
    if a.checar:
        checar(); sys.exit()
    cfg = config()
    if a.tema: cfg["tema"] = a.tema
    if a.duracao: cfg["duracao_segundos"] = a.duracao
    if a.vertical: cfg["formato"] = "vertical"
    if a.qualidade: cfg["qualidade_render"] = a.qualidade
    produzir(cfg)
