"""Utilidades comuns: config, log (sem vazar chaves), execucao de comandos, retry."""
import glob, json, logging, os, re, shutil, subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
_SEGREDO = re.compile(r"(sk-[A-Za-z0-9_\-]{10,}|api[_-]?key\s*[=:]\s*\S+)", re.I)


class _Redator(logging.Filter):
    def filter(self, rec):
        rec.msg = _SEGREDO.sub("[REDACTED]", str(rec.msg))
        return True


def get_log():
    log = logging.getLogger("fabrica")
    if not log.handlers:
        log.setLevel(logging.INFO)
        fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s", "%H:%M:%S")
        for h in (logging.FileHandler(ROOT / "logs" / "fabrica.log", encoding="utf-8"),
                  logging.StreamHandler()):
            h.setFormatter(fmt); h.addFilter(_Redator()); log.addHandler(h)
    return log


log = get_log()


def config():
    return json.loads((ROOT / "config" / "config.json").read_text(encoding="utf-8"))


def achar(nome, globs):
    """Procura executavel no PATH e, se falhar, nos locais tipicos do Windows."""
    p = shutil.which(nome)
    if p:
        return p
    for g in globs:
        hits = sorted(glob.glob(os.path.expandvars(g)))
        if hits:
            return hits[-1]
    raise FileNotFoundError(f"{nome} nao encontrado")


def blender():
    return achar("blender", [r"C:\Program Files\Blender Foundation\Blender 4.5\blender.exe",
                             r"C:\Program Files\Blender Foundation\Blender *\blender.exe"])


def ffmpeg():
    return achar("ffmpeg", [r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffmpeg.exe"])


def ffprobe():
    return achar("ffprobe", [r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin\ffprobe.exe"])


def run(cmd, cwd=None):
    log.info("exec: %s", " ".join(str(c) for c in cmd)[:300])
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, capture_output=True, text=True,
                       encoding="utf-8", errors="replace")
    if r.returncode != 0:
        log.error("falhou (%s): %s", r.returncode, (r.stderr or r.stdout)[-1500:])
        raise RuntimeError(f"comando falhou: {cmd[0]}")
    return r.stdout


def duracao(arquivo):
    return float(run([ffprobe(), "-v", "error", "-show_entries", "format=duration",
                      "-of", "csv=p=0", arquivo]).strip())


def tentar(fn, n, nome):
    """Repete uma etapa que falhou ate n vezes."""
    for i in range(1, n + 1):
        try:
            return fn()
        except Exception as e:
            log.warning("etapa '%s' tentativa %d/%d falhou: %s", nome, i, n, e)
            if i == n:
                raise
            time.sleep(2)
