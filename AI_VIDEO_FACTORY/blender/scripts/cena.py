"""Roda DENTRO do Blender: blender -b -P cena.py -- spec.json saida.mp4 W H FPS SAMPLES ESCALA"""
import json, math, sys
import bpy
from bpy_extras.object_utils import world_to_camera_view

spec_path, saida, W, H, FPS, SAMPLES, ESCALA = sys.argv[sys.argv.index("--") + 1:][:7]
W, H, FPS, SAMPLES, ESCALA = int(W), int(H), int(FPS), int(SAMPLES), int(ESCALA)
cena = json.load(open(spec_path, encoding="utf-8"))
N = max(2, round(cena["duracao"] * FPS))
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
visiveis = []   # objetos principais, para verificar enquadramento


def mat(cor, rough=0.4, metal=0.0, brilho=0.0):
    m = bpy.data.materials.new("m"); m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*cor[:3], 1)
    b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if brilho > 0:
        b.inputs["Emission Color"].default_value = (*cor[:3], 1); b.inputs["Emission Strength"].default_value = brilho
    return m


def paint(o, cor, **kw):
    o.data.materials.append(mat(cor, **kw))
    for p in getattr(o.data, "polygons", []): p.use_smooth = True


def add(op, pos, cor, esc=(1, 1, 1), brilho=0.0, parent=None, rot=None, **kw):
    getattr(bpy.ops.mesh, op)(location=pos, **kw)
    o = bpy.context.object; o.scale = esc
    if rot: o.rotation_euler = rot
    paint(o, cor, brilho=brilho, rough=0.3)
    if parent: o.parent = parent
    return o


def grupo(pos, esc):
    r = bpy.data.objects.new("grp", None); sc.collection.objects.link(r)
    r.location = pos; r.scale = (esc,) * 3
    return r


def criar(ob):
    t, pos, e, cor, br = ob["tipo"], list(ob["pos"]), ob.get("escala", 1), ob["cor"], ob.get("brilho", 0)
    if t == "cubo": return add("primitive_cube_add", pos, cor, (e,) * 3, br, size=1.4)
    if t == "cilindro": return add("primitive_cylinder_add", pos, cor, (e,) * 3, br, radius=0.6, depth=1.4)
    if t == "cone": return add("primitive_cone_add", pos, cor, (e,) * 3, br, radius1=0.7, depth=1.4)
    if t in ("toro", "anel"): return add("primitive_torus_add", pos, cor, (e,) * 3, br, major_radius=0.7, minor_radius=0.12 if t == "anel" else 0.25)
    if t == "domo": return add("primitive_uv_sphere_add", [pos[0], pos[1], 0], cor, (e,) * 3, br, radius=1.0)
    if t == "torre":
        return add("primitive_cylinder_add", [pos[0], pos[1], 0.7 * 4 * e], cor, (e, e, 4 * e), br, radius=0.6, depth=1.4)
    if t == "rover":
        g = grupo(pos, e)
        add("primitive_cube_add", (0, 0, 0.45), cor, (1.2, 0.7, 0.3), br, parent=g, size=1)
        for x in (-0.45, 0.45):
            for y in (-0.45, 0.45):
                add("primitive_cylinder_add", (x, y, 0.2), (0.05, 0.05, 0.05), (1, 1, 0.5), 0, g, (math.pi / 2, 0, 0), radius=0.2, depth=0.2)
        return g
    if t == "boneco":
        g = grupo(pos, e)
        add("primitive_cylinder_add", (0, 0, 0.9), cor, (1, 1, 1), 0, g, radius=0.4, depth=1.0)
        add("primitive_uv_sphere_add", (0, 0, 1.75), (0.95, 0.8, 0.65), (1, 1, 1), 0, g, radius=0.38)
        for x in (-0.55, 0.55): add("primitive_cylinder_add", (x, 0, 1.0), cor, (1, 1, 1), 0, g, radius=0.1, depth=0.8)
        return g
    if t == "texto":
        bpy.ops.object.text_add(location=pos); o = bpy.context.object
        o.data.body = ob.get("texto", "Texto"); o.data.align_x = "CENTER"; o.data.extrude = 0.05; o.data.size = e
        o.rotation_euler = (math.pi / 2, 0, 0); paint(o, cor, brilho=br); return o
    return add("primitive_uv_sphere_add", pos, cor, (e,) * 3, br, radius=0.7)


# ---- ambiente ----
amb = cena.get("ambiente", {})
fundo = amb.get("cor_fundo", [0.05, 0.05, 0.1])
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes = True
bg = sc.world.node_tree.nodes["Background"]
bg.inputs["Color"].default_value = (*fundo[:3], 1); bg.inputs["Strength"].default_value = 0.8
bpy.ops.mesh.primitive_plane_add(size=80); paint(bpy.context.object, amb.get("cor_chao", [0.2, 0.2, 0.25]), rough=0.8)

