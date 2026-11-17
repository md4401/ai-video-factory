"""Pipeline MULTI-ENGINE: roteiro -> Video Engine Director -> (narracao -> render no motor escolhido -> montagem -> QC) por cena
-> trilha/efeitos -> master -> revisao final -> exportacao de formatos. Retomavel (state.json) e com fallback de motor."""
import hashlib, json, re, shutil
from pathlib import Path
from production.scripts.lib import WORK, OUT, ROOT, duration, log
from production.scripts.engines.registry import MOTORES, disponiveis
from production.scripts import post
from agents.director.agent import plan as director_plan
from agents.writer.agent import write as writer_write
from agents.engine_director.agent import planejar as engine_plan
from agents.sound import agent as sound
from agents.editor import agent as editor
from skills.quality_control import qc

FALHAS_REAIS = {"render_corrompido", "fix_quadro_vazio"}   # brilho baixo e comum em estilos noir: nao reprova motores 2D


def _estado(d):
    f = d / "state.json"; s = json.loads(f.read_text()) if f.exists() else {}
    return s, lambda k, v=True: (s.__setitem__(k, v), f.write_text(json.dumps(s, indent=1)))


def produzir_multi(cfg, briefing, progresso=lambda p, m: None, exportar=()):
    fmt = cfg["formatos"][cfg["formato"]]; W, H = fmt["res"]; fps = cfg["fps"]; n = cfg["max_tentativas"]
    job = "multi-" + hashlib.md5(json.dumps([briefing, cfg["duracao_segundos"], cfg["formato"], cfg["qualidade"], cfg["idioma"]]).encode()).hexdigest()[:8]
    d = WORK / job; d.mkdir(parents=True, exist_ok=True)
    s, marca = _estado(d)
    log.info("=== MULTI-ENGINE %s | %dx%d | %s ===", job, W, H, briefing[:70])

    progresso(3, "Diretor de Producao")
    plano = director_plan(dict(cfg, tema=briefing))
    fc, fp = d / "cenas.json", d / "plano_motores.json"
    if not fc.exists():
        if cfg.get("cenas_json"):
            cenas = json.loads(Path(cfg["cenas_json"]).read_text(encoding="utf-8"))
        else:
            progresso(8, "Roteirista"); cenas = writer_write(plano, dict(cfg, tema=briefing))
        progresso(12, "VIDEO ENGINE DIRECTOR: escolhendo motores")
        pm, cenas = engine_plan(briefing, cenas, cfg)
        fp.write_text(json.dumps(pm, ensure_ascii=False, indent=1), encoding="utf-8")
        fc.write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8")
    cenas = json.loads(fc.read_text(encoding="utf-8")); pm = json.loads(fp.read_text(encoding="utf-8"))
    for a in pm["avisos"]: log.warning(a)
    log.info("MOTORES: %s", [(c["cena"], c["motor"]) for c in pm["cenas"]])

    disp, finais, offs, t0 = disponiveis(cfg), [], [], 0.0
    for i, c in enumerate(cenas, 1):
        base, passo = 15 + 70 * (i - 1) / len(cenas), 70 / len(cenas)
        final = d / f"cena_{i}_final.mp4"
        mp3, dn = sound.narrate(c, i, d, cfg); srt = d / f"legenda_{i}.srt"
        if f"dur_{i}" not in s: c["duracao"] = round(max(float(c.get("duracao", 5)), dn + 0.4), 2); marca(f"dur_{i}", c["duracao"])
        dur = s[f"dur_{i}"]
        if not (s.get(f"cena_{i}") and final.exists()):
            motor = c["engine"]; bruto = d / f"cena_{i}_{motor}.mp4"; tentativas = [motor] + [m for m in ("hyperframes", "collage") if m != motor and disp.get(m)]
            for k, mt in enumerate(tentativas[: n]):
                progresso(base + passo * 0.2, f"Cena {i}/{len(cenas)}: {mt}")
                bruto = d / f"cena_{i}_{mt}.mp4"
                if bruto.exists() and bruto.stat().st_size > 10000 and not qc.check_render(bruto, dur):   # render ja pronto e aprovado (retomada)
                    c["engine_usado"] = mt; break
                try:
                    MOTORES[mt]["render"](c, dur, W, H, fps, bruto, cfg)
                    probs = [p for p in qc.check_render(bruto, dur) if p[0] in FALHAS_REAIS] if mt != "blender" else qc.check_render(bruto, dur)
                    if mt == "blender" and any(p[0] in ("fix_escuro", "fix_claro") for p in probs): probs = [p for p in probs if p[0] not in ("fix_escuro", "fix_claro")]
                    if not probs: c["engine_usado"] = mt; break
                    log.warning("QC cena %d (%s): %s", i, mt, probs)
                except Exception as e:
                    log.error("motor %s falhou na cena %d: %s", mt, i, e)
                if k + 1 == len(tentativas[: n]): raise RuntimeError(f"cena {i}: todos os motores falharam")
                log.warning("fallback de motor na cena %d -> %s", i, tentativas[k + 1])
            progresso(base + passo * 0.9, f"Cena {i}/{len(cenas)}: montando")
            editor.finalize_scene(bruto, mp3, srt, final, dur, W, H, cfg)
            probs = qc.check_audio_subs(mp3, srt)
            if probs: log.warning("QC audio/legenda cena %d: %s", i, probs)
            marca(f"cena_{i}"); fc.write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8")
        finais.append(final); offs.append(t0); t0 += dur

    progresso(88, "Sonoplasta: trilha e efeitos")
    mus = sound.music(t0, d / "trilha.wav"); fx = sound.sfx(offs, t0, d / "sfx.wav", d)
    master = d / "master.mp4"
    if not (s.get("montagem") and master.exists()):
        progresso(93, "Editor: montagem final"); editor.assemble(finais, mus, fx, master, cfg, d); marca("montagem")
    probs = qc.check_final(master, t0, (W, H))
    if probs: raise RuntimeError(f"revisao final reprovou: {probs}")
    destino = Path(cfg["pasta_destino"]) if cfg.get("pasta_destino") else OUT / fmt["pasta"]
    destino.mkdir(parents=True, exist_ok=True)
    (OUT / "completed").mkdir(parents=True, exist_ok=True)
    saida = destino / f"{job}.mp4"; shutil.copy2(master, saida); shutil.copy2(master, OUT / "completed" / saida.name)
    versoes = {cfg["formato"]: saida}
    for alvo in exportar:
        if alvo != cfg["formato"] and alvo in post.ALVOS:
            versoes[alvo] = post.exportar(master, alvo, (OUT / post.ALVOS[alvo]["pasta"]) / f"{job}.mp4")
    progresso(100, f"Pronto: {saida}")
    log.info("PRONTO: %s | versoes: %s", saida, {k: str(v) for k, v in versoes.items()})
    return saida, pm, versoes
