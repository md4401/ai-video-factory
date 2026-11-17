"""Roda a fabrica (motores) com TODAS as saidas dentro do projeto: python run_in_project.py VIDEO_001 --pedido "..." [--cenas arq.json] ..."""
import os, subprocess, sys
from pathlib import Path

F = Path(__file__).resolve().parents[2]; vid = sys.argv[1]; d = F / "PROJECTS" / vid
assert (d / "PROJECT_CONFIG" / "project.json").exists(), f"projeto {vid} inexistente"
for s in ("PRODUCTION", "EXPORTS", "LOGS"): (d / s).mkdir(exist_ok=True)
env = dict(os.environ, VF_WORKDIR=str(d))
legacy = F.parent / "AI_VIDEO_FACTORY"
sys.exit(subprocess.call([str(legacy / ".venv" / "Scripts" / "python.exe"), str(legacy / "ai_video_factory.py"), *sys.argv[2:]], cwd=d, env=env))
