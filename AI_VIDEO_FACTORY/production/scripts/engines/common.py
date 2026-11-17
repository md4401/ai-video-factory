"""Helpers comuns dos motores: PATH com FFmpeg, Chrome headless e execucao de Node/npx."""
import glob, os
from pathlib import Path
from production.scripts.lib import ROOT, log, run


def env_com_ffmpeg():
    bins = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
    e = dict(os.environ); e["PATH"] = os.pathsep.join([*bins, e.get("PATH", "")])
    return e


def chrome_shell():
    h = glob.glob(str(ROOT / "remotion" / "node_modules" / ".remotion" / "**" / "chrome-headless-shell.exe"), recursive=True)
    if not h: raise FileNotFoundError("chrome-headless-shell nao encontrado (rode um render Remotion antes)")
    return h[0]


def sh(cmd, cwd=None, env=None, check=True):
    """Executa comando com PATH incluindo FFmpeg."""
    import subprocess
    log.info("exec: %s", " ".join(str(c) for c in cmd)[:220])
    e = env_com_ffmpeg(); e.update(env or {})
    r = subprocess.run([str(c) for c in cmd], cwd=cwd, env=e, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        log.error("falhou (%s): %s", r.returncode, (r.stderr or r.stdout)[-1200:])
        raise RuntimeError(f"comando falhou: {Path(str(cmd[0])).name}")
    return r.stdout + r.stderr


def visual(scene, key, default=None):
    return (scene.get("visual") or {}).get(key, default)


def titulo_de(scene, n=6):
    t = visual(scene, "titulo")
    if t: return t
    p = scene["narracao"].split(); return " ".join(p[:n]).rstrip(",.;:") 
