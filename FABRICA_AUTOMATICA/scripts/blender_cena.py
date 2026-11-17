"""Roda DENTRO do Blender:
blender -b -P blender_cena.py -- cena.json saida.mp4 largura altura fps samples escala
Cria cena, objetos, materiais, luz, camera, animacao e renderiza H.264."""
import json, math, sys
import bpy

spec_path, saida, W, H, FPS, SAMPLES, ESCALA = sys.argv[sys.argv.index("--") + 1:][:7]
W, H, FPS, SAMPLES, ESCALA = int(W), int(H), int(FPS), int(SAMPLES), int(ESCALA)
cena = json.load(open(spec_path, encoding="utf-8"))
N = max(2, round(cena["duracao"] * FPS))

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(cor, rough=0.4, metal=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor[:3], 1)
    b.inputs["Roughness"].default_value = rough
    b.inputs["Metallic"].default_value = metal
    return m


def paint(o, cor, **kw):
    o.data.materials.append(mat(cor, **kw))
    for p in getattr(o.data, "polygons", []):
        p.use_smooth = True


def prim(tipo, pos, esc, cor):
    ops = bpy.ops.mesh
    if tipo == "cubo": ops.primitive_cube_add(size=1.4, location=pos)
    elif tipo == "cilindro": ops.primitive_cylinder_add(radius=0.6, depth=1.4, location=pos)
    elif tipo == "cone": ops.primitive_cone_add(radius1=0.7, depth=1.4, location=pos)
    elif tipo == "toro": ops.primitive_torus_add(major_radius=0.7, minor_radius=0.25, location=pos)
    else: ops.primitive_uv_sphere_add(radius=0.7, location=pos)
    o = bpy.context.object; o.scale = (esc,) * 3; paint(o, cor, rough=0.3)
    return o


def boneco(pos, esc, cor):
    """Personagem simples: corpo, cabeca, olhos e bracos agrupados num empty."""
    root = bpy.data.objects.new("boneco", None); sc.collection.objects.link(root)
    root.location = pos; root.scale = (esc,) * 3
    partes = []
    bpy.ops.mesh.primitive_cylinder_add(radius=0.4, depth=1.0, location=(0, 0, 0.9)); partes.append((bpy.context.object, cor))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.38, location=(0, 0, 1.75)); partes.append((bpy.context.object, (0.95, 0.8, 0.65)))
    for x in (-0.14, 0.14):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.06, location=(x, -0.33, 1.82)); partes.append((bpy.context.object, (0.02, 0.02, 0.02)))
    for x in (-0.55, 0.55):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.1, depth=0.8, location=(x, 0, 1.0)); partes.append((bpy.context.object, cor))
    for o, c in partes:
        paint(o, c, rough=0.5); o.parent = root
    return root


# ---- ambiente -----------------------------------------------------------------
amb = cena.get("ambiente", {})
fundo = amb.get("cor_fundo", [0.05, 0.05, 0.1])
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs["Color"].default_value = (*fundo[:3], 1)
sc.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.6
bpy.ops.mesh.primitive_plane_add(size=40, location=(0, 0, 0))
paint(bpy.context.object, amb.get("cor_chao", [0.2, 0.2, 0.25]), rough=0.6, metal=0.1)

