"""Launcher do MCP ffmpeg-skill: garante o FFmpeg (winget) no PATH e delega ao servidor oficial instalado em ~/.claude/skills."""
import glob, os, subprocess, sys
from pathlib import Path

bins = glob.glob(os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Packages\Gyan.FFmpeg*\*\bin"))
if bins:
    os.environ["PATH"] = os.pathsep.join([*bins, os.environ.get("PATH", "")])
server = Path.home() / ".claude" / "skills" / "ffmpeg-skill" / "mcp" / "server.py"
sys.exit(subprocess.call([sys.executable, str(server)], stdin=sys.stdin, stdout=sys.stdout, stderr=sys.stderr))
