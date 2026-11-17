"""Voz e efeitos: ElevenLabs (pago, se houver chave E autorizacao) com fallback gratis edge-tts."""
import asyncio, os
from pathlib import Path
from production.scripts.lib import log
from production.scripts.ferramentas.pago import autorizado


def narrar(texto, idioma, saida, cfg, genero="masculina"):
    """Devolve o servico usado. ElevenLabs so com ELEVENLABS_API_KEY + autorizacao em config.servicos_pagos_autorizados."""
    if os.environ.get("ELEVENLABS_API_KEY") and autorizado("elevenlabs", cfg):
        try:
            from elevenlabs.client import ElevenLabs
            c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
            voz = cfg.get("elevenlabs_voice_id", "JBFqnCBsd6RMkjVDRZzb")
            audio = c.text_to_speech.convert(voice_id=voz, text=texto, model_id="eleven_multilingual_v2")
            Path(saida).write_bytes(b"".join(audio)); return "elevenlabs"
        except Exception as e:
            log.warning("ElevenLabs falhou (%s) -> edge-tts", e)
    import edge_tts
    voz = cfg["vozes"].get(idioma, cfg["vozes"]["pt-BR"])[genero]
    asyncio.run(edge_tts.Communicate(texto, voz).save(str(saida))); return "edge-tts"


def efeito_sonoro(descricao, saida, cfg, seg=3):
    """Efeitos por IA: so ElevenLabs (pago). Sem chave/autorizacao levanta erro (o motor local usa whoosh sintetizado)."""
    if not (os.environ.get("ELEVENLABS_API_KEY") and autorizado("elevenlabs", cfg)):
        raise RuntimeError("efeito por IA exige ELEVENLABS_API_KEY + autorizacao")
    from elevenlabs.client import ElevenLabs
    c = ElevenLabs(api_key=os.environ["ELEVENLABS_API_KEY"])
    Path(saida).write_bytes(b"".join(c.text_to_sound_effects.convert(text=descricao, duration_seconds=seg)))
