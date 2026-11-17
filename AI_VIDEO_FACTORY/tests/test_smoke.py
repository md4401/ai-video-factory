"""Teste rapido (sem render): QC corrige especificacoes ruins; SRT valido."""
import sys, tempfile
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from skills.quality_control import qc
from agents.sound.agent import write_srt

s = {"objetos": [{"tipo": "xyz"}, {"tipo": "cubo", "pos": [50, 0, 0]}], "luz": "?", "camera": "?"}
p = qc.fix_spec(s)
assert {c for c, _ in p} >= {"fix_material", "fix_posicao", "fix_luz", "fix_camera"}, p
assert qc.fix_spec({"objetos": []})[0][0] == "fix_cena_vazia"
f = Path(tempfile.mkdtemp()) / "a.srt"; write_srt("um dois tres quatro cinco seis sete oito", 4, f)
assert len(qc._srt_cues(f)) == 2
print("SMOKE_OK")
