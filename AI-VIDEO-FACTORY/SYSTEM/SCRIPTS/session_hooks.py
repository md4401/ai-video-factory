"""Hooks de sessao: start = injeta SOMENTE memoria/estado do projeto; end = registra no historico do projeto."""
import json, sys, datetime
from pathlib import Path


def root_of(cwd):
    p = Path(cwd).resolve()
    for q in [p, *p.parents]:
        if (q / "PROJECT_CONFIG" / "project.json").exists(): return q


def main(modo):
    d = json.load(sys.stdin); r = root_of(d.get("cwd", "."))
    if not r: return
    st = r / "SESSION_STATE" / "current_state.json"; now = datetime.datetime.now().isoformat(timespec="seconds")
    if modo == "start":
        s = json.loads(st.read_text(encoding="utf-8")); s["sessoes"] = s.get("sessoes", 0) + 1; s["ultima_abertura"] = now
        st.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        mem = (r / "MEMORY" / "project_memory.md").read_text(encoding="utf-8")
        ctx = (r / "CONTEXT" / "project_context.md").read_text(encoding="utf-8")
        print(f"[PROJETO {r.name} — isolado] Estado: {json.dumps(s, ensure_ascii=False)}\n\n{mem}\n\n{ctx}\n\n"
              "REGRA: trabalhe somente nesta pasta; ao encerrar, atualize MEMORY/project_memory.md e SESSION_STATE/current_state.json.")
    else:
        s = json.loads(st.read_text(encoding="utf-8")); s["ultimo_encerramento"] = now
        st.write_text(json.dumps(s, ensure_ascii=False, indent=1), encoding="utf-8")
        with open(r / "LOGS" / "session_history.md", "a", encoding="utf-8") as f:
            f.write(f"- {now} sessao encerrada | etapa: {s.get('etapa')} | proxima acao: {s.get('proxima_acao')}\n")


main(sys.argv[1])