# ---- objetos + animacao -----------------------------------------------------------
for ob in cena.get("objetos", []):
    t, pos, esc, cor = ob.get("tipo", "esfera"), ob.get("pos", [0, 0, 1]), ob.get("escala", 1), ob.get("cor", [1, 1, 1])
    if t == "boneco": o = boneco(pos, esc, cor)
    elif t == "texto":
        bpy.ops.object.text_add(location=pos); o = bpy.context.object
        o.data.body = ob.get("texto", "Texto"); o.data.align_x = "CENTER"; o.data.extrude = 0.05
        o.data.size = esc; o.rotation_euler = (math.pi / 2, 0, 0); paint(o, cor, rough=0.3)
    else: o = prim(t, pos, esc, cor)
    a = ob.get("animacao", "nenhuma"); z0 = o.location.z; s0 = o.scale.copy()
    o.keyframe_insert("location", frame=1); o.keyframe_insert("rotation_euler", frame=1); o.keyframe_insert("scale", frame=1)
    if a == "girar":
        o.rotation_euler.z += math.tau; o.keyframe_insert("rotation_euler", frame=N)
    elif a in ("pular", "flutuar"):
        h = 1.0 if a == "pular" else 0.4
        for k in range(1, 5):
            o.location.z = z0 + (h if k % 2 else 0); o.keyframe_insert("location", frame=1 + (N - 1) * k // 4)
    elif a == "crescer":
        o.scale = s0 * 1.6; o.keyframe_insert("scale", frame=N)

# ---- luz ------------------------------------------------------------------------
luz = cena.get("luz", "dia")
cfgs = {"dia": [("SUN", 4, (0.9, 0.9, 0.8), (50, 0, 30)), ("AREA", 300, (1, 1, 1), (0, 0, 0))],
        "noite": [("SUN", 1, (0.4, 0.5, 1), (60, 0, -40)), ("POINT", 600, (1, 0.6, 0.3), (2, -2, 3))],
        "dramatica": [("SUN", 5, (1, 0.7, 0.5), (75, 0, 110)), ("POINT", 500, (0.3, 0.5, 1), (-3, 3, 2))],
        "suave": [("SUN", 2.5, (1, 0.95, 0.9), (40, 0, 20)), ("AREA", 400, (1, 0.9, 0.95), (0, 0, 0))]}
for i, (tipo, energia, cor, extra) in enumerate(cfgs.get(luz, cfgs["dia"])):
    ld = bpy.data.lights.new(f"l{i}", tipo); ld.energy = energia; ld.color = cor
    lo = bpy.data.objects.new(f"l{i}", ld); sc.collection.objects.link(lo)
    if tipo == "SUN": lo.rotation_euler = [math.radians(a) for a in extra]
    elif tipo == "AREA": lo.location = (0, -3, 6); ld.size = 6
    else: lo.location = extra

# ---- camera cinematografica ----------------------------------------------------------
alvo = bpy.data.objects.new("alvo", None); alvo.location = (0, 0, 1); sc.collection.objects.link(alvo)
pivo = bpy.data.objects.new("pivo", None); pivo.location = (0, 0, 0); sc.collection.objects.link(pivo)
cd = bpy.data.cameras.new("cam"); cd.lens = 35 if W >= H else 50
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cam.parent = pivo
c = cam.constraints.new("TRACK_TO"); c.target = alvo; c.track_axis = "TRACK_NEGATIVE_Z"; c.up_axis = "UP_Y"
mov = cena.get("camera", "orbita"); d0 = 8 if W >= H else 11


def cam_pos(p, f):
    cam.location = p; cam.keyframe_insert("location", frame=f)


if mov == "orbita":
    cam_pos((0, -d0, 3), 1)
    pivo.keyframe_insert("rotation_euler", frame=1); pivo.rotation_euler.z = math.radians(70); pivo.keyframe_insert("rotation_euler", frame=N)
elif mov == "aproximar": cam_pos((0, -d0 - 3, 3.5), 1); cam_pos((0, -d0 + 2.5, 2), N)
elif mov == "afastar": cam_pos((0, -d0 + 3, 2), 1); cam_pos((0, -d0 - 2.5, 3.5), N)
elif mov == "panoramica": cam_pos((-5, -d0, 2.5), 1); cam_pos((5, -d0, 2.5), N)
else: cam_pos((0, -d0, 3), 1)

# ---- render -----------------------------------------------------------------------
sc.frame_start, sc.frame_end = 1, N
r = sc.render
r.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = SAMPLES
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, ESCALA
r.fps = FPS; r.filepath = saida
r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "MEDIUM"
r.ffmpeg.audio_codec = "NONE"
sc.view_settings.view_transform = "AgX"
bpy.ops.render.render(animation=True)
print("RENDER_OK", saida)
