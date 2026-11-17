"""VIDEO PROJECT MANAGER.
  python manager.py novo "documentario sobre inteligencia artificial" [--motor hyperframes] [--abrir]
  python manager.py listar | painel | abrir VIDEO_001 | autorizar VIDEO_001 <arquivo-em-SHARED_RESOURCES> | verificar
O gerenciamento global guarda SOMENTE metadados (registry.json); nunca o conteudo criativo dos projetos."""
import argparse, datetime, json, shutil, subprocess, sys
from pathlib import Path

F = Path(__file__).resolve().parents[2]; PROJ = F / "PROJECTS"; REG = F / "MANAGEMENT" / "registry.json"; PY = sys.executable
SUBDIRS = ["PROJECT_CONFIG", "MEMORY", "CONTEXT", "RESEARCH", "SCRIPT", "STORYBOARD", "PROMPTS", "REFERENCES", "PRODUCTION", "EDITING", "SUBTITLES",
           "RENDERS", "EXPORTS", "LOGS", "SESSION_STATE", ".claude", "ASSETS/IMAGES", "ASSETS/VIDEO", "ASSETS/AUDIO", "ASSETS/MUSIC", "ASSETS/FONTS", "ASSETS/GRAPHICS"]
now = lambda: datetime.datetime.now().isoformat(timespec="seconds")


def reg(): return json.loads(REG.read_text(encoding="utf-8")) if REG.exists() else {}
def save(r): REG.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding="utf-8")