# ---- objetos + animacao ----
for ob in cena["objetos"]:
    o = criar(ob); visiveis.append(o)
    a = ob.get("animacao", "nenhuma"); z0, x0, s0 = o.location.z, o.location.x, o.scale.copy()
    for p in ("location", "rotation_euler", "scale"): o.keyframe_insert(p, frame=1)
    if a == "girar": o.rotation_euler.z += math.tau; o.keyframe_insert("rotation_euler", frame=N)
    elif a in ("pular", "flutuar"):
        for k in range(1, 5):
            o.location.z = z0 + ((1.0 if a == "pular" else 0.4) if k % 2 else 0); o.keyframe_insert("location", frame=1 + (N - 1) * k // 4)
    elif a == "crescer": o.scale = s0 * 1.6; o.keyframe_insert("scale", frame=N)
    elif a == "pulsar":
        o.scale = s0 * 1.06; o.keyframe_insert("scale", frame=N // 2); o.scale = s0; o.keyframe_insert("scale", frame=N)
    elif a == "andar": o.location.x = x0 + 5; o.keyframe_insert("location", frame=N)

# ---- luz ----
cfgs = {"dia": [("SUN", 4, (1, 0.85, 0.7), (50, 0, 30)), ("AREA", 300, (1, 1, 1), 0)],
        "noite": [("SUN", 1.2, (0.4, 0.5, 1), (60, 0, -40)), ("POINT", 800, (0.4, 0.8, 1), (3, -4, 4))],
        "dramatica": [("SUN", 5, (1, 0.6, 0.35), (78, 0, 110)), ("POINT", 500, (0.5, 0.6, 1), (-4, 4, 3))],
        "suave": [("SUN", 2.5, (1, 0.95, 0.9), (40, 0, 20)), ("AREA", 400, (1, 0.9, 0.95), 0)]}
for i, (tp, en, cor, ex) in enumerate(cfgs.get(cena.get("luz"), cfgs["dia"])):
    ld = bpy.data.lights.new(f"l{i}", tp); ld.energy = en; ld.color = cor
    lo = bpy.data.objects.new(f"l{i}", ld); sc.collection.objects.link(lo)
    if tp == "SUN": lo.rotation_euler = [math.radians(a) for a in ex]
    elif tp == "AREA": lo.location = (0, -3, 7); ld.size = 8
    else: lo.location = ex

# ---- camera ----
alvo = bpy.data.objects.new("alvo", None); alvo.location = (0, 0, 1.5); sc.collection.objects.link(alvo)
pivo = bpy.data.objects.new("pivo", None); sc.collection.objects.link(pivo)
cd = bpy.data.cameras.new("cam"); cd.lens = 35 if W >= H else 45
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam; cam.parent = pivo
tr = cam.constraints.new("TRACK_TO"); tr.target = alvo; tr.track_axis = "TRACK_NEGATIVE_Z"; tr.up_axis = "UP_Y"
d0 = 11 if W >= H else 15


def montar_camera(mov):
    cam.animation_data_clear(); pivo.animation_data_clear(); pivo.rotation_euler = (0, 0, 0)
    def kp(p, f): cam.location = p; cam.keyframe_insert("location", frame=f)
    if mov == "orbita":
        kp((0, -d0, 4), 1); pivo.keyframe_insert("rotation_euler", frame=1)
        pivo.rotation_euler.z = math.radians(60); pivo.keyframe_insert("rotation_euler", frame=N)
    elif mov == "aproximar": kp((0, -d0 - 4, 4.5), 1); kp((0, -d0 + 3, 2.5), N)
    elif mov == "afastar": kp((0, -d0 + 3, 2.5), 1); kp((0, -d0 - 4, 5), N)
    elif mov == "panoramica": kp((-6, -d0, 3), 1); kp((6, -d0, 3), N)
    else: kp((0, -d0, 4), 1)


montar_camera(cena.get("camera", "orbita"))
sc.frame_set(N // 2)
dentro = sum(1 for o in visiveis
             if (lambda v: 0 <= v.x <= 1 and 0 <= v.y <= 1 and v.z > 0)(world_to_camera_view(sc, cam, o.matrix_world.translation + __import__("mathutils").Vector((0, 0, 0.5)))))
print(f"QC_VISIVEIS {dentro}/{len(visiveis)}")
if visiveis and dentro == 0:
    print("QC_AUTOCORRECAO camera fora de enquadramento -> estatica"); montar_camera("estatica")

# ---- render ----
sc.frame_start, sc.frame_end = 1, N
r = sc.render
r.engine = "BLENDER_EEVEE_NEXT"; sc.eevee.taa_render_samples = SAMPLES
r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, ESCALA
r.fps = FPS; r.filepath = saida; r.image_settings.file_format = "FFMPEG"
r.ffmpeg.format = "MPEG4"; r.ffmpeg.codec = "H264"; r.ffmpeg.constant_rate_factor = "MEDIUM"; r.ffmpeg.audio_codec = "NONE"
sc.view_settings.view_transform = "AgX"; sc.view_settings.exposure = cena.get("exposicao", 0)
bpy.ops.render.render(animation=True)
print("RENDER_OK", saida)
