"""AI Video Factory - orquestrador (Diretor de Producao no comando).
  python ai_video_factory.py --tema "..." [--duracao 20 --formato horizontal --qualidade baixa --destino PASTA]
  python ai_video_factory.py --retomar <job>     # continua uma producao interrompida
  python ai_video_factory.py --checar            # diagnostico do ambiente
Retomada: cada etapa grava seu resultado em production/projects/<job>/ e state.json; reexecutar pula o que ja esta pronto."""
import argparse, hashlib, json, re, shutil, sys, time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from production.scripts.lib import WORK, OUT, ROOT, blender, config, duration, ffmpeg, log, retry, run  # noqa: E402
from agents.director.agent import plan as director_plan                                      # noqa: E402
from agents.writer.agent import write as writer_write                                        # noqa: E402
from agents.art_director.agent import design as art_design                                   # noqa: E402
from agents.animator.agent import animate                                                    # noqa: E402
from agents.sound import agent as sound                                                      # noqa: E402
from agents.editor import agent as editor                                                    # noqa: E402
from skills.quality_control import qc                                                        # noqa: E402


def job_id(cfg):
    slug = re.sub(r"[^a-z0-9]+", "-", cfg["tema"].lower())[:30].strip("-")
    h = hashlib.md5(json.dumps([cfg["tema"], cfg["duracao_segundos"], cfg["formato"], cfg["idioma"], cfg["narracao"],
                                cfg["qualidade"], cfg["estilo_visual"]]).encode()).hexdigest()[:6]
    return f"{slug}-{h}"


class Estado:
    def __init__(self, d):
        self.f = d / "state.json"
        self.s = json.loads(self.f.read_text()) if self.f.exists() else {}
    def ok(self, k, *arquivos): return self.s.get(k) and all(Path(a).exists() for a in arquivos)
    def set(self, k, v=True): self.s[k] = v; self.f.write_text(json.dumps(self.s, indent=1))


