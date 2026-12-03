"""
Kit para construir escenarios 3D con Blender (bpy) y renderizar "planos" de fondo.

Cada plano produce:
  * <nombre>.png      fondo renderizado (con overscan para movimientos de cámara)
  * <nombre>_fg.png   (opcional) capa de primer plano con alfa, va delante de personajes
  * <nombre>.json     marcas 3D proyectadas a píxeles + escala (px por metro)

Unidades: metros. Eje Z arriba.
"""
import bpy
import bmesh
import math
import json
import os
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(HERE, "assets", "fonts", "LilitaOne-Regular.ttf")

OUT_W, OUT_H = 1080, 1920
OVERSCAN = 1.18          # margen para zoom/paneo en composición


# ------------------------------------------------------------------ escena
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def setup_render(samples=40, overscan=OVERSCAN, w=OUT_W, h=OUT_H, preview=False, time_limit=100):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = 12 if preview else samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.03
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.time_limit = 0 if preview else time_limit   # tope de segundos por imagen
    sc.cycles.max_bounces = 5
    sc.cycles.diffuse_bounces = 2
    sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 6
    sc.cycles.caustics_reflective = False
    sc.cycles.caustics_refractive = False
    sc.cycles.blur_glossy = 1.0
    scale = 0.5 if preview else 1.0
    sc.render.resolution_x = int(round(w * overscan * scale / 2) * 2)
    sc.render.resolution_y = int(round(h * overscan * scale / 2) * 2)
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"
    sc.render.image_settings.color_mode = "RGBA"
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Punchy"
    sc.render.threads_mode = "AUTO"
    return sc