def novo(nome, motor="a definir"):
    r = reg(); n = 1 + max([int(k.split("_")[1]) for k in r] + [int(p.name.split("_")[1]) for p in PROJ.glob("VIDEO_*")] + [0])
    vid = f"VIDEO_{n:03d}"; d = PROJ / vid
    if d.exists(): raise SystemExit(f"{d} ja existe (nunca sobrescrevo)")
    for s in SUBDIRS: (d / s).mkdir(parents=True)
    (d / "PROJECT_CONFIG" / "project.json").write_text(json.dumps({"id": vid, "nome": nome, "criado_em": now(), "motor": motor, "formato": "horizontal",
        "qualidade": "baixa", "uso_comercial": False, "recursos_compartilhados_autorizados": []}, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "MEMORY" / "project_memory.md").write_text(f"# Memória do {vid} (privada deste projeto)\n\n## Ideia/objetivo\n{nome}\n\n## Briefing\n(pendente)\n\n## Decisões criativas\n\n## Cenas concluídas\n\n## Problemas\n\n## Próximas tarefas\n- Definir briefing e público\n", encoding="utf-8")
    (d / "CONTEXT" / "project_context.md").write_text(f"# Contexto inicial — {vid}\nProjeto: {nome}\nContexto criativo LIMPO: nada herdado de outros vídeos.\n", encoding="utf-8")
    (d / "SESSION_STATE" / "current_state.json").write_text(json.dumps({"projeto": vid, "etapa": "ideia", "status": "novo", "proxima_acao": "escrever briefing",
        "aprovado": [], "pendente": ["briefing"], "sessoes": 0}, ensure_ascii=False, indent=1), encoding="utf-8")
    (d / "LOGS" / "session_history.md").write_text(f"# Histórico de sessões — {vid}\n- {now()} projeto criado\n", encoding="utf-8")
    (d / "CLAUDE.md").write_text((F / "SYSTEM" / "TEMPLATES" / "PROJECT_CLAUDE.md").read_text(encoding="utf-8").replace("{{ID}}", vid), encoding="utf-8")
    hk = lambda arg: {"hooks": [{"type": "command", "command": f'"{PY}" "{F / "SYSTEM/SCRIPTS/session_hooks.py"}" {arg}'}]}
    (d / ".claude" / "settings.json").write_text(json.dumps({"hooks": {
        "PreToolUse": [{"matcher": "Read|Write|Edit|MultiEdit|NotebookEdit|Glob|Grep|Bash|PowerShell", "hooks": [{"type": "command", "command": f'"{PY}" "{F / "SYSTEM/SCRIPTS/guard.py"}"'}]}],
        "SessionStart": [hk("start")], "SessionEnd": [hk("end")]}}, indent=1), encoding="utf-8")
    r[vid] = {"nome": nome, "criado_em": now(), "status": "novo", "motor": motor, "etapa": "ideia", "atualizado_em": now(), "pasta": str(d)}; save(r); painel()
    print(f"Projeto criado: {d}"); return d


def sync():
    """Atualiza metadados (status/etapa/motor) a partir do estado de cada projeto — so campos de gestao, nunca conteudo criativo."""
    r = reg()
    for vid, m in r.items():
        s = Path(m["pasta"]) / "SESSION_STATE" / "current_state.json"; c = Path(m["pasta"]) / "PROJECT_CONFIG" / "project.json"
        if s.exists(): st = json.loads(s.read_text(encoding="utf-8")); m.update(status=st.get("status"), etapa=st.get("etapa"), atualizado_em=s_mtime(s))
        if c.exists(): m["motor"] = json.loads(c.read_text(encoding="utf-8")).get("motor")
    save(r); return r


def s_mtime(p): return datetime.datetime.fromtimestamp(p.stat().st_mtime).isoformat(timespec="seconds")


def painel():
    r = sync(); rows = "".join(f"<tr><td>{k}</td><td>{m['nome']}</td><td>{m['criado_em']}</td><td>{m['status']}</td><td>{m['motor']}</td><td>{m['etapa']}</td><td>{m['atualizado_em']}</td><td>{m['pasta']}</td></tr>" for k, m in r.items())
    (F / "MANAGEMENT" / "painel.html").write_text("<meta charset=utf-8><style>body{background:#000;color:#eee;font:14px Arial;padding:20px}table{border-collapse:collapse}td,th{border:1px solid #333;padding:6px 10px}th{background:#111}</style>"
        f"<h2>AI VIDEO FACTORY — Central</h2><table><tr><th>ID</th><th>Projeto</th><th>Criado</th><th>Status</th><th>Motor</th><th>Etapa</th><th>Atualizado</th><th>Pasta</th></tr>{rows}</table>", encoding="utf-8")


def abrir(vid):
    d = PROJ / vid; assert d.exists(), vid
    subprocess.Popen(["powershell", "-NoExit", "-Command", f'Set-Location "{d}"; claude'], cwd=d, creationflags=0x10)   # sessao propria, cwd = pasta do projeto
    print("sessao aberta em", d)


def autorizar(vid, arq):
    src = (F / "SHARED_RESOURCES" / arq).resolve(); assert F / "SHARED_RESOURCES" in src.parents and src.is_file(), "so arquivos de SHARED_RESOURCES"
    aprov = json.loads((F / "SHARED_RESOURCES" / "approved.json").read_text(encoding="utf-8"))["aprovados"]
    assert arq.replace("\\", "/") in aprov, f"'{arq}' nao esta na lista approved.json (generico/aprovado)"
    dst = PROJ / vid / "ASSETS" / ("MUSIC" if "MUSIC" in arq.upper() else "GRAPHICS") / src.name; shutil.copy2(src, dst)   # COPIA: o projeto nao le a pasta compartilhada
    c = PROJ / vid / "PROJECT_CONFIG" / "project.json"; j = json.loads(c.read_text(encoding="utf-8")); j["recursos_compartilhados_autorizados"].append(arq)
    c.write_text(json.dumps(j, ensure_ascii=False, indent=1), encoding="utf-8"); print("copiado para", dst)


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("cmd"); a.add_argument("args", nargs="*"); a.add_argument("--motor", default="a definir"); a.add_argument("--abrir", action="store_true")
    x = a.parse_args()
    if x.cmd == "novo": d = novo(" ".join(x.args), x.motor); x.abrir and abrir(d.name)
    elif x.cmd == "listar": [print(k, m["status"], m["etapa"], m["nome"]) for k, m in sync().items()]
    elif x.cmd == "painel": painel(); print(F / "MANAGEMENT" / "painel.html")
    elif x.cmd == "abrir": abrir(x.args[0])
    elif x.cmd == "autorizar": autorizar(*x.args)