def produzir(cfg, progresso=lambda p, m: None, job=None):
    job = job or job_id(cfg)
    d = WORK / job; d.mkdir(parents=True, exist_ok=True)
    st, n = Estado(d), cfg["max_tentativas"]
    fmt = cfg["formatos"][cfg["formato"]]; W, H = fmt["res"]; q = cfg["qualidades"][cfg["qualidade"]]
    (d / "config.json").write_text(json.dumps(cfg, ensure_ascii=False, indent=1), encoding="utf-8")
    log.info("=== JOB %s | %s | %dx%d | qualidade %s ===", job, cfg["tema"], W, H, cfg["qualidade"])

    # 1-4: Diretor -> Roteirista -> Diretor de Arte -> Animador (cada um salva seu artefato)
    progresso(2, "Diretor de Producao: planejando")
    fp = d / "plano.json"
    if not st.ok("plano", fp): fp.write_text(json.dumps(director_plan(cfg), ensure_ascii=False, indent=1), encoding="utf-8"); st.set("plano")
    plano = json.loads(fp.read_text(encoding="utf-8"))

    fc = d / "cenas.json"
    if cfg.get("cenas_json") and not fc.exists():   # roteiro/storyboard fornecido pelo Claude Code (sem precisar de API key)
        shutil.copy2(cfg["cenas_json"], fc)
        for e in ("roteiro", "arte", "animacao"): st.set(e)
    for etapa, rotulo, fn in (("roteiro", "Roteirista: escrevendo", lambda: writer_write(plano, cfg)),
                              ("arte", "Diretor de Arte 3D: criando visual", None),
                              ("animacao", "Animador: movimentos e camera", None)):
        progresso({"roteiro": 6, "arte": 10, "animacao": 14}[etapa], rotulo)
        if st.ok(etapa, fc): continue
        cenas = fn() if etapa == "roteiro" else json.loads(fc.read_text(encoding="utf-8"))
        if etapa == "arte": cenas = art_design(plano, cenas, cfg)
        if etapa == "animacao": cenas = animate(plano, cenas, cfg)
        fc.write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8"); st.set(etapa)
    cenas = json.loads(fc.read_text(encoding="utf-8"))
    (ROOT / "production" / "storyboards" / f"{job}.md").write_text(
        f"# {plano['titulo']}\n\n" + "\n".join(f"## Cena {i}\n- Narracao: {c['narracao']}\n- Luz: {c['luz']} | Camera: {c['camera']}\n"
                                               f"- Objetos: {', '.join(o['tipo'] for o in c['objetos'])}\n" for i, c in enumerate(cenas, 1)),
        encoding="utf-8")

    # 5-12: por cena: narracao -> render -> montagem -> revisao
    finais, offsets, t0 = [], [], 0.0
    for i, c in enumerate(cenas, 1):
        base = 15 + 70 * (i - 1) / len(cenas); passo = 70 / len(cenas)
        final = d / f"cena_{i}_final.mp4"
        progresso(base, f"Cena {i}/{len(cenas)}: narracao");
        mp3, dn = sound.narrate(c, i, d, cfg); srt = d / f"legenda_{i}.srt"
        if not st.ok(f"cena_{i}_dur"): c["duracao"] = round(max(c["duracao"], dn + 0.4), 2); st.set(f"cena_{i}_dur", c["duracao"])
        c["duracao"] = st.s[f"cena_{i}_dur"]
        if not st.ok(f"cena_{i}", final):
            bruto = d / f"cena_{i}_bruto.mp4"
            for tentativa in range(1, n + 1):
                for cod, msg in qc.fix_spec(c): log.warning("QC cena %d: %s", i, msg)
                progresso(base + passo * 0.2, f"Cena {i}/{len(cenas)}: renderizando no Blender (tentativa {tentativa})")
                saida = retry(lambda: editor.render_scene(c, bruto, W, H, cfg, q), n, f"render cena {i}")
                for l in saida.splitlines():
                    if l.startswith("QC_"): log.warning("cena %d: %s", i, l)
                probs = editor.review_scene(c, bruto, mp3, srt, dn)
                if not probs: break
                for cod, msg in probs: log.warning("QC cena %d [%s]: %s", i, cod, msg)
                if tentativa == n or not editor.apply_fix(c, probs):
                    fatais = [p for p in probs if not p[0].startswith("fix_")]
                    if fatais: raise RuntimeError(f"cena {i} reprovada na revisao: {fatais}")
                    log.warning("cena %d aceita com avisos", i); break
                bruto.unlink(missing_ok=True)
            progresso(base + passo * 0.9, f"Cena {i}/{len(cenas)}: montando")
            editor.finalize_scene(bruto, mp3, srt, final, c["duracao"], W, H, cfg)
            fc.write_text(json.dumps(cenas, ensure_ascii=False, indent=1), encoding="utf-8"); st.set(f"cena_{i}")
        finais.append(final); offsets.append(t0); t0 += c["duracao"]

    # 13-16: trilha, efeitos, montagem final, revisao final e exportacao
    progresso(88, "Sonoplasta: trilha e efeitos")
    mus = sound.music(t0, d / "trilha.wav"); fx = sound.sfx(offsets, t0, d / "sfx.wav", d)
    progresso(93, "Editor: montagem final")
    montado = d / "video_final.mp4"
    if not st.ok("montagem", montado): editor.assemble(finais, mus, fx, montado, cfg, d); st.set("montagem")
    probs = qc.check_final(montado, t0, (W, H))
    if probs: raise RuntimeError(f"revisao final reprovou o video: {probs}")
    destino = Path(cfg["pasta_destino"]) if cfg.get("pasta_destino") else OUT / fmt["pasta"]
    destino.mkdir(parents=True, exist_ok=True)
    saida = destino / f"{job}.mp4"; shutil.copy2(montado, saida)
    shutil.copy2(montado, OUT / "completed" / f"{job}.mp4")
    progresso(100, f"Pronto: {saida}")
    log.info("PRONTO: %s (%.1fs, %.1f MB)", saida, duration(saida), saida.stat().st_size / 1e6)
    return saida


