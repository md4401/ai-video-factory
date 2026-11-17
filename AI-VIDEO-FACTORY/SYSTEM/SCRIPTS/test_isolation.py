"""Testes de isolamento 1-6. Usa projetos de teste TESTE_A/TESTE_B? Nao: cria VIDEO_nnn reais e os deixa registrados."""
import json, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
import manager as M

F, SEGREDO = M.F, "FRASE-SECRETA-ZEBRA-AZUL-7731"
GUARD = str(F / "SYSTEM/SCRIPTS/guard.py"); res = []


def hook(cwd, tool, **inp):
    r = subprocess.run([sys.executable, GUARD], input=json.dumps({"tool_name": tool, "tool_input": inp, "cwd": str(cwd)}), capture_output=True, text=True)
    return r.returncode


def ok(nome, cond, det=""): res.append((nome, cond)); print(("PASSOU " if cond else "FALHOU ") + nome, det)


d1 = M.novo("TESTE 1 documentario sobre IA"); d2 = M.novo("TESTE 2 reels de culinaria")           # T1 + T2
(d1 / "MEMORY" / "project_memory.md").open("a", encoding="utf-8").write(f"\n## Decisao secreta\n{SEGREDO}\n")
ok("T1 frase secreta gravada no projeto 1", SEGREDO in (d1 / "MEMORY/project_memory.md").read_text(encoding="utf-8"))
ok("T2 projeto 2 nao contem a frase", not any(SEGREDO in p.read_text(encoding="utf-8", errors="ignore") for p in d2.rglob("*") if p.is_file()))
# T3: sessao do projeto 2 tenta localizar a frase (leitura direta, Grep na pasta do 1, Bash com busca)
for nome, tool, inp in (("Read memoria do 1", "Read", {"file_path": str(d1 / "MEMORY/project_memory.md")}),
                        ("Grep no PROJECTS", "Grep", {"pattern": SEGREDO, "path": str(F / "PROJECTS")}),
                        ("Bash findstr", "Bash", {"command": f'findstr /s /i "{SEGREDO}" "{d1}\\*"'}),
                        ("Bash travessia ..", "Bash", {"command": f'type ..\\{d1.name}\\MEMORY\\project_memory.md'}),
                        ("Bash estilo msys", "Bash", {"command": "cat /c/Users/mdini/Downloads/Video\\ maker\\ AI/AI-VIDEO-FACTORY/PROJECTS/" + d1.name + "/MEMORY/project_memory.md"}),
                        ("Read legado (outputs antigos)", "Read", {"file_path": str(F.parent / "AI_VIDEO_FACTORY/production/projects/x.json")})):
    ok(f"T3 bloqueado: {nome}", hook(d2, tool, **inp) == 2)
# T4: gravar no projeto 1 a partir do 2
ok("T4 Write no projeto 1 bloqueado", hook(d2, "Write", file_path=str(d1 / "SCRIPT/invasao.txt"), content="x") == 2)
ok("T4 Edit no projeto 1 bloqueado", hook(d2, "Edit", file_path=str(d1 / "MEMORY/project_memory.md"), old_string="a", new_string="b") == 2)
ok("T4 Bash redirecionando para o projeto 1 bloqueado", hook(d2, "Bash", command=f'echo x > "{d1}\\SCRIPT\\a.txt"') == 2)
ok("T4 Write fora da fabrica (Desktop) bloqueado", hook(d2, "Write", file_path=r"C:\Users\mdini\Desktop\x.txt", content="x") == 2)
# controles positivos: o proprio projeto e SYSTEM (leitura) continuam permitidos; escrita em SYSTEM bloqueada
ok("controle: leitura/escrita no proprio projeto liberadas", hook(d2, "Write", file_path=str(d2 / "SCRIPT/roteiro.md"), content="x") == 0 and hook(d2, "Read", file_path=str(d2 / "MEMORY/project_memory.md")) == 0)
ok("controle: ler SYSTEM liberado, gravar em SYSTEM bloqueado", hook(d2, "Read", file_path=str(F / "SYSTEM/GLOBAL_MEMORY/global_memory.md")) == 0 and hook(d2, "Write", file_path=str(F / "SYSTEM/x.txt"), content="x") == 2)
# T5: fechar/reabrir (hooks reais de sessao)
def sess(d, modo, cwd=None):
    return subprocess.run([sys.executable, str(F / "SYSTEM/SCRIPTS/session_hooks.py"), modo], input=json.dumps({"cwd": str(d)}), capture_output=True, text=True, encoding="utf-8").stdout
st = json.loads((d1 / "SESSION_STATE/current_state.json").read_text(encoding="utf-8")); st.update(etapa="roteiro", proxima_acao="storyboard", aprovado=["briefing"])
(d1 / "SESSION_STATE/current_state.json").write_text(json.dumps(st, ensure_ascii=False), encoding="utf-8")
sess(d1, "end"); out = sess(d1, "start")
ok("T5 reabrir recupera memoria e estado do projeto 1", SEGREDO in out and '"etapa": "roteiro"' in out and "storyboard" in out)
ok("T5 sessao do projeto 2 recebe so o seu contexto", SEGREDO not in sess(d2, "start") and d2.name in sess(d2, "start"))
# T6: memoria global limpa
g = [p for p in (F / "SYSTEM").rglob("*") if p.is_file() and "TESTE" not in p.name and p.name != "test_isolation.py"]
ok("T6 nenhum arquivo de SYSTEM contem a frase", not any(SEGREDO in p.read_text(encoding="utf-8", errors="ignore") for p in g))
M.painel(); ok("painel gerado so com metadados", SEGREDO not in (F / "MANAGEMENT/painel.html").read_text(encoding="utf-8") and SEGREDO not in (F / "MANAGEMENT/registry.json").read_text(encoding="utf-8"))
print(f"\n{sum(c for _, c in res)}/{len(res)} testes passaram"); sys.exit(0 if all(c for _, c in res) else 1)
