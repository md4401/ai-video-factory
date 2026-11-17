"""Utilitarios compartilhados: config, .env, log sem segredos, ferramentas, retry, Claude."""
import glob, json, logging, os, re, shutil, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
# isolamento por projeto: VF_WORKDIR redireciona jobs/saidas/logs para a pasta do projeto (ver AI-VIDEO-FACTORY/SYSTEM/SCRIPTS/run_in_project.py)
_W = os.environ.get("VF_WORKDIR")
WORK = Path(_W) / "PRODUCTION" if _W else ROOT / "production" / "projects"
OUT = Path(_W) / "EXPORTS" if _W else ROOT / "output"
LOGDIR = Path(_W) / "LOGS" if _W else ROOT / "logs"
_SEGREDO = re.compile(r"(sk-[A-Za-z0-9_\-]{10,}|(?:api[_-]?key|token)\s*[=:]\s*\S+)", re.I)


def load_env():
    """Le .env (se existir) sem sobrescrever variaveis ja definidas. Nunca loga valores."""
    f = ROOT / ".env"
    if f.exists():
        for l in f.read_text(encoding="utf-8").splitlines():
            l = l.strip()
            if l and not l.startswith("#") and "=" in l:
                k, v = l.split("=", 1)
                if v.strip():
                    os.environ.setdefault(k.strip(), v.strip().strip('"\''))


class _Redator(logging.Filter):
    def filter(self, rec):
        rec.msg = _SEGREDO.sub("[REDACTED]", str(rec.msg)); return True


def _log():
    lg = logging.getLogger("factory")
    if not lg.handlers:
        lg.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
        for h in (logging.FileHandler(LOGDIR / "factory.log", encoding="utf-8"), logging.StreamHandler()):
            h.setFormatter(fmt); h.addFilter(_Redator()); lg.addHandler(h)
    return lg


log = _log()
load_env()


def config():
    return json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))


def _achar(nome, globs):
    p = shutil.which(nome)
    if p: return p
    for g in globs:
        h = sorted(glob.glob(os.path.expandvars(g)))
        if h: return h[-1]
    raise FileNotFoundError(f"{nome} nao encontrado")


def blender(): return _achar("blender", [r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe"])
def ffmpeg(): return _achar("ffmpeg", [r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"])
def ffprobe(): return _achar("ffprobe", [r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffprobe.exe"])


def run(cmd, cwd=None, check=True):
    log.info("exec: %s", " ".join(str(c) for c in cmd)[:240])
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        log.error("falhou (%s): %s", r.returncode, (r.stderr or r.stdout)[-1200:])
        raise RuntimeError(f"comando falhou: {Path(str(cmd[0])).name}")
    return r.stdout + r.stderr


def duration(f):
    return float(run([ffprobe(), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).strip())


def retry(fn, n, nome):
    for i in range(1, n + 1):
        try: return fn()
        except Exception as e:
            log.warning("'%s' tentativa %d/%d falhou: %s", nome, i, n, e)
            if i == n: raise
            time.sleep(2)


def claude_json(system, user, cfg):
    """Chama a API do Claude e devolve JSON. Sem chave/erro -> None (o agente usa o modo offline)."""
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return None
    try:
        import anthropic
        def go():
            m = anthropic.Anthropic().messages.create(model=cfg["claude_modelo"], max_tokens=6000, system=system,
                                                      messages=[{"role": "user", "content": user}])
            return json.loads(re.search(r"[\[{].*[\]}]", m.content[0].text, re.S).group(0))
        return retry(go, cfg["max_tentativas"], "claude")
    except Exception as e:
        log.error("Claude indisponivel, usando modo offline: %s", e)
        return None
