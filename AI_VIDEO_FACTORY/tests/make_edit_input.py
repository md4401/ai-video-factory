"""Cria um video de teste com fala + pausa longa (para testar remocao de silencio, Whisper, vertical)."""
import asyncio, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from production.scripts.lib import ROOT, ffmpeg, run
import edge_tts

d = ROOT / "tests"
for i, t in enumerate(["Esta é a primeira frase do vídeo de teste.", "Depois da pausa, vem a segunda frase falada."]):
    asyncio.run(edge_tts.Communicate(t, "pt-BR-AntonioNeural").save(str(d / f"fala{i}.mp3")))
run([ffmpeg(), "-y", "-i", d / "fala0.mp3", "-f", "lavfi", "-i", "anullsrc=r=24000:cl=mono", "-i", d / "fala1.mp3",
     "-filter_complex", "[1:a]atrim=0:3[s];[0:a][s][2:a]concat=n=3:v=0:a=1[a]", "-map", "[a]", d / "fala_pausa.wav"])
run([ffmpeg(), "-y", "-f", "lavfi", "-i", "testsrc2=s=1280x720:r=30", "-i", d / "fala_pausa.wav", "-shortest", "-c:v", "libx264",
     "-pix_fmt", "yuv420p", "-c:a", "aac", d / "entrada_teste.mp4"])
print("ok")