def world(top=(0.25, 0.5, 0.95), bottom=(0.75, 0.85, 0.95), strength=1.0, ambient=0.35, exposure=0.0, stars=0.0):
    """Cielo degradado. `strength` = brillo visible del cielo, `ambient` = luz que aporta a la escena."""
    w = bpy.data.worlds.new("World")
    sc = bpy.context.scene
    sc.world = w
    sc.view_settings.exposure = exposure
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    tc = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    ramp = nt.nodes.new("ShaderNodeValToRGB")
    nt.links.new(tc.outputs["Generated"], sep.inputs[0])
    nt.links.new(sep.outputs["Z"], ramp.inputs[0])
    ramp.color_ramp.elements[0].position = 0.5
    ramp.color_ramp.elements[0].color = (*bottom, 1)
    ramp.color_ramp.elements[1].position = 0.8
    ramp.color_ramp.elements[1].color = (*top, 1)
    cam_bg = nt.nodes.new("ShaderNodeBackground")
    cam_bg.inputs["Strength"].default_value = strength
    amb_bg = nt.nodes.new("ShaderNodeBackground")
    amb_bg.inputs["Strength"].default_value = ambient
    nt.links.new(ramp.outputs["Color"], cam_bg.inputs["Color"])
    nt.links.new(ramp.outputs["Color"], amb_bg.inputs["Color"])
    lp = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    nt.links.new(lp.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(amb_bg.outputs[0], mix.inputs[1])
    cam_out = cam_bg.outputs[0]
    if stars:
        # estrellas: puntos de Voronoi de varios tamaños + banda tenue de Vía Láctea (sólo para la cámara)
        add_sh = None
        for scale_s, size_s, bright in ((260, 0.035, 1.0), (700, 0.05, 0.55)):
            vo = nt.nodes.new("ShaderNodeTexVoronoi")
            vo.inputs["Scale"].default_value = scale_s
            nt.links.new(tc.outputs["Generated"], vo.inputs["Vector"])
            cr = nt.nodes.new("ShaderNodeValToRGB")
            cr.color_ramp.elements[0].position = 0.0
            cr.color_ramp.elements[0].color = (1, 1, 1, 1)
            cr.color_ramp.elements[1].position = size_s
            cr.color_ramp.elements[1].color = (0, 0, 0, 1)
            nt.links.new(vo.outputs["Distance"], cr.inputs[0])
            # brillo aleatorio por estrella (color de la celda)
            sep2 = nt.nodes.new("ShaderNodeSeparateColor")
            nt.links.new(vo.outputs["Color"], sep2.inputs[0])
            pw = nt.nodes.new("ShaderNodeMath")
            pw.operation = "POWER"
            pw.inputs[1].default_value = 3.0
            nt.links.new(sep2.outputs[0], pw.inputs[0])
            m1 = nt.nodes.new("ShaderNodeMath")
            m1.operation = "MULTIPLY"
            nt.links.new(cr.outputs["Color"], m1.inputs[0])
            nt.links.new(pw.outputs[0], m1.inputs[1])
            m2 = nt.nodes.new("ShaderNodeMath")
            m2.operation = "MULTIPLY"
            m2.inputs[1].default_value = stars * bright * 6
            nt.links.new(m1.outputs[0], m2.inputs[0])
            em = nt.nodes.new("ShaderNodeEmission")
            em.inputs["Color"].default_value = (0.85, 0.9, 1.0, 1)
            nt.links.new(m2.outputs[0], em.inputs["Strength"])
            if add_sh is None:
                add_sh = em.outputs[0]
            else:
                a2 = nt.nodes.new("ShaderNodeAddShader")
                nt.links.new(add_sh, a2.inputs[0])
                nt.links.new(em.outputs[0], a2.inputs[1])
                add_sh = a2.outputs[0]
        # vía láctea: ruido suave en una banda diagonal
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6
        n.inputs["Detail"].default_value = 8
        nt.links.new(tc.outputs["Generated"], n.inputs["Vector"])
        dp = nt.nodes.new("ShaderNodeVectorMath")
        dp.operation = "DOT_PRODUCT"
        dp.inputs[1].default_value = (0.55, 0.35, 0.76)
        nt.links.new(tc.outputs["Generated"], dp.inputs[0])
        band = nt.nodes.new("ShaderNodeValToRGB")
        band.color_ramp.elements[0].position = 0.0
        band.color_ramp.elements[0].color = (1, 1, 1, 1)
        band.color_ramp.elements[1].position = 0.22
        band.color_ramp.elements[1].color = (0, 0, 0, 1)
        ab = nt.nodes.new("ShaderNodeMath")
        ab.operation = "ABSOLUTE"
        nt.links.new(dp.outputs["Value"], ab.inputs[0])
        nt.links.new(ab.outputs[0], band.inputs[0])
        mm = nt.nodes.new("ShaderNodeMath")
        mm.operation = "MULTIPLY"
        nt.links.new(band.outputs["Color"], mm.inputs[0])
        nt.links.new(n.outputs["Fac"], mm.inputs[1])
        mm2 = nt.nodes.new("ShaderNodeMath")
        mm2.operation = "MULTIPLY"
        mm2.inputs[1].default_value = stars * 0.25
        nt.links.new(mm.outputs[0], mm2.inputs[0])
        em2 = nt.nodes.new("ShaderNodeEmission")
        em2.inputs["Color"].default_value = (0.6, 0.68, 0.95, 1)
        nt.links.new(mm2.outputs[0], em2.inputs["Strength"])
        a3 = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(add_sh, a3.inputs[0])
        nt.links.new(em2.outputs[0], a3.inputs[1])
        a4 = nt.nodes.new("ShaderNodeAddShader")
        nt.links.new(cam_out, a4.inputs[0])
        nt.links.new(a3.outputs[0], a4.inputs[1])
        cam_out = a4.outputs[0]
    nt.links.new(cam_out, mix.inputs[2])
    nt.links.new(mix.outputs[0], out.inputs[0])
    return w


# ------------------------------------------------------------------ materiales
_MATS = {}


def _principled(nt):
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(bsdf.outputs[0], out.inputs["Surface"])
    return bsdf


_AXIS = "z"


def _coords(nt, scale=1.0):
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = (scale, scale, scale)
    if _AXIS == "y":      # muro paralelo al eje X (mira hacia -Y)
        mp.inputs["Rotation"].default_value = (math.radians(90), 0, 0)
    elif _AXIS == "x":    # muro paralelo al eje Y
        mp.inputs["Rotation"].default_value = (math.radians(90), 0, math.radians(90))
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    return mp.outputs["Vector"]


def _ramp(nt, fac, c1, c2, p1=0.0, p2=1.0):
    r = nt.nodes.new("ShaderNodeValToRGB")
    r.color_ramp.elements[0].position = p1
    r.color_ramp.elements[0].color = (*c1, 1)
    r.color_ramp.elements[1].position = p2
    r.color_ramp.elements[1].color = (*c2, 1)
    nt.links.new(fac, r.inputs[0])
    return r.outputs["Color"]


def _bump(nt, bsdf, height, strength=0.3, dist=0.02):
    b = nt.nodes.new("ShaderNodeBump")
    b.inputs["Strength"].default_value = strength
    b.inputs["Distance"].default_value = dist
    nt.links.new(height, b.inputs["Height"])
    nt.links.new(b.outputs["Normal"], bsdf.inputs["Normal"])


def mat(name, color=(0.8, 0.8, 0.8), kind="plain", rough=0.6, metal=0.0,
        color2=None, scale=1.0, emission=0.0, bump=0.25, axis="z"):
    """kind: plain, noise, wood, planks, rock, brick, tiles, concrete, metal, gold,
    glass, emit, fabric, grass, sand, asphalt, stripes"""
    global _AXIS
    key = (name, kind)
    if key in _MATS:
        return _MATS[key]
    _AXIS = axis
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    nt = m.node_tree
    nt.nodes.clear()
    bsdf = _principled(nt)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    c2 = color2 or tuple(max(0, v * 0.7) for v in color)
    v = None
    if kind == "plain":
        bsdf.inputs["Base Color"].default_value = (*color, 1)
    elif kind in ("noise", "concrete", "fabric", "sand", "grass", "asphalt"):
        sc = {"noise": 3, "concrete": 4, "fabric": 30, "sand": 12, "grass": 9, "asphalt": 20}[kind] * scale
        v = _coords(nt)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = sc
        n.inputs["Detail"].default_value = 8
        nt.links.new(v, n.inputs["Vector"])
        col = _ramp(nt, n.outputs["Fac"], c2, color, 0.3, 0.7)
        nt.links.new(col, bsdf.inputs["Base Color"])
        _bump(nt, bsdf, n.outputs["Fac"], bump * (2 if kind in ("asphalt", "sand", "concrete") else 1))
    elif kind in ("wood", "planks"):
        v = _coords(nt, scale)
        wave = nt.nodes.new("ShaderNodeTexWave")
        wave.wave_type = "BANDS"
        wave.inputs["Scale"].default_value = 9.0
        wave.inputs["Distortion"].default_value = 2.5
        wave.inputs["Detail"].default_value = 4.0
        wave.inputs["Detail Scale"].default_value = 2.0
        if kind == "planks":
            br = nt.nodes.new("ShaderNodeTexBrick")
            br.inputs["Scale"].default_value = 1.0
            br.inputs["Mortar Size"].default_value = 0.008
            br.inputs["Brick Width"].default_value = 1.6
            br.inputs["Row Height"].default_value = 0.18
            br.inputs["Color1"].default_value = (1, 1, 1, 1)
            br.inputs["Color2"].default_value = (0.75, 0.75, 0.75, 1)
            br.inputs["Mortar"].default_value = (0.05, 0.05, 0.05, 1)
            nt.links.new(v, br.inputs["Vector"])
        nt.links.new(v, wave.inputs["Vector"])
        col = _ramp(nt, wave.outputs["Fac"], c2, color, 0.2, 0.9)
        if kind == "planks":
            mix = nt.nodes.new("ShaderNodeMix")
            mix.data_type = "RGBA"
            mix.blend_type = "MULTIPLY"
            mix.inputs["Factor"].default_value = 1.0
            nt.links.new(col, mix.inputs[6])
            nt.links.new(br.outputs["Color"], mix.inputs[7])
            nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
            _bump(nt, bsdf, br.outputs["Fac"], 0.5)
        else:
            nt.links.new(col, bsdf.inputs["Base Color"])
            _bump(nt, bsdf, wave.outputs["Fac"], 0.08)
    elif kind == "rock":
        v = _coords(nt, scale)
        vo = nt.nodes.new("ShaderNodeTexVoronoi")
        vo.inputs["Scale"].default_value = 2.5
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6
        n.inputs["Detail"].default_value = 10
        nt.links.new(v, vo.inputs["Vector"])
        nt.links.new(v, n.inputs["Vector"])
        add = nt.nodes.new("ShaderNodeMath")
        add.operation = "MULTIPLY_ADD"
        add.inputs[1].default_value = 0.6
        nt.links.new(vo.outputs["Distance"], add.inputs[0])
        nt.links.new(n.outputs["Fac"], add.inputs[2])
        col = _ramp(nt, add.outputs[0], c2, color, 0.3, 1.0)
        nt.links.new(col, bsdf.inputs["Base Color"])
        _bump(nt, bsdf, add.outputs[0], 0.7, 0.06)
    elif kind in ("brick", "tiles"):
        v = _coords(nt, scale)
        br = nt.nodes.new("ShaderNodeTexBrick")
        if kind == "brick":
            br.inputs["Scale"].default_value = 4.0
            br.inputs["Mortar Size"].default_value = 0.02
            br.inputs["Brick Width"].default_value = 0.5
            br.inputs["Row Height"].default_value = 0.25
            br.inputs["Mortar"].default_value = (0.75, 0.72, 0.66, 1)
        else:
            br.offset = 0.0
            br.inputs["Scale"].default_value = 2.0
            br.inputs["Mortar Size"].default_value = 0.015
            br.inputs["Brick Width"].default_value = 0.5
            br.inputs["Row Height"].default_value = 0.5
            br.inputs["Mortar"].default_value = (0.3, 0.3, 0.32, 1)
        br.inputs["Color1"].default_value = (*color, 1)
        br.inputs["Color2"].default_value = (*c2, 1)
        nt.links.new(v, br.inputs["Vector"])
        nt.links.new(br.outputs["Color"], bsdf.inputs["Base Color"])
        _bump(nt, bsdf, br.outputs["Fac"], -0.6, 0.02)
    elif kind == "stripes":
        v = _coords(nt, scale)
        w = nt.nodes.new("ShaderNodeTexWave")
        w.inputs["Scale"].default_value = 4
        nt.links.new(v, w.inputs["Vector"])
        cr = nt.nodes.new("ShaderNodeValToRGB")
        cr.color_ramp.interpolation = "CONSTANT"
        cr.color_ramp.elements[0].color = (*color, 1)
        cr.color_ramp.elements[1].position = 0.5
        cr.color_ramp.elements[1].color = (*c2, 1)
        nt.links.new(w.outputs["Fac"], cr.inputs[0])
        nt.links.new(cr.outputs["Color"], bsdf.inputs["Base Color"])
    elif kind in ("metal", "gold"):
        bsdf.inputs["Base Color"].default_value = (*((1.0, 0.72, 0.25) if kind == "gold" else color), 1)
        bsdf.inputs["Metallic"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = rough if kind == "metal" else 0.22
        v = _coords(nt, 1)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 25
        nt.links.new(v, n.inputs["Vector"])
        _bump(nt, bsdf, n.outputs["Fac"], 0.05)
    elif kind == "glass":
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Transmission Weight"].default_value = 1.0
        bsdf.inputs["Roughness"].default_value = 0.02
        bsdf.inputs["IOR"].default_value = 1.45
    elif kind == "liquid":
        # agua turbia: oscura, brillante, algo translúcida
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Transmission Weight"].default_value = 0.35
        bsdf.inputs["Roughness"].default_value = 0.04
        bsdf.inputs["IOR"].default_value = 1.33
        v = _coords(nt, scale)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 6
        n.inputs["Detail"].default_value = 6
        nt.links.new(v, n.inputs["Vector"])
        _bump(nt, bsdf, n.outputs["Fac"], 0.15)
    elif kind == "snow":
        v = _coords(nt, scale)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 7
        n.inputs["Detail"].default_value = 8
        nt.links.new(v, n.inputs["Vector"])
        col = _ramp(nt, n.outputs["Fac"], color2 or (0.62, 0.7, 0.86), color, 0.3, 0.75)
        nt.links.new(col, bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.8
        _bump(nt, bsdf, n.outputs["Fac"], 0.35, 0.03)
    elif kind == "ice":
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Transmission Weight"].default_value = 0.85
        bsdf.inputs["Roughness"].default_value = rough
        bsdf.inputs["IOR"].default_value = 1.31
        v = _coords(nt, scale)
        n = nt.nodes.new("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = 9
        n.inputs["Detail"].default_value = 10
        nt.links.new(v, n.inputs["Vector"])
        _bump(nt, bsdf, n.outputs["Fac"], 0.4, 0.02)
    elif kind == "textil":
        # tejido andino: bloques (tocapus) rojo/oscuro con bordes dorados y textura de trama
        v = _coords(nt, scale)
        br = nt.nodes.new("ShaderNodeTexBrick")
        br.offset = 0.5
        br.inputs["Scale"].default_value = 7.0
        br.inputs["Mortar Size"].default_value = 0.035
        br.inputs["Brick Width"].default_value = 0.5
        br.inputs["Row Height"].default_value = 0.25
        br.inputs["Color1"].default_value = (*color, 1)
        br.inputs["Color2"].default_value = (*c2, 1)
        br.inputs["Mortar"].default_value = (0.78, 0.52, 0.12, 1)
        nt.links.new(v, br.inputs["Vector"])
        w = nt.nodes.new("ShaderNodeTexWave")
        w.inputs["Scale"].default_value = 140
        nt.links.new(v, w.inputs["Vector"])
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 0.25
        nt.links.new(br.outputs["Color"], mix.inputs[6])
        nt.links.new(w.outputs["Color"], mix.inputs[7])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
        bsdf.inputs["Roughness"].default_value = 0.95
        _bump(nt, bsdf, w.outputs["Fac"], 0.15, 0.005)
    elif kind == "emit":
        bsdf.inputs["Base Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission or 5.0
    if emission and kind != "emit":
        bsdf.inputs["Emission Color"].default_value = (*color, 1)
        bsdf.inputs["Emission Strength"].default_value = emission
    _MATS[key] = m
    return m


# ------------------------------------------------------------------ geometría
def _link(obj, collection=None):
    (collection or bpy.context.scene.collection).objects.link(obj)
    return obj


def _mesh_obj(name, bm, material, collection=None, smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    if material:
        me.materials.append(material)
    return _link(ob, collection)


def _bevel(ob, width=0.02, segments=3):
    if width > 0:
        md = ob.modifiers.new("bevel", "BEVEL")
        md.width = width
        md.segments = segments
        md.limit_method = "ANGLE"
    return ob


def box(name, size, loc, material=None, rot=(0, 0, 0), bevel=0.02, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    ob = _mesh_obj(name, bm, material, collection)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return _bevel(ob, min(bevel, min(size) * 0.45))


def cyl(name, r, h, loc, material=None, rot=(0, 0, 0), segs=32, bevel=0.01, r2=None, collection=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=h)
    ob = _mesh_obj(name, bm, material, collection, smooth=True)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    _bevel(ob, bevel, 2)
    return ob


def sphere(name, r, loc, material=None, scale=(1, 1, 1), collection=None, subdiv=3):
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=r)
    ob = _mesh_obj(name, bm, material, collection, smooth=True)
    ob.location = loc
    ob.scale = scale
    return ob


def plane(name, size, loc, material=None, rot=(0, 0, 0), collection=None):
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]
    ob = _mesh_obj(name, bm, material, collection)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


def rock(name, r, loc, material, seed=0, squash=0.7, collection=None):
    import random
    rnd = random.Random(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=2, radius=r)
    for v in bm.verts:
        f = 1 + rnd.uniform(-0.25, 0.25)
        v.co *= f
        v.co.z *= squash
    ob = _mesh_obj(name, bm, material, collection)
    ob.location = loc
    ob.rotation_euler = (0, 0, rnd.uniform(0, 6.28))
    return ob


def text3d(name, body, loc, size=0.3, material=None, rot=(90, 0, 0), extrude=0.02, align="CENTER", collection=None):
    cu = bpy.data.curves.new(name, "FONT")
    cu.body = body
    cu.size = size
    cu.extrude = extrude
    cu.align_x = align
    cu.align_y = "CENTER"
    try:
        cu.font = bpy.data.fonts.load(FONT, check_existing=True)
    except Exception:
        pass
    ob = bpy.data.objects.new(name, cu)
    if material:
        cu.materials.append(material)
    ob.location = loc
    ob.rotation_euler = [math.radians(a) for a in rot]
    return _link(ob, collection)


def fg_collection():
    """Colección de primer plano: se renderiza aparte para ir delante de los personajes."""
    if "FG" in bpy.data.collections:
        return bpy.data.collections["FG"]
    c = bpy.data.collections.new("FG")
    bpy.context.scene.collection.children.link(c)
    return c


# ------------------------------------------------------------------ luces
def _aim(ob, target):
    d = Vector(target) - ob.location
    ob.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()


def area_light(name, loc, target, power=300, size=2.0, color=(1, 0.95, 0.88)):
    ld = bpy.data.lights.new(name, "AREA")
    ld.energy = power
    ld.size = size
    ld.color = color
    ob = _link(bpy.data.objects.new(name, ld))
    ob.location = loc
    _aim(ob, target)
    try:
        ob.visible_camera = False      # el panel de luz no debe verse en cámara (ni a través de vidrios)
    except Exception:
        pass
    return ob


def point_light(name, loc, power=100, color=(1, 0.8, 0.55), radius=0.1):
    ld = bpy.data.lights.new(name, "POINT")
    ld.energy = power
    ld.color = color
    ld.shadow_soft_size = radius
    ob = _link(bpy.data.objects.new(name, ld))
    ob.location = loc
    return ob


def spot_light(name, loc, target, power=500, angle=45, color=(1, 0.9, 0.7), blend=0.4, radius=0.1):
    ld = bpy.data.lights.new(name, "SPOT")
    ld.energy = power
    ld.color = color
    ld.spot_size = math.radians(angle)
    ld.spot_blend = blend
    ld.shadow_soft_size = radius
    ob = _link(bpy.data.objects.new(name, ld))
    ob.location = loc
    _aim(ob, target)
    return ob


def sun(name, rot=(50, 0, 30), strength=3.0, color=(1, 0.95, 0.85), angle=3.0):
    ld = bpy.data.lights.new(name, "SUN")
    ld.energy = strength
    ld.color = color
    ld.angle = math.radians(angle)
    ob = _link(bpy.data.objects.new(name, ld))
    ob.rotation_euler = [math.radians(a) for a in rot]
    return ob


# ------------------------------------------------------------------ cámara y marcas
def camera(loc, target, lens=28, dof_target=None, fstop=2.8, name="Cam"):
    cd = bpy.data.cameras.new(name)
    cd.lens = lens
    cd.sensor_fit = "VERTICAL"
    cd.sensor_height = 24
    if dof_target is not None:
        cd.dof.use_dof = True
        cd.dof.focus_distance = (Vector(dof_target) - Vector(loc)).length
        cd.dof.aperture_fstop = fstop
    ob = _link(bpy.data.objects.new(name, cd))
    ob.location = loc
    _aim(ob, target)
    bpy.context.scene.camera = ob
    return ob


def project(cam, point, overscan=OVERSCAN):
    """Proyecta un punto 3D a píxeles del render COMPLETO (con overscan)."""
    sc = bpy.context.scene
    co = world_to_camera_view(sc, cam, Vector(point))
    W = sc.render.resolution_x * sc.render.resolution_percentage / 100
    H = sc.render.resolution_y * sc.render.resolution_percentage / 100
    return co.x * W, (1 - co.y) * H, co.z


def render_shot(path, cam, marks=None, fg=False, char_h=1.7, fg_objects=()):
    """Renderiza el plano y guarda las marcas proyectadas.
    marks: {nombre: (x,y,z)} en el suelo. Se guarda px y escala (px de un personaje de char_h m)."""
    sc = bpy.context.scene
    sc.camera = cam
    bpy.context.view_layer.update()
    os.makedirs(os.path.dirname(path), exist_ok=True)
    info = {"w": sc.render.resolution_x, "h": sc.render.resolution_y, "overscan": OVERSCAN, "marks": {}}
    for k, p in (marks or {}).items():
        x, y, z = project(cam, p)
        x2, y2, _ = project(cam, (p[0], p[1], p[2] + char_h))
        info["marks"][k] = {"x": x, "y": y, "h": abs(y - y2), "depth": z}

    # pase principal (todo)
    fgc = bpy.data.collections.get("FG")
    sc.render.film_transparent = False
    sc.render.filepath = path + ".png"
    bpy.ops.render.render(write_still=True)

    fg_set = set()
    if fg and fgc:
        fg_set |= {o.name for o in fgc.objects}
    for o in sc.objects:
        if any(o.name.startswith(p) for p in fg_objects):
            fg_set.add(o.name)
    if fg_set:
        # pase de primer plano: sólo objetos FG, el resto como "holdout" (recorta lo que tapa)
        sc.render.film_transparent = True
        held = []
        for o in sc.objects:
            if o.type in ("MESH", "FONT", "CURVE") and o.name not in fg_set:
                o.is_holdout = True
                held.append(o)
        sc.render.filepath = path + "_fg.png"
        bpy.ops.render.render(write_still=True)
        for o in held:
            o.is_holdout = False
        sc.render.film_transparent = False
        info["fg"] = True
    with open(path + ".json", "w") as f:
        json.dump(info, f, indent=1)
    return info
