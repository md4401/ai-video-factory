"""Geracao de video por IA. Todas PAGAS e exigem chave + autorizacao explicita.
 - runway  : SDK oficial `runwayml` (RUNWAYML_API_SECRET). Os modelos incluem gen4.5, kling*, seedance2*, veo3.1, wan3...
 - openrouter: Seedance via POST /api/v1/videos (OPENROUTER_API_KEY).
Nao testado com chave real (nao ha chave neste computador)."""
import base64, mimetypes, os, time
from pathlib import Path
import requests
from production.scripts.lib import log
from production.scripts.ferramentas.pago import autorizado


def _data_uri(img):
    return f"data:{mimetypes.guess_type(img)[0] or 'image/png'};base64," + base64.b64encode(Path(img).read_bytes()).decode()


def _baixar(url, saida):
    Path(saida).write_bytes(requests.get(url, timeout=300).content); return saida


def runway(prompt, saida, cfg, imagem=None, vertical=False, seg=5):
    """Texto->video (sem imagem) ou imagem->video. cfg['runway_modelo']: ex. gen4.5, kling3.0_standard, seedance2."""
    if not os.environ.get("RUNWAYML_API_SECRET"): raise RuntimeError("falta RUNWAYML_API_SECRET")
    if not autorizado("runway", cfg): raise PermissionError("Runway e pago: autorize em config.servicos_pagos_autorizados")
    from runwayml import RunwayML
    c, modelo = RunwayML(), cfg.get("runway_modelo", "gen4.5")
    ratio = "720:1280" if vertical else "1280:720"
    if imagem: t = c.image_to_video.create(model=modelo, prompt_image=_data_uri(imagem), prompt_text=prompt, ratio=ratio, duration=seg)
    else: t = c.text_to_video.create(model=modelo, prompt_text=prompt, ratio=ratio, duration=seg)
    out = t.wait_for_task_output()
    return _baixar(out.output[0], saida)


def seedance_openrouter(prompt, saida, cfg, vertical=False, seg=6):
    if not os.environ.get("OPENROUTER_API_KEY"): raise RuntimeError("falta OPENROUTER_API_KEY")
    if not autorizado("openrouter", cfg): raise PermissionError("Seedance (OpenRouter) e pago: autorize em config")
    h = {"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}", "Content-Type": "application/json"}
    r = requests.post("https://openrouter.ai/api/v1/videos", headers=h, timeout=60, json={
        "model": cfg.get("seedance_modelo", "bytedance/seedance-2.0-mini"), "prompt": prompt,
        "duration": seg, "resolution": "720p", "aspect_ratio": "9:16" if vertical else "16:9"})
    r.raise_for_status(); poll = r.json()["polling_url"]
    for _ in range(120):
        s = requests.get(poll, headers=h, timeout=60).json()
        if s["status"] == "completed": return _baixar(s["unsigned_urls"][0], saida)
        if s["status"] == "failed": raise RuntimeError(f"Seedance falhou: {s.get('error')}")
        time.sleep(10)
    raise TimeoutError("Seedance: tempo esgotado")


def disponiveis(cfg):
    """Provedores de IA prontos para uso agora (chave presente E autorizado)."""
    r = []
    if os.environ.get("RUNWAYML_API_SECRET") and "runway" in cfg.get("servicos_pagos_autorizados", []): r.append("runway")
    if os.environ.get("OPENROUTER_API_KEY") and "openrouter" in cfg.get("servicos_pagos_autorizados", []): r.append("seedance_openrouter")
    return r
