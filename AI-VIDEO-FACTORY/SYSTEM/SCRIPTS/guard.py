"""PreToolUse hook: IMPEDE que uma sessao leia/grave fora do proprio projeto. Exit 2 = bloqueia a ferramenta.
Aplicado pelo Claude Code (fora do controle do modelo), mas NAO e isolamento de sistema operacional:
um processo/usuario do Windows com acesso ao disco ainda poderia ler arquivos (ver SECURITY/SECURITY.md)."""
import json, os, re, sys, tempfile
from pathlib import Path

FACTORY = Path(__file__).resolve().parents[2]
LEGACY = FACTORY.parent / "AI_VIDEO_FACTORY"
N = lambda p: os.path.normcase(os.path.realpath(str(p)))
inside = lambda p, base: N(p) == N(base) or N(p).startswith(N(base) + os.sep)


def project_root(cwd):
    p = Path(cwd).resolve()
    for q in [p, *p.parents]:
        if (q / "PROJECT_CONFIG" / "project.json").exists(): return q
    return None


def zona(p, root):
    """'own' | 'read' (so leitura) | 'deny' | 'free' (fora da fabrica)."""
    if inside(p, root): return "own"
    if inside(p, FACTORY / "SYSTEM") or inside(p, FACTORY / "SHARED_RESOURCES" / "APPROVED_MUSIC") or inside(p, FACTORY / "SHARED_RESOURCES" / "BRAND_ASSETS") \
       or inside(p, FACTORY / "SHARED_RESOURCES" / "GENERIC_ASSETS"):
        return "read"
    if inside(p, FACTORY): return "deny"            # outros PROJECTS, ARCHIVE, MANAGEMENT
    if inside(p, LEGACY):                            # codigo dos motores: leitura; conteudo criativo legado: negado
        if any(inside(p, LEGACY / d) for d in ("production/projects", "output", "tests", "logs", "roteiros", "narracoes", "legendas", "renders")): return "deny"
        return "read"
    return "free"


def block(msg):
    print(f"BLOQUEADO pelo isolamento de projetos: {msg}", file=sys.stderr); sys.exit(2)


def check_path(p, root, write):
    z = zona(p, root)
    if z == "deny": block(f"acesso a '{p}' (outro projeto/area restrita)")
    if write and z == "read": block(f"gravacao em area somente-leitura '{p}'")
    if write and z == "free" and not inside(p, tempfile.gettempdir()) and not inside(p, Path.home() / ".claude"):
        block(f"gravacao fora do projeto '{p}'")


def main():
    d = json.load(sys.stdin); tool, ti = d.get("tool_name", ""), d.get("tool_input", {}) or {}
    cwd = d.get("cwd") or os.getcwd(); root = project_root(cwd)
    if root is None: return                          # fora de um projeto: nao interfere
    write = tool in ("Write", "Edit", "MultiEdit", "NotebookEdit")
    for k in ("file_path", "path", "notebook_path"):
        if ti.get(k): check_path(Path(cwd, ti[k]) if not os.path.isabs(ti[k]) else Path(ti[k]), root, write)
    if tool == "Glob" and os.path.isabs(ti.get("pattern", "")): check_path(Path(ti["pattern"].split("*")[0] or "."), root, False)
    if tool in ("Bash", "PowerShell"):
        cmd = ti.get("command", "")
        if re.search(r"(^|[\s\"'=/\\])\.\.([/\\]|$|\s|\"|')", cmd): block("caminho com '..' (travessia de diretorio)")
        for m in re.findall(r"(?:[A-Za-z]:[\\/]|/[a-z]/)[^\s\"'|;&<>]*", cmd):
            m = re.sub(r"^/([a-z])/", r"\1:/", m)
            if zona(Path(m), root) == "deny": block(f"comando referencia '{m}' (outro projeto/area restrita)")
        if re.search(r"PROJECTS[\\/]?(?!" + re.escape(root.name) + r")", cmd, re.I) and "PROJECTS" in cmd.upper() and root.name not in cmd:
            block("comando referencia a pasta PROJECTS")


if __name__ == "__main__":
    main()