def executar(pedido, entrada, cfg, progresso=lambda p, m: None):
    """Entrada unica: o roteador escolhe Blender / Remotion / IA generativa / edicao e executa."""
    from production.scripts.ferramentas import editing, ia_video, remotion_tool, audio
    from production.scripts.ferramentas.router import decidir
    plano = decidir(pedido, entrada, cfg)
    log.info("ROTA: %s | usa %s | acoes %s | pago=%s", plano["rota"], plano["usa"], plano["acoes"], plano["pago"])
    for a in plano["avisos"]: log.warning(a)
    fmt = cfg["formatos"][cfg["formato"]]; W, H = fmt["res"]
    job = "pedido-" + hashlib.md5((pedido + str(entrada)).encode()).hexdigest()[:6]
    d = WORK / job; d.mkdir(parents=True, exist_ok=True)
    destino = Path(cfg["pasta_destino"]) if cfg.get("pasta_destino") else OUT / fmt["pasta"]; destino.mkdir(parents=True, exist_ok=True)
    saida = destino / f"{job}.mp4"
    if plano["rota"] == "multi":   # VIDEO ENGINE DIRECTOR escolhe o(s) motor(es) por cena
        from production.scripts.multi import produzir_multi
        return produzir_multi(cfg, pedido or cfg["tema"], progresso, exportar=cfg.get("exportar", ()))[0]
    if plano["rota"] == "ia":
        prov = plano["disponibilidade"]["ia_video"][0]; progresso(10, f"Gerando por IA ({prov}) - servico pago")
        fn = ia_video.runway if prov == "runway" else ia_video.seedance_openrouter
        fn(pedido, saida, cfg, vertical=H > W)
    else:  # edicao de video existente
        atual = Path(entrada); n = 0
        for a in [x for x in ("remover_silencios", "dublar", "vertical", "legendar") if x in plano["acoes"]]:
            n += 1; dst = d / f"edit_{n}_{a}.mp4"; progresso(15 * n, a)
            if a == "remover_silencios": editing.remover_silencios(atual, dst)
            elif a == "dublar": editing.dublar(atual, cfg["idioma"], dst, cfg)
            elif a == "vertical": editing.vertical(atual, dst)
            else:
                segs, _ = editing.transcrever(atual, None if "dublar" not in plano["acoes"] else cfg["idioma"].split("-")[0])
                srt = d / "legendas.srt"; editing.salvar_srt(segs, srt); editing.legendar(atual, srt, dst, vertical_=("vertical" in plano["acoes"]))
            atual = dst
        shutil.copy2(atual, saida)
    problemas = qc.check_final(saida, duration(saida), (W, H)) if plano["rota"] != "edicao" else []
    if problemas: log.warning("revisao final: %s", problemas)
    progresso(100, f"Pronto: {saida}"); log.info("PRONTO: %s (%.1fs)", saida, duration(saida))
    return saida


def checar():
    import platform
    log.info("Python %s | %s", platform.python_version(), platform.platform())
    for nome, fn in (("Blender", blender), ("FFmpeg", ffmpeg)):
        try: log.info("%s: %s", nome, fn())
        except Exception as e: log.error("%s AUSENTE: %s", nome, e)
    import os
    log.info("ANTHROPIC_API_KEY definida: %s", bool(os.environ.get("ANTHROPIC_API_KEY")))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    for k, t in (("tema", str), ("duracao", int), ("formato", str), ("qualidade", str), ("idioma", str), ("narracao", str),
                 ("estilo", str), ("destino", str), ("retomar", str)): ap.add_argument(f"--{k}", type=t)
    ap.add_argument("--pedido"); ap.add_argument("--entrada"); ap.add_argument("--so-rota", action="store_true")
    ap.add_argument("--exportar", help="formatos extras separados por virgula: horizontal,vertical,quadrado")
    ap.add_argument("--cenas", help="JSON de cenas pronto (roteiro+visual+animacao) escrito pelo Claude Code")
    ap.add_argument("--checar", action="store_true")
    a = ap.parse_args()
    if a.checar: checar(); sys.exit()
    if a.pedido or a.entrada:   # modo inteligente: o roteador escolhe as ferramentas
        c = config()
        if a.cenas: c["cenas_json"] = str(Path(a.cenas).resolve())
        if a.exportar: c["exportar"] = [x.strip() for x in a.exportar.split(",") if x.strip()]
        for k, ck in (("duracao", "duracao_segundos"), ("formato", "formato"), ("qualidade", "qualidade"), ("idioma", "idioma"),
                      ("narracao", "narracao"), ("estilo", "estilo_visual"), ("destino", "pasta_destino"), ("tema", "tema")):
            if getattr(a, k) is not None: c[ck] = getattr(a, k)
        if a.so_rota:
            from production.scripts.ferramentas.router import decidir
            print(json.dumps(decidir(a.pedido or "", a.entrada, c), ensure_ascii=False, indent=1)); sys.exit()
        executar(a.pedido or "", a.entrada, c, lambda p, m: log.info("[%3d%%] %s", p, m)); sys.exit()
    cfg = config()
    if a.cenas: cfg["cenas_json"] = str(Path(a.cenas).resolve())
    if a.retomar:
        cfg = json.loads((WORK / a.retomar / "config.json").read_text(encoding="utf-8"))
    for k, ck in (("tema", "tema"), ("duracao", "duracao_segundos"), ("formato", "formato"), ("qualidade", "qualidade"),
                  ("idioma", "idioma"), ("narracao", "narracao"), ("estilo", "estilo_visual"), ("destino", "pasta_destino")):
        if getattr(a, k) is not None: cfg[ck] = getattr(a, k)
    produzir(cfg, lambda p, m: log.info("[%3d%%] %s", p, m), a.retomar)
