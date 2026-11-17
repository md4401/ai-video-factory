"""Etapas 2-4: Claude escreve roteiro + storyboard (JSON). Sem chave -> storyboard local de reserva."""
import json, os, re
from util import ROOT, config, log, tentar

PROMPT = (ROOT / "prompts" / "storyboard.txt").read_text(encoding="utf-8")


def _valida(sb):
    assert sb.get("cenas"), "sem cenas"
    for c in sb["cenas"]:
        assert c.get("narracao"), "cena sem narracao"
        c.setdefault("objetos", []); c.setdefault("luz", "dia"); c.setdefault("camera", "orbita")
        c.setdefault("ambiente", {}); c.setdefault("duracao", 5)
    return sb


def _claude(cfg):
    import anthropic  # usa ANTHROPIC_API_KEY do ambiente
    msg = anthropic.Anthropic().messages.create(
        model=cfg["claude_modelo"], max_tokens=4000,
        messages=[{"role": "user", "content": PROMPT.format(
            tema=cfg["tema"], duracao=cfg["duracao_segundos"], estilo=cfg["estilo_visual"],
            idioma=cfg["idioma"])}])
    txt = msg.content[0].text
    return _valida(json.loads(re.search(r"\{.*\}", txt, re.S).group(0)))


def _reserva(cfg):
    """Storyboard offline (sem API) para o sistema nunca ficar parado."""
    t, n = cfg["tema"], 3
    d = cfg["duracao_segundos"] / n
    base = [
        ("Hoje vamos falar sobre: " + t + ".", "dia", "aproximar",
         [{"tipo": "esfera", "cor": [0.1, 0.4, 1], "pos": [0, 0, 1], "escala": 1.2, "animacao": "girar"}]),
        ("Tudo comeca com uma ideia simples que muda a forma como vemos o mundo.", "dramatica", "orbita",
         [{"tipo": "cubo", "cor": [1, 0.3, 0.1], "pos": [-1.5, 0, 0.8], "escala": 0.8, "animacao": "pular"},
          {"tipo": "cone", "cor": [0.2, 0.9, 0.4], "pos": [1.5, 0, 0.8], "escala": 0.8, "animacao": "girar"}]),
        ("E agora voce ja sabe. Ate o proximo video!", "suave", "afastar",
         [{"tipo": "boneco", "cor": [1, 0.8, 0.2], "pos": [0, 0, 0], "escala": 1, "animacao": "pular"}]),
    ]
    return {"titulo": t, "cenas": [
        {"narracao": a, "luz": b, "camera": c, "objetos": o, "duracao": d,
         "ambiente": {"cor_fundo": [0.02, 0.03, 0.08], "cor_chao": [0.15, 0.15, 0.2]}}
        for a, b, c, o in base]}


def planejar(cfg):
    if os.environ.get("ANTHROPIC_API_KEY"):
        try:
            return tentar(lambda: _claude(cfg), cfg["max_tentativas"], "claude")
        except Exception as e:
            log.error("Claude falhou, usando storyboard de reserva: %s", e)
    else:
        log.warning("ANTHROPIC_API_KEY ausente -> storyboard de reserva (offline)")
    return _reserva(cfg)
