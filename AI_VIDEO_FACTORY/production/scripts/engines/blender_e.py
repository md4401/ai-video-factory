"""Motor Blender (OPCIONAL, so para 3D real): cenas tridimensionais, personagens e ambientes."""
from agents.editor import agent as editor


def render(scene, dur, w, h, fps, out, cfg):
    s = dict(scene, duracao=dur)
    if not s.get("objetos"):   # sem direcao de arte 3D -> Diretor de Arte + Animador (offline ou Claude)
        from agents.art_director.agent import design
        from agents.animator.agent import animate
        s = animate({"estilo": cfg["estilo_visual"]}, design({"estilo": cfg["estilo_visual"]}, [s], cfg), cfg)[0]
    editor.render_scene(s, out, w, h, dict(cfg, fps=fps), cfg["qualidades"][cfg["qualidade"]])
    return out
