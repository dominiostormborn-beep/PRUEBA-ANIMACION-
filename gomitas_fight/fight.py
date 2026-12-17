#!/usr/bin/env python3
"""
Gomitas 3D - pelea de prueba (8 s, 1080x1920 vertical, 30 fps).

Construye la escena completa con bpy (Blender como modulo de Python):
personajes "gomita", escenario rural al atardecer, coreografia, efectos 3D
(chispas, estrellas de impacto, ondas, polvo, aura de fuego, escombros) y
renderiza cada cuadro con Cycles.

Uso:
  python3 fight.py --out frames --res 1.0 --samples 48
  python3 fight.py --out test --res 0.35 --samples 16 --frames 0,60,120
"""
import argparse, json, math, os, random, sys
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

ap = argparse.ArgumentParser()
ap.add_argument('--out', default='frames')
ap.add_argument('--res', type=float, default=1.0)
ap.add_argument('--samples', type=int, default=48)
ap.add_argument('--frames', default='all')
ap.add_argument('--save-blend', default='')
ap.add_argument('--no-render', action='store_true')
ap.add_argument('--skip-existing', action='store_true')
ap.add_argument('--view', default='Standard')
ap.add_argument('--look', default='None')
ap.add_argument('--exposure', type=float, default=-0.55)
ap.add_argument('--emit', type=float, default=0.3)
args = ap.parse_args()

random.seed(7)
FPS = 30
W, H = 1080, 1920

# ---------------------------------------------------------------------------
# Tiempo: la coreografia vive en "tiempo de historia" (s). Cada cuadro de
# salida f mapea a un s, lo que permite camara lenta y congelados (hit-stop).
# ---------------------------------------------------------------------------
TIMELINE = [  # (s_ini, s_fin, cuadros)
    (0, 57, 57), (57, 57, 3), (57, 73, 16), (73, 80, 20), (80, 143, 63),
    (143, 143, 4), (143, 151, 32), (151, 196, 45)]
S = []
for a, b, n in TIMELINE:
    for k in range(n):
        S.append(a + (b - a) * k / n)
NF = len(S)
assert NF == 240, NF


def f_of(s):
    for i, v in enumerate(S):
        if v >= s - 1e-6:
            return i
    return NF - 1


# ---------------------------------------------------------------------------
# utilidades
# ---------------------------------------------------------------------------
def clamp(x, a=0.0, b=1.0):
    return a if x < a else b if x > b else x


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


EASE = {
    'io': smooth,
    'l': lambda t: clamp(t),
    'o': lambda t: 1 - (1 - clamp(t)) ** 3,
    'oo': lambda t: 1 - (1 - clamp(t)) ** 5,
    'i': lambda t: clamp(t) ** 3,
    'i2': lambda t: clamp(t) ** 2,
    'back': lambda t: 1 + 2.2 * (clamp(t) - 1) ** 3 + 1.2 * (clamp(t) - 1) ** 2,
}


def noise1(t, seed, freqs=(1.0, 2.3, 4.7)):
    r = random.Random(seed)
    v = 0.0
    for i, fq in enumerate(freqs):
        v += math.sin(t * fq + r.uniform(0, 6.28)) / (i + 1)
    return v / 1.8


def Rx(a): return Matrix.Rotation(a, 3, 'X')
def Ry(a): return Matrix.Rotation(a, 3, 'Y')
def Rz(a): return Matrix.Rotation(a, 3, 'Z')


def V(*a):
    return Vector(a[0]) if len(a) == 1 else Vector(a)


# ---------------------------------------------------------------------------
# escena limpia
# ---------------------------------------------------------------------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
COLL = scene.collection
try:
    bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
except Exception as e:
    print('WARN interp', e)


# ---------------------------------------------------------------------------
# materiales
# ---------------------------------------------------------------------------
def _new_mat(name):
    m = bpy.data.materials.new(name)
    try:
        m.use_nodes = True
    except Exception:
        pass
    return m


def _inp(node, name, val):
    s = node.inputs.get(name)
    if s is None:
        print('WARN input', node.name, name)
        return
    s.default_value = val


def c4(c):
    return (c[0], c[1], c[2], 1.0)


def _principled_node(m):
    nt = m.node_tree
    b = nt.nodes.get('Principled BSDF')
    if b is None:
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        b = nt.nodes.new('ShaderNodeBsdfPrincipled')
        o = nt.nodes.new('ShaderNodeOutputMaterial')
        nt.links.new(b.outputs[0], o.inputs['Surface'])
    return b


def mat_principled(name, color, rough=0.5, metal=0.0, coat=0.0, coat_rough=0.04,
                   sss=0.0, sss_rad=(1.0, 0.35, 0.15), sss_scale=0.08,
                   emit=None, emit_strength=0.0, spec=0.5):
    m = _new_mat(name)
    b = _principled_node(m)
    _inp(b, 'Base Color', c4(color))
    _inp(b, 'Roughness', rough)
    _inp(b, 'Metallic', metal)
    _inp(b, 'Specular IOR Level', spec)
    if coat:
        _inp(b, 'Coat Weight', coat)
        _inp(b, 'Coat Roughness', coat_rough)
    if sss:
        _inp(b, 'Subsurface Weight', sss)
        _inp(b, 'Subsurface Radius', sss_rad)
        _inp(b, 'Subsurface Scale', sss_scale)
    if emit is not None:
        _inp(b, 'Emission Color', c4(emit))
        _inp(b, 'Emission Strength', emit_strength)
    m.diffuse_color = c4(color)
    return m


def mat_emit(name, color, strength, transparency=0.0):
    m = _new_mat(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = c4(color)
    em.inputs['Strength'].default_value = strength
    if transparency > 0:
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        mx.inputs[0].default_value = transparency
        nt.links.new(em.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs['Surface'])
    else:
        nt.links.new(em.outputs[0], o.inputs['Surface'])
    m.diffuse_color = c4(color)
    return m, em.inputs['Strength']


def mat_outline():
    m = _new_mat('outline')
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    g = nt.nodes.new('ShaderNodeNewGeometry')
    em = nt.nodes.new('ShaderNodeEmission')
    em.inputs['Color'].default_value = (0.0, 0.0, 0.0, 1)
    tr = nt.nodes.new('ShaderNodeBsdfTransparent')
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(g.outputs['Backfacing'], mx.inputs[0])
    nt.links.new(em.outputs[0], mx.inputs[1])
    nt.links.new(tr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], o.inputs['Surface'])
    return m


EMIT_GUMMY = args.emit
HAZE_COL = (0.95, 0.5, 0.52)
HAZE_D = 60.0


def mat_env(name, color, rough=0.85, color2=None, noise_scale=8.0, bump=0.0,
            haze=0.92, emit=None, emit_strength=0.0, coat=0.0):
    """Material de escenario con 'neblina' atmosferica por distancia."""
    m = _new_mat(name)
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    o = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    _inp(b, 'Roughness', rough)
    _inp(b, 'Base Color', c4(color))
    if coat:
        _inp(b, 'Coat Weight', coat)
    if emit is not None:
        _inp(b, 'Emission Color', c4(emit))
        _inp(b, 'Emission Strength', emit_strength)
    if color2 is not None or bump > 0:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 8.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        if color2 is not None:
            cr = nt.nodes.new('ShaderNodeValToRGB')
            cr.color_ramp.elements[0].position = 0.3
            cr.color_ramp.elements[0].color = c4(color)
            cr.color_ramp.elements[1].position = 0.7
            cr.color_ramp.elements[1].color = c4(color2)
            nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
            nt.links.new(cr.outputs['Color'], b.inputs['Base Color'])
        if bump > 0:
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            nz2 = nt.nodes.new('ShaderNodeTexNoise')
            nz2.inputs['Scale'].default_value = noise_scale * 6
            nz2.inputs['Detail'].default_value = 4.0
            nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
            nt.links.new(nz2.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    shader_out = b.outputs[0]
    if haze > 0:
        cd = nt.nodes.new('ShaderNodeCameraData')
        m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
        m1.inputs[1].default_value = -1.0 / HAZE_D
        nt.links.new(cd.outputs['View Distance'], m1.inputs[0])
        m2 = nt.nodes.new('ShaderNodeMath'); m2.operation = 'EXPONENT'
        nt.links.new(m1.outputs[0], m2.inputs[0])
        m3 = nt.nodes.new('ShaderNodeMath'); m3.operation = 'SUBTRACT'
        m3.inputs[0].default_value = 1.0
        nt.links.new(m2.outputs[0], m3.inputs[1])
        m4 = nt.nodes.new('ShaderNodeMath'); m4.operation = 'MULTIPLY'
        m4.inputs[1].default_value = haze
        nt.links.new(m3.outputs[0], m4.inputs[0])
        he = nt.nodes.new('ShaderNodeEmission')
        he.inputs['Color'].default_value = c4(HAZE_COL)
        he.inputs['Strength'].default_value = 0.75
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(m4.outputs[0], mx.inputs[0])
        nt.links.new(shader_out, mx.inputs[1])
        nt.links.new(he.outputs[0], mx.inputs[2])
        shader_out = mx.outputs[0]
    nt.links.new(shader_out, o.inputs['Surface'])
    m.diffuse_color = c4(color)
    return m


M_OUTLINE = mat_outline()
M_BLACK = mat_principled('stick_black', (0.012, 0.010, 0.012), rough=0.32, coat=0.4)
M_EYE_WHITE = mat_principled('eye_white', (0.95, 0.95, 0.95), rough=0.35,
                             emit=(1, 1, 1), emit_strength=0.35)
M_INK = mat_principled('ink', (0.008, 0.006, 0.006), rough=0.25, coat=0.5)
M_HILITE, _ = mat_emit('eye_hilite', (1, 1, 1), 3.0)
M_MOUTH_IN = mat_principled('mouth_in', (0.25, 0.02, 0.03), rough=0.4)
M_SCARF = mat_principled('scarf', (0.85, 0.01, 0.02), rough=0.55, sss=0.2)
M_HAT_BROWN = mat_principled('hat_brown', (0.42, 0.15, 0.04), rough=0.6, coat=0.15)
M_HAT_BAND = mat_principled('hat_band', (0.12, 0.04, 0.02), rough=0.5)
M_CAP = mat_principled('cap_navy', (0.018, 0.02, 0.035), rough=0.35, coat=0.6)
M_VISOR = mat_principled('cap_visor', (0.005, 0.005, 0.005), rough=0.12, coat=1.0)
M_GOLD = mat_principled('gold', (1.0, 0.7, 0.25), rough=0.2, metal=1.0)
M_SWEAT = mat_principled('sweat', (0.45, 0.8, 1.0), rough=0.05, coat=1.0, sss=0.3,
                         emit=(0.4, 0.75, 1.0), emit_strength=0.4)


def gummy(name, color):
    em = tuple(min(1.0, c * 1.0) for c in color)
    return mat_principled(name, color, rough=0.14, coat=0.9, coat_rough=0.02,
                          sss=0.35, sss_rad=(1.0, 0.4, 0.15), sss_scale=0.1,
                          emit=em, emit_strength=EMIT_GUMMY, spec=0.6)


# ---------------------------------------------------------------------------
# geometria
# ---------------------------------------------------------------------------
def mesh_obj(name, verts, faces, mats=(), smooth_shade=True, parent=None, mat_idx=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
    me.update()
    if smooth_shade and len(me.polygons):
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    for m in mats:
        me.materials.append(m)
    if mat_idx is not None and len(me.polygons):
        me.polygons.foreach_set('material_index', mat_idx)
    ob = bpy.data.objects.new(name, me)
    COLL.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'
    if parent is not None:
        ob.parent = parent
    return ob


def empty(name, parent=None):
    ob = bpy.data.objects.new(name, None)
    COLL.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'
    ob.empty_display_size = 0.1
    if parent is not None:
        ob.parent = parent
    return ob


def uv_sphere(seg=32, rings=16):
    vs = [(0.0, 0.0, 1.0)]
    for i in range(1, rings):
        th = math.pi * i / rings
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            vs.append((math.sin(th) * math.cos(ph), math.sin(th) * math.sin(ph), math.cos(th)))
    vs.append((0.0, 0.0, -1.0))
    fs = []
    for j in range(seg):
        fs.append((0, 1 + j, 1 + (j + 1) % seg))
    for i in range(rings - 2):
        for j in range(seg):
            a = 1 + i * seg + j
            b = 1 + i * seg + (j + 1) % seg
            fs.append((a, a + seg, b + seg, b))
    last = len(vs) - 1
    base = 1 + (rings - 2) * seg
    for j in range(seg):
        fs.append((last, base + (j + 1) % seg, base + j))
    return vs, fs


def ellipsoid(rx, ry, rz, seg=24, rings=14, center=(0, 0, 0)):
    vs, fs = uv_sphere(seg, rings)
    return [(x * rx + center[0], y * ry + center[1], z * rz + center[2]) for x, y, z in vs], fs


def superellipsoid(a, b, c, e, seg=56, rings=36):
    vs, fs = uv_sphere(seg, rings)

    def p(t):
        return math.copysign(abs(t) ** e, t)
    return [(p(x) * a, p(y) * b, p(z) * c) for x, y, z in vs], fs


def cylinder(seg=10):
    vs = []
    for z in (0.0, 1.0):
        for j in range(seg):
            ph = 2 * math.pi * j / seg
            vs.append((math.cos(ph), math.sin(ph), z))
    fs = []
    for j in range(seg):
        j2 = (j + 1) % seg
        fs.append((j, j2, seg + j2, seg + j))
    fs.append(tuple(range(seg, 2 * seg)))
    fs.append(tuple(reversed(range(seg))))
    return vs, fs


def torus(R=1.0, r=0.1, seg=40, sides=10):
    vs, fs = [], []
    for i in range(seg):
        u = 2 * math.pi * i / seg
        for j in range(sides):
            v = 2 * math.pi * j / sides
            vs.append(((R + r * math.cos(v)) * math.cos(u), (R + r * math.cos(v)) * math.sin(u), r * math.sin(v)))
    for i in range(seg):
        for j in range(sides):
            a = i * sides + j
            b = ((i + 1) % seg) * sides + j
            c = ((i + 1) % seg) * sides + (j + 1) % sides
            d = i * sides + (j + 1) % sides
            fs.append((a, b, c, d))
    return vs, fs


class MB:
    """Acumulador de mallas."""
    def __init__(self):
        self.v, self.f, self.m = [], [], []

    def add(self, vs, fs, mi=0, xf=None):
        o = len(self.v)
        for p in vs:
            p = Vector(p)
            if xf is not None:
                p = xf @ p
            self.v.append(tuple(p))
        for f in fs:
            self.f.append(tuple(i + o for i in f))
            self.m.append(mi)

    def obj(self, name, mats, smooth_shade=False, parent=None):
        return mesh_obj(name, self.v, self.f, mats, smooth_shade, parent,
                        mat_idx=self.m if len(mats) > 1 else None)


BOX_F = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]


def box_verts(size, center=(0, 0, 0), rot=None):
    sx, sy, sz = size
    vs = []
    for ix in (-1, 1):
        for iy in (-1, 1):
            for iz in (-1, 1):
                p = Vector((ix * sx / 2, iy * sy / 2, iz * sz / 2))
                if rot is not None:
                    p = rot @ p
                vs.append(tuple(p + Vector(center)))
    return vs


def add_hull(ob, t):
    me = ob.data
    vs = [tuple(v.co + v.normal * t) for v in me.vertices]
    fs = [tuple(reversed(p.vertices[:])) for p in me.polygons]
    h = mesh_obj(ob.name + '_hull', vs, fs, [M_OUTLINE], parent=ob)
    for attr in ('visible_shadow', 'visible_diffuse', 'visible_glossy',
                 'visible_transmission', 'visible_volume_scatter'):
        setattr(h, attr, False)
    return h


def curve_obj(name, pts, bevel, mat, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    cu.bevel_depth = bevel
    cu.bevel_resolution = 3
    cu.use_fill_caps = True
    sp = cu.splines.new('POLY')
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    COLL.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'
    if parent is not None:
        ob.parent = parent
    return ob


# ---------------------------------------------------------------------------
# registro de animacion: transformaciones por cuadro -> keyframes
# ---------------------------------------------------------------------------
ANIM = {}   # obj -> list[NF] de (loc, quat, scale)
ZERO3 = (0.0, 0.0, 0.0)


def put(ob, f, loc, quat=None, scale=(1, 1, 1)):
    if quat is None:
        quat = Quaternion()
    lst = ANIM.setdefault(ob, [None] * NF)
    lst[f] = (tuple(loc), tuple(quat), tuple(scale))


def put_matrix(ob, f, M):
    loc, q, sc = M.decompose()
    put(ob, f, loc, q, sc)


def hide(ob, f, at=(0, 0, -50)):
    put(ob, f, at, Quaternion(), ZERO3)


# ---------------------------------------------------------------------------
# ESCENARIO
# ---------------------------------------------------------------------------
def build_world():
    w = bpy.data.worlds.new('sunset')
    scene.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -0.05
    mr.inputs['From Max'].default_value = 0.75
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    ramp = cr.color_ramp
    ramp.elements[0].position = 0.0
    ramp.elements[0].color = (1.0, 0.56, 0.36, 1)
    ramp.elements[1].position = 1.0
    ramp.elements[1].color = (0.10, 0.05, 0.22, 1)
    e = ramp.elements.new(0.12); e.color = (0.98, 0.42, 0.42, 1)
    e = ramp.elements.new(0.32); e.color = (0.62, 0.26, 0.55, 1)
    e = ramp.elements.new(0.6); e.color = (0.30, 0.13, 0.42, 1)
    nt.links.new(mr.outputs['Result'], cr.inputs['Fac'])
    # resplandor del sol en el horizonte
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    sd = Vector((-0.25, 1.0, 0.06)).normalized()
    dot.inputs[1].default_value = tuple(sd)
    nt.links.new(tc.outputs['Generated'], dot.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'
    pw.inputs[1].default_value = 18.0
    mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'
    mx0.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs['Value'], mx0.inputs[0])
    nt.links.new(mx0.outputs[0], pw.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
    nt.links.new(pw.outputs[0], mix.inputs[0])
    nt.links.new(cr.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = (1.0, 0.6, 0.3, 1)
    nt.links.new(mix.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = 1.0
    nt.links.new(bg.outputs[0], out.inputs['Surface'])


def build_environment():
    m_road = mat_env('road', (0.03, 0.026, 0.034), rough=0.55, color2=(0.075, 0.062, 0.072),
                     noise_scale=3.0, bump=0.25, haze=0.9)
    m_dirt = mat_env('dirt', (0.30, 0.17, 0.10), rough=0.95, color2=(0.46, 0.27, 0.15),
                     noise_scale=1.5, bump=0.3)
    m_wood = mat_env('wood', (0.17, 0.08, 0.04), rough=0.8, color2=(0.28, 0.14, 0.07), noise_scale=20)
    m_wall = mat_env('wall', (0.80, 0.42, 0.24), rough=0.9, color2=(0.9, 0.55, 0.33), noise_scale=4)
    m_wall2 = mat_env('wall2', (0.85, 0.60, 0.36), rough=0.9, color2=(0.75, 0.48, 0.3), noise_scale=4)
    m_roof = mat_env('roof', (0.32, 0.10, 0.07), rough=0.7)
    m_door = mat_env('door', (0.22, 0.17, 0.14), rough=0.7)
    m_win = mat_env('window', (1.0, 0.6, 0.3), emit=(1.0, 0.55, 0.22), emit_strength=4.0, haze=0.6)
    m_grass = mat_env('grass', (0.62, 0.38, 0.12), rough=0.6, color2=(0.85, 0.6, 0.25), noise_scale=0.7,
                      emit=(0.6, 0.35, 0.1), emit_strength=0.08)
    m_tree = mat_env('tree', (0.07, 0.045, 0.04), rough=0.8)
    m_pole = mat_env('pole', (0.14, 0.08, 0.05), rough=0.8)
    m_hill = mat_env('hill', (0.45, 0.25, 0.32), rough=1.0, haze=0.97)

    # suelo / camino
    mb = MB()
    mb.add([(-2.6, -40, 0.0), (2.6, -40, 0.0), (2.6, 160, 0.0), (-2.6, 160, 0.0)], [(0, 1, 2, 3)])
    road = mb.obj('road', [m_road])
    mb = MB()
    for x0, x1 in ((-200, -2.6), (2.6, 200)):
        mb.add([(x0, -40, -0.01), (x1, -40, -0.01), (x1, 200, -0.01), (x0, 200, -0.01)], [(0, 1, 2, 3)])
    mb.obj('ground', [m_dirt])

    # cercas
    mb = MB()
    BREAK = []
    for side in (-1, 1):
        x = 3.3 * side
        y = -12.0
        while y < 75:
            mb.add(box_verts((0.1, 0.1, 1.15), (x, y, 0.55),
                             Ry(random.uniform(-0.05, 0.05)) @ Rx(random.uniform(-0.05, 0.05))), BOX_F)
            y += 1.6
        y = -12.0
        while y < 73.4:
            yc = y + 0.8
            if side == 1 and abs(yc) < 0.5:
                BREAK.append(yc)
            else:
                for z in (0.45, 0.85):
                    mb.add(box_verts((0.04, 1.62, 0.1), (x + 0.06 * side, yc, z + random.uniform(-0.02, 0.02)),
                                     Rx(random.uniform(-0.03, 0.03))), BOX_F)
            y += 1.6
    mb.obj('fences', [m_wood])

    # casas
    def house(cx, cy, w, d, h, wall, face):
        mb = MB()
        mb.add(box_verts((w, d, h), (cx, cy, h / 2)), BOX_F, 0)
        rh = 1.1
        ang = math.atan2(rh, w / 2)
        L = math.hypot(w / 2, rh) + 0.35
        for sgn in (-1, 1):
            mb.add(box_verts((L, d + 0.6, 0.12), (cx + sgn * (w / 4), cy, h + rh / 2),
                             Ry(sgn * ang)), BOX_F, 1)
        # hastial (triangulos)
        for sy in (-1, 1):
            yy = cy + sy * d / 2
            mb.add([(cx - w / 2, yy, h), (cx + w / 2, yy, h), (cx, yy, h + rh)],
                   [(0, 1, 2) if sy < 0 else (0, 2, 1)], 0)
        fx = cx + face * (w / 2 + 0.03)
        mb.add(box_verts((0.08, 0.9, 1.9), (fx, cy - d * 0.18, 0.95)), BOX_F, 2)
        for wy in (cy + d * 0.12, cy + d * 0.34):
            mb.add(box_verts((0.08, 0.8, 0.75), (fx, wy, 1.55)), BOX_F, 3)
        return mb.obj('house', [wall, m_roof, m_door, m_win])

    for i, y in enumerate((5, 17, 30, 44, 60)):
        house(-8.6, y, 6.5, 7.5, 2.8, m_wall if i % 2 == 0 else m_wall2, 1)
    for i, y in enumerate((11, 24, 37, 52, 70)):
        house(8.8, y, 6.5, 8.0, 2.9, m_wall2 if i % 2 == 0 else m_wall, -1)

    # postes de luz + cables
    for side, x, ys in ((1, 4.4, (-4, 13, 30, 47, 64, 81)), (-1, -4.6, (6, 24, 42, 60, 78))):
        mb = MB()
        tops = []
        for y in ys:
            cv, cf = cylinder(8)
            mb.add(cv, cf, 0, Matrix.LocRotScale(Vector((x, y, 0)), None, Vector((0.11, 0.11, 8.5))))
            mb.add(box_verts((1.9, 0.14, 0.14), (x, y, 7.9)), BOX_F, 0)
            mb.add(box_verts((1.3, 0.12, 0.12), (x, y, 7.3)), BOX_F, 0)
            tops.append((x, y))
        mb.obj('poles', [m_pole])
        for (xa, ya), (xb, yb) in zip(tops[:-1], tops[1:]):
            for dx, z in ((-0.85, 7.95), (0.85, 7.95), (-0.55, 7.35), (0.55, 7.35)):
                # la cruceta va a lo largo de x? no: va en y; los cables corren en y, separados en x
                pts = [(lerp(xa, xb, k / 12) + dx * 0.6, lerp(ya, yb, k / 12), z - 0.9 * 4 * (k / 12) * (1 - k / 12))
                       for k in range(13)]
                curve_obj('wire', pts, 0.012, m_tree)

    # arbol seco (ramas recursivas)
    mb = MB()
    rng = random.Random(3)

    def branch(p, d, L, r, depth):
        d = d.normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        cv, cf = cylinder(7)
        r2 = r * 0.68
        vs = []
        for (x, y, z) in cv:
            rr = r if z == 0 else r2
            vs.append(tuple(p + q @ Vector((x * rr, y * rr, z * L))))
        mb.add(vs, cf)
        end = p + d * L
        if depth == 0:
            return
        n = 2 if depth > 2 else rng.choice((2, 3))
        for i in range(n):
            nd = d + Vector((rng.uniform(-0.9, 0.9), rng.uniform(-0.6, 0.6), rng.uniform(-0.1, 0.5)))
            branch(end, nd, L * rng.uniform(0.62, 0.8), r2, depth - 1)
    branch(Vector((-4.3, 10.5, 0)), Vector((0.05, 0, 1)), 1.9, 0.13, 5)
    branch(Vector((5.2, 33, 0)), Vector((0.0, 0, 1)), 1.6, 0.11, 4)
    mb.obj('trees', [m_tree], smooth_shade=True)

    # pasto seco a lo largo de las cercas
    mb = MB()
    vs, fs = [], []
    for side in (-1, 1):
        for i in range(7000):
            y = rng.uniform(-14, 75)
            x = side * (3.3 + rng.uniform(-0.75, 0.9))
            if side == 1 and abs(y) < 1.2 and x < 3.5:
                continue
            h = rng.uniform(0.25, 0.75)
            a = rng.uniform(0, math.pi)
            lean = Vector((rng.uniform(-0.25, 0.25), rng.uniform(-0.25, 0.25), 0))
            wv = Vector((math.cos(a), math.sin(a), 0)) * 0.022
            base = Vector((x, y, 0))
            o = len(vs)
            vs += [tuple(base - wv), tuple(base + wv), tuple(base + lean * h + Vector((0, 0, h)))]
            fs.append((o, o + 1, o + 2))
    mb.add(vs, fs)
    g = mb.obj('grass', [m_grass])

    # colinas lejanas
    mb = MB()
    vs, fs = [], []
    nx = 60
    for row, (y, amp, base) in enumerate(((130, 7, 2), (160, 12, 4))):
        o = len(vs)
        for i in range(nx + 1):
            x = -160 + 320 * i / nx
            z = base + amp * (0.5 + 0.5 * math.sin(x * 0.045 + row * 2)) * (0.6 + 0.4 * math.sin(x * 0.11 + 1 + row))
            vs += [(x, y, -1), (x, y, z)]
        for i in range(nx):
            a = o + 2 * i
            fs.append((a, a + 2, a + 3, a + 1))
    mb.add(vs, fs)
    mb.obj('hills', [m_hill])
    return BREAK, m_wood


def build_dust_motes():
    m, _ = mat_emit('mote', (1.0, 0.78, 0.5), 4.0)
    objs = []
    rng = random.Random(11)
    for g in range(3):
        mb = MB()
        for i in range(70):
            r = rng.uniform(0.006, 0.016)
            c = (rng.uniform(-6, 6), rng.uniform(-5, 14), rng.uniform(0.1, 4.5))
            vs, fs = ellipsoid(r, r, r, 6, 4, c)
            mb.add(vs, fs)
        objs.append(mb.obj('motes%d' % g, [m]))
    return objs


def build_lights():
    def sun(name, rot, energy, color, angle=2.0):
        ld = bpy.data.lights.new(name, 'SUN')
        ld.energy = energy
        ld.color = color
        ld.angle = math.radians(angle)
        ob = bpy.data.objects.new(name, ld)
        COLL.objects.link(ob)
        ob.rotation_euler = rot
        return ob
    sun('sun_back', Euler((math.radians(-78), 0, math.radians(15)), 'XYZ'), 4.0, (1.0, 0.55, 0.32))
    sun('sun_key', Euler((math.radians(58), 0, math.radians(-30)), 'XYZ'), 2.2, (1.0, 0.72, 0.62), 6.0)
    ld = bpy.data.lights.new('fill', 'AREA')
    ld.energy = 700
    ld.size = 6
    ld.color = (0.85, 0.6, 0.95)
    ob = bpy.data.objects.new('fill', ld)
    COLL.objects.link(ob)
    ob.location = (0, -9, 4)
    ob.rotation_euler = Euler((math.radians(65), 0, 0), 'XYZ')


def point_light(name, color, radius=0.2):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = 0.0
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


build_world()
BREAK_YS, M_WOOD = build_environment()
MOTES = build_dust_motes()
build_lights()


# ---------------------------------------------------------------------------
# PERSONAJES
# ---------------------------------------------------------------------------
HA, HB, HC, HE = 0.26, 0.31, 0.30, 0.6   # semiejes de la cabeza (x prof, y ancho, z alto)
HIP0 = 0.93
PIVOT = 0.9
TORSO_L = 0.56
SH_L = 0.50
NECK_HEAD = 0.34
ARM1 = ARM2 = 0.31
LEG1 = LEG2 = 0.47

DEFAULT = dict(pos=(0, 0, 0), yaw=0.0, pitch=0.0, roll=0.0, crouch=0.02, lean=0.05,
               lean_side=0.0, head=(0, 0, 0), hR=(0.04, -0.14, -0.58), hL=(0.04, 0.14, -0.58),
               fR=(0.0, -0.11, 0.065), fL=(0.0, 0.11, 0.065), brow=0.0, brow_h=0.0,
               look=(0, 0), eye=1.0, pupil=1.0, mouth='smile', mouth_amt=1.0,
               bounce=0.0, tremble=0.0, xeyes=0.0)


def cowboy_hat(name):
    root = empty(name)
    # ala
    vs, fs = [], []
    nth, nr = 56, 7
    r_in, r_out = 0.255, 0.47
    for i in range(nr):
        rt = i / (nr - 1)
        r = lerp(r_in, r_out, rt)
        for j in range(nth):
            th = 2 * math.pi * j / nth
            x = r * math.cos(th) * 0.92
            y = r * math.sin(th)
            z = 0.13 * rt ** 2 * abs(math.sin(th)) ** 1.6 - 0.035 * rt ** 2 * abs(math.cos(th))
            vs.append((x, y, z))
    for i in range(nr - 1):
        for j in range(nth):
            a = i * nth + j
            b = i * nth + (j + 1) % nth
            fs.append((a, b, b + nth, a + nth))
    brim = mesh_obj(name + '_brim', vs, fs, [M_HAT_BROWN], parent=root)
    sol = brim.modifiers.new('sol', 'SOLIDIFY')
    sol.thickness = 0.022
    sol.offset = 0.0
    # copa
    prof = [(0.27, 0.0), (0.265, 0.07), (0.25, 0.15), (0.225, 0.2), (0.17, 0.235), (0.09, 0.245), (0.0, 0.24)]
    vs, fs = [], []
    for i, (r, z) in enumerate(prof[:-1]):
        for j in range(nth):
            th = 2 * math.pi * j / nth
            y = r * math.sin(th) * 0.9
            x = r * math.cos(th) * 0.95
            dent = 0.06 * max(0.0, 1 - abs(y) / 0.09) * clamp((z - 0.15) / 0.09)
            vs.append((x, y, z - dent))
    top = len(vs)
    vs.append((0, 0, prof[-1][1] - 0.07))
    for i in range(len(prof) - 2):
        for j in range(nth):
            a = i * nth + j
            b = i * nth + (j + 1) % nth
            fs.append((a, b, b + nth, a + nth))
    li = (len(prof) - 2) * nth
    for j in range(nth):
        fs.append((li + j, li + (j + 1) % nth, top))
    mesh_obj(name + '_crown', vs, fs, [M_HAT_BROWN], parent=root)
    tv, tf = torus(1.0, 0.07, 48, 8)
    band = mesh_obj(name + '_band', [(x * 0.268 * 0.95, y * 0.268 * 0.9, z * 0.5 + 0.035) for x, y, z in tv], tf,
                    [M_HAT_BAND], parent=root)
    return root


def police_cap(name):
    root = empty(name)
    nth = 48
    prof = [(0.265, 0.0), (0.27, 0.07), (0.31, 0.13), (0.33, 0.165), (0.3, 0.18), (0.15, 0.19), (0.0, 0.19)]
    vs, fs = [], []
    for r, z in prof[:-1]:
        for j in range(nth):
            th = 2 * math.pi * j / nth
            vs.append((r * math.cos(th) * 0.92 + (0.02 if z > 0.1 else 0), r * math.sin(th), z))
    top = len(vs)
    vs.append((0.0, 0, prof[-1][1]))
    for i in range(len(prof) - 2):
        for j in range(nth):
            a = i * nth + j
            b = i * nth + (j + 1) % nth
            fs.append((a, b, b + nth, a + nth))
    li = (len(prof) - 2) * nth
    for j in range(nth):
        fs.append((li + j, li + (j + 1) % nth, top))
    mesh_obj(name + '_crown', vs, fs, [M_CAP], parent=root)
    tv, tf = torus(1.0, 0.13, 48, 8)
    mesh_obj(name + '_band', [(x * 0.27 * 0.92, y * 0.27, z * 0.3 + 0.035) for x, y, z in tv], tf,
             [M_VISOR], parent=root)
    # visera
    vs, fs = [], []
    n = 24
    for i in range(3):
        rt = i / 2
        for j in range(n + 1):
            th = math.radians(-78 + 156 * j / n)
            r = lerp(0.25, 0.43 - 0.12 * abs(th) / math.radians(78), rt)
            x = r * math.cos(th) * 0.95
            y = r * math.sin(th) * 1.02
            z = -0.09 * (x - 0.2) * 1.0 * rt
            vs.append((x, y, z + 0.01))
    for i in range(2):
        for j in range(n):
            a = i * (n + 1) + j
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    vis = mesh_obj(name + '_visor', vs, fs, [M_VISOR], parent=root)
    sol = vis.modifiers.new('sol', 'SOLIDIFY')
    sol.thickness = 0.018
    # placa dorada
    vs, fs = ellipsoid(0.012, 0.045, 0.045, 16, 10, (0.305, 0, 0.1))
    badge = mesh_obj(name + '_badge', vs, fs, [M_GOLD], parent=root)
    badge.rotation_quaternion = Quaternion((0, 1, 0), -0.3)
    return root


class Char:
    def __init__(self, name, color, hat):
        self.name = name
        self.keys = []
        self.jiggles = []
        self.blinks = []
        self.m_head = gummy(name + '_gummy', color)
        self.m_hand = gummy(name + '_hand', color)
        self.m_pupil = mat_principled(name + '_pupil', (0.006, 0.005, 0.005), rough=0.2, coat=0.6,
                                      emit=(1.0, 0.55, 0.1), emit_strength=0.0)
        self.color = color
        self.prev_q = {}
        self.prev_d = {}
        self._build(hat)

    def _build(self, hat):
        n = self.name
        vs, fs = superellipsoid(HA, HB, HC, HE)
        self.head = mesh_obj(n + '_head', vs, fs, [self.m_head])
        add_hull(self.head, 0.013)
        # ojos
        self.eyes = []
        for side in (1, -1):
            er = empty(n + '_eye%d' % side, self.head)
            parts = {}
            vs, fs = ellipsoid(1, 1, 1, 24, 14)
            parts['outline'] = mesh_obj(n + '_eyeout', vs, fs, [M_INK], parent=er)
            parts['white'] = mesh_obj(n + '_eyewhite', vs, fs, [M_EYE_WHITE], parent=er)
            parts['pupil'] = mesh_obj(n + '_pupil', vs, fs, [self.m_pupil], parent=er)
            parts['hi'] = mesh_obj(n + '_hi', vs, fs, [M_HILITE], parent=er)
            parts['x1'] = mesh_obj(n + '_x1', vs, fs, [M_INK], parent=er)
            parts['x2'] = mesh_obj(n + '_x2', vs, fs, [M_INK], parent=er)
            for p in ('hi',):
                parts[p].visible_shadow = False
            brow = mesh_obj(n + '_brow', vs, fs, [M_INK], parent=self.head)
            self.eyes.append((side, er, parts, brow))
        # bocas
        self.mouths = {}
        def arc(fn):
            return [(0.0, y, fn(y)) for y in [(-0.07 + 0.14 * k / 10) for k in range(11)]]
        self.mouths['smile'] = curve_obj(n + '_smile', arc(lambda y: 4.6 * y * y), 0.0075, M_INK, self.head)
        self.mouths['frown'] = curve_obj(n + '_frown', arc(lambda y: -4.0 * y * y + 0.012), 0.0075, M_INK, self.head)
        self.mouths['smirk'] = curve_obj(n + '_smirk', arc(lambda y: 4.0 * y * y - 0.16 * y), 0.0075, M_INK, self.head)
        vs, fs = ellipsoid(1, 1, 1, 24, 14)
        mo = empty(n + '_open', self.head)
        mesh_obj(n + '_open_in', [(x * 0.006, y * 0.045, z * 0.05) for x, y, z in vs], fs, [M_MOUTH_IN], parent=mo)
        mesh_obj(n + '_open_out', [(x * 0.004 - 0.004, y * 0.055, z * 0.06) for x, y, z in vs], fs, [M_INK], parent=mo)
        self.mouths['open'] = mo
        # palos
        cv, cf = cylinder(10)
        self.segs = {}
        for s in ('torso', 'uaR', 'faR', 'uaL', 'faL', 'thR', 'shR', 'thL', 'shL'):
            self.segs[s] = mesh_obj(n + '_' + s, cv, cf, [M_BLACK])
        sv, sf = uv_sphere(12, 8)
        self.joints = {}
        for j in ('sh', 'elR', 'elL', 'hip', 'knR', 'knL'):
            self.joints[j] = mesh_obj(n + '_j' + j, sv, sf, [M_BLACK])
        vs, fs = ellipsoid(0.078, 0.078, 0.078, 24, 14)
        self.hands = {}
        for s in ('R', 'L'):
            h = mesh_obj(n + '_hand' + s, vs, fs, [self.m_hand])
            add_hull(h, 0.009)
            self.hands[s] = h
        vs, fs = ellipsoid(0.125, 0.075, 0.062, 24, 14)
        self.feet = {}
        for s in ('R', 'L'):
            ft = mesh_obj(n + '_foot' + s, vs, fs, [self.m_hand])
            add_hull(ft, 0.009)
            self.feet[s] = ft
        tv, tf = torus(1.0, 0.45, 32, 10)
        self.scarf = mesh_obj(n + '_scarf', [(x * 0.065, y * 0.065, z * 0.065) for x, y, z in tv], tf, [M_SCARF])
        self.flap = mesh_obj(n + '_flap', box_verts((0.03, 0.10, 0.24)), BOX_F, [M_SCARF], smooth_shade=False)
        if hat == 'cowboy':
            self.hat = cowboy_hat(n + '_hat')
            self.hat_off = Matrix.LocRotScale(Vector((-0.015, 0, 0.215)), Quaternion((0, 1, 0), -0.13), None)
        else:
            self.hat = police_cap(n + '_hat')
            self.hat_off = Matrix.LocRotScale(Vector((-0.01, 0, 0.205)), Quaternion((0, 1, 0), 0.06), None)

    # --- keys -------------------------------------------------------------
    def key(self, s, ease='io', **kw):
        base = dict(self.keys[-1][1]) if self.keys else dict(DEFAULT)
        base.update(kw)
        self.keys.append((s, base, ease))
        self.keys.sort(key=lambda k: k[0])
        return base

    def pose(self, s):
        ks = self.keys
        if s <= ks[0][0]:
            return dict(ks[0][1])
        if s >= ks[-1][0]:
            return dict(ks[-1][1])
        for i in range(len(ks) - 1):
            if ks[i][0] <= s < ks[i + 1][0]:
                a, b = ks[i], ks[i + 1]
                t = EASE[b[2]]((s - a[0]) / (b[0] - a[0]))
                out = {}
                for k, va in a[1].items():
                    vb = b[1][k]
                    if isinstance(va, str):
                        out[k] = va if t < 0.5 or (k == 'mouth' and t < 0.999) else vb
                        if k == 'mouth':
                            out[k] = va if (s - a[0]) < (b[0] - a[0]) * 0.5 else vb
                    elif isinstance(va, (tuple, list)):
                        out[k] = tuple(lerp(x, y, t) for x, y in zip(va, vb))
                    else:
                        out[k] = lerp(va, vb, t)
                return out

    # --- evaluacion completa ------------------------------------------------
    def evaluate(self, s):
        p = self.pose(s)
        st = {'p': p}
        crouch = p['crouch'] + p['bounce'] * 0.035 * (0.5 + 0.5 * math.sin(2 * math.pi * s / 11.0))
        pos = Vector(p['pos'])
        if p['tremble'] > 0:
            pos += Vector((noise1(s * 3.1, hash(self.name) % 97), noise1(s * 2.7, hash(self.name) % 89), 0)) * 0.012 * p['tremble']
        Rroot = Rz(p['yaw']) @ Ry(p['pitch']) @ Rx(p['roll'])
        Mroot = Matrix.Translation(pos) @ Matrix.Translation((0, 0, PIVOT)) @ Rroot.to_4x4() @ Matrix.Translation((0, 0, -PIVOT))
        st['Mroot'] = Mroot
        st['Rroot'] = Rroot
        Rt = Ry(p['lean']) @ Rx(-p['lean_side'])
        hip = Vector((0, 0, HIP0 - crouch))
        neck = hip + Rt @ Vector((0, 0, TORSO_L))
        sc = hip + Rt @ Vector((0, 0, SH_L))
        hp, hy, hr = p['head']
        Rh = Rt @ Rz(hy) @ Ry(hp) @ Rx(hr)
        hc = neck + Rh @ Vector((0, 0, NECK_HEAD))
        W_ = lambda v: Mroot @ v
        st['hip'] = W_(hip); st['neck'] = W_(neck); st['sc'] = W_(sc)
        # brazos
        for sd, sgn in (('R', -1), ('L', 1)):
            sh = sc + Rt @ Vector((0, 0.06 * sgn, 0))
            tgt = sc + Vector(p['h' + sd])
            el, hand = ik2(sh, tgt, ARM1, ARM2, Vector((-0.35, sgn * 1.0, -0.7)))
            st['sh' + sd] = W_(sh); st['el' + sd] = W_(el); st['hand' + sd] = W_(hand)
            hp_ = hip + Vector((0, 0.075 * sgn, 0))
            ft = Vector(p['f' + sd])
            kn, foot = ik2(hp_, ft, LEG1, LEG2, Vector((1.0, sgn * 0.2, 0.0)))
            st['hp' + sd] = W_(hp_); st['kn' + sd] = W_(kn); st['foot' + sd] = W_(foot)
        # cabeza con 'jiggle' de gomita
        kx = kz = 0.0
        for (s0, amp, axis) in self.jiggles:
            if s >= s0:
                t = s - s0
                k = amp * math.exp(-t / 7.0) * math.cos(2 * math.pi * t / 6.5)
                if axis == 'x':
                    kx += k
                else:
                    kz += k
        sx = 1 - kx + 0.5 * kz
        sy = 1 + 0.5 * kx + 0.5 * kz
        sz = 1 - kz + 0.5 * kx
        Rhw = (Rroot @ Rh)
        st['head_rot'] = Rhw.to_quaternion()
        st['head_pos'] = W_(hc)
        st['head_scale'] = Vector((sx, sy, sz))
        st['Mhead'] = Matrix.LocRotScale(st['head_pos'], st['head_rot'], st['head_scale'])
        st['torso_rot'] = (Rroot @ Rt).to_quaternion()
        st['root_rot'] = Rroot.to_quaternion()
        # parpadeo
        blink = 1.0
        for b in self.blinks:
            d = abs(s - b)
            if d < 2.5:
                blink = min(blink, 0.08 + 0.92 * (d / 2.5) ** 1.5)
        st['blink'] = blink
        return st


def ik2(A, T, l1, l2, pole):
    d = T - A
    dist = d.length
    if dist < 1e-6:
        d = Vector((0, 0, -1)); dist = 1e-6
    u = d / dist
    dc = min(dist, (l1 + l2) * 0.999)
    dc = max(dc, abs(l1 - l2) + 1e-3)
    a = (l1 * l1 - l2 * l2 + dc * dc) / (2 * dc)
    h = math.sqrt(max(l1 * l1 - a * a, 0.0))
    pp = pole - u * pole.dot(u)
    if pp.length < 1e-6:
        pp = u.orthogonal()
    pp.normalize()
    return A + u * a + pp * h, A + u * dc


O = Char('naranja', (1.0, 0.26, 0.015), 'cowboy')
Y = Char('amarillo', (1.0, 0.6, 0.015), 'cap')

# ---------------------------------------------------------------------------
# COREOGRAFIA (tiempo de historia, 30 por segundo)
# ---------------------------------------------------------------------------
PI = math.pi
STANCE = dict(crouch=0.11, lean=0.12, hR=(0.2, -0.1, 0.03), hL=(0.3, 0.07, 0.1),
              fR=(-0.23, -0.14, 0.065), fL=(0.24, 0.12, 0.065))


def align(ch, s, part, target_x):
    """Ajusta pos.x de la key en s para que la parte llegue a target_x."""
    st = ch.evaluate(s)
    dx = target_x - st[part].x
    for i, (ks, p, e) in enumerate(ch.keys):
        if abs(ks - s) < 1e-6:
            x, y, z = p['pos']
            p['pos'] = (x + dx, y, z)
            return p['pos']
    raise RuntimeError('no key')


C1, C2, C3 = 56.5, 74.8, 142.5   # contactos: golpe, patada, super golpe
CRASH = 151.0                     # choque contra la cerca
HAT_LAND = 170.0

# --- Amarillo (policia) ---
Y.key(0, pos=(1.3, 0, 0), yaw=PI, **STANCE, bounce=1.0, brow=0.5, brow_h=0.3, mouth='smirk', look=(0, 0))
Y.key(44, bounce=1.0)
Y.key(51, bounce=0.0, eye=1.25, brow=-0.3, mouth='open', mouth_amt=0.5, look=(0, 0.1))
Y.key(54.5, 'o', hR=(0.27, -0.03, 0.2), hL=(0.25, 0.04, 0.25), crouch=0.15, lean=0.02, head=(0.18, 0, 0), eye=0.6, brow=0.8, mouth='frown')
Y.key(C1, eye=0.5)
Y.key(58)
Y.key(62.5, 'o', pos=(1.95, 0, 0), crouch=0.2, lean=-0.12, head=(0.0, 0, 0))
Y.key(65, **STANCE, eye=1.0, brow=1.0, mouth='frown', head=(0, 0, 0))
Y.key(67, 'io', pos=(1.65, 0, 0.0), yaw=PI - 0.9, crouch=0.16, lean=0.08, fL=(0.15, 0.12, 0.25))
Y.key(69.5, 'l', pos=(1.35, 0, 0.12), yaw=PI - 2.4, lean=-0.15, fL=(0.3, 0.12, 0.65), fR=(-0.05, -0.12, 0.1),
      hR=(-0.05, -0.32, 0.05), hL=(0.05, 0.32, 0.1), mouth='open', mouth_amt=0.8)
Y.key(72, 'l', pos=(1.1, 0, 0.2), yaw=PI - 4.2, lean=-0.4, fL=(0.45, 0.1, 1.25), fR=(-0.1, -0.12, 0.15))
Y.key(C2, 'o', pos=(0.9, 0, 0.16), yaw=PI - 2 * PI, lean=-0.55, fL=(0.58, 0.08, 1.62), fR=(-0.12, -0.12, 0.08),
      hR=(-0.15, -0.35, 0.1), hL=(0.1, 0.35, 0.22), mouth='open', mouth_amt=1.2, brow=1.0, eye=0.8)
# alinear patada con la cabeza del naranja se hace despues de definir al naranja

# --- Naranja (vaquero) ---
O.key(0, pos=(-1.3, 0, 0), **STANCE, bounce=1.0, brow=0.5, mouth='frown')
O.key(27, brow=0.6)
O.key(31, brow=1.05, eye=0.85, look=(0.15, 0.0))
O.key(44, bounce=1.0)
O.key(48, 'io', bounce=0.0, crouch=0.24, lean=-0.06, hR=(-0.12, -0.17, 0.0), hL=(0.24, 0.09, 0.12),
      fR=(-0.3, -0.14, 0.065), fL=(0.2, 0.12, 0.065), mouth='open', mouth_amt=0.5, eye=0.75)
O.key(52, 'i2', pos=(-0.6, 0, 0.05), lean=0.38, crouch=0.15, fR=(-0.52, -0.13, 0.2), fL=(0.34, 0.12, 0.065),
      hR=(-0.1, -0.17, 0.05))
O.key(C1, 'o', pos=(0.1, 0, 0), lean=0.3, crouch=0.13, hR=(0.62, -0.01, 0.22), hL=(0.08, 0.12, 0.02),
      fR=(-0.46, -0.14, 0.065), fL=(0.4, 0.12, 0.065), mouth='open', mouth_amt=1.25, eye=0.9)
yst = Y.evaluate(C1)
align(O, C1, 'handR', 0.5 * (yst['handR'].x + yst['handL'].x) - 0.13)
oc1 = O.keys[-1][1]['pos']
O.key(58)
O.key(64, 'o', pos=(oc1[0] - 0.3, 0, 0), **STANCE, mouth='frown', eye=0.85)
O.key(70, look=(-0.2, 0.15))
O.key(C2 - 0.2, look=(-0.1, 0.3), eye=1.1)
# patada: alinear pie de amarillo con la cabeza del naranja
ost = O.evaluate(C2)
align(Y, C2, 'footL', ost['head_pos'].x + HA + 0.05)
yc2 = Y.keys[-1][1]['pos']
Y.key(77, 'o', yaw=-PI - 0.35, fL=(0.45, 0.25, 1.35), pos=(yc2[0] - 0.08, 0, 0.12))
Y.key(81, 'io', pos=(yc2[0] - 0.05, 0, 0), yaw=-PI, **STANCE, mouth='smirk', brow=0.3, brow_h=0.4, eye=1.0, bounce=1.0)

# naranja sale volando
ox = O.keys[-1][1]['pos'][0]
O.key(C2 + 1.2, 'o', pos=(ox - 0.35, 0, 0.25), pitch=-0.5, hR=(0.15, -0.38, 0.3), hL=(0.1, 0.38, 0.35),
      fR=(0.3, -0.15, 0.3), fL=(0.38, 0.15, 0.4), head=(-0.3, 0.2, 0.3), mouth='open', mouth_amt=0.9,
      eye=1.35, pupil=0.7, brow=-0.6, look=(0.4, 0.5), lean=-0.1, crouch=0.05)
O.key(80, 'l', pos=(ox - 0.85, 0, 0.1), pitch=-1.15)
O.key(84, 'i2', pos=(ox - 1.2, 0, -0.7), pitch=-1.45, hR=(-0.16, -0.36, -0.1), hL=(-0.16, 0.38, -0.12),
      fR=(-0.14, -0.13, 0.1), fL=(-0.12, 0.15, 0.12), head=(0, 0, 0))
O.key(85.5, 'o', pos=(ox - 1.3, 0, -0.62))
O.key(87, 'i2', pos=(ox - 1.38, 0, -0.7))
O.key(93, 'o', pos=(ox - 1.6, 0, -0.7), eye=0.45, mouth='open', mouth_amt=0.4, brow=-0.3, look=(0, 0))
O.key(96, 'io', pos=(ox - 1.6, 0, -0.62), pitch=-1.1, hR=(-0.1, -0.3, -0.3), hL=(-0.1, 0.3, -0.3),
      fR=(0.15, -0.13, 0.2), fL=(0.12, 0.15, 0.22), eye=0.8, brow=0.8, mouth='frown')
O.key(100, 'o', pos=(ox - 1.55, 0, 0.3), pitch=0.15, crouch=0.2, fR=(-0.1, -0.15, 0.25), fL=(0.15, 0.15, 0.3),
      hR=(0.1, -0.3, 0.1), hL=(0.1, 0.3, 0.1))
O.key(104, 'i2', pos=(ox - 1.5, 0, 0), pitch=0.0, **STANCE, eye=0.8, brow=1.0)
ox2 = ox - 1.5
# carga de poder
O.key(107, crouch=0.26, lean=0.22, hR=(0.0, -0.28, -0.38), hL=(0.0, 0.28, -0.38), fR=(-0.05, -0.23, 0.065),
      fL=(0.05, 0.23, 0.065), head=(0.3, 0, 0), eye=0.6, brow=1.0, mouth='frown')
O.key(114, 'o', head=(-0.22, 0, 0), mouth='open', mouth_amt=1.35, eye=1.0, crouch=0.2, lean=0.0,
      hR=(0.05, -0.33, -0.28), hL=(0.05, 0.33, -0.28), tremble=1.0)
O.key(131, tremble=1.6)
O.key(135, 'io', crouch=0.3, lean=0.45, hR=(-0.15, -0.16, 0.0), hL=(0.25, 0.1, 0.1), fR=(-0.36, -0.13, 0.065),
      fL=(0.3, 0.12, 0.065), mouth='frown', head=(0.08, 0, 0), eye=0.75, tremble=0.6)
O.key(139, tremble=0.0)

# amarillo provoca y luego se asusta
Y.key(95, hR=(0.45, -0.06, 0.22), mouth='smile', brow=0.2)
Y.key(98, hR=(0.3, -0.06, 0.32))
Y.key(101, hR=(0.45, -0.06, 0.22))
Y.key(104, hR=(0.3, -0.06, 0.32))
Y.key(108, **STANCE, mouth='smirk')
Y.key(114, 'o', bounce=0.0, eye=1.4, pupil=0.55, brow=-0.9, brow_h=0.5, mouth='open', mouth_amt=0.55,
      lean=-0.12, crouch=0.04, hR=(0.18, -0.13, 0.12), hL=(0.18, 0.13, 0.12), tremble=1.0, look=(0, 0))
Y.key(137, pos=(yc2[0] + 0.05, 0, 0), tremble=1.4)
Y.key(C3, tremble=0.0, eye=1.5)

# super golpe
O.key(139, 'io')
O.key(C3, 'oo', pos=(0.0, 0, 0.08), lean=0.36, crouch=0.12, hR=(0.6, 0.0, 0.3), hL=(0.05, 0.12, 0.0),
      fR=(-0.5, -0.14, 0.18), fL=(0.42, 0.12, 0.065), mouth='open', mouth_amt=1.4, eye=0.9, head=(0, 0, 0))
yst = Y.evaluate(C3)
align(O, C3, 'handR', yst['head_pos'].x - HA - 0.06)
oc3 = O.keys[-1][1]['pos']
O.key(146, 'o', pos=(oc3[0] + 0.12, 0, 0.04), hR=(0.58, 0.0, 0.42), lean=0.3)
O.key(152, 'io', pos=(oc3[0] + 0.1, 0, 0), **STANCE, mouth='frown', eye=0.85)

ycx = Y.keys[-1][1]['pos'][0]
Y.key(C3 + 0.6, 'l')
Y.key(146, 'o', pos=(ycx + 0.7, 0, 0.3), pitch=-0.5, head=(-0.5, 0.1, 0.2), hR=(0.35, -0.3, 0.3),
      hL=(0.38, 0.28, 0.25), fR=(0.45, -0.12, 0.3), fL=(0.5, 0.14, 0.45), mouth='open', mouth_amt=1.2,
      eye=0.25, brow=-0.6, lean=0.1)
Y.key(CRASH, 'l', pos=(2.6, 0, 0.35), pitch=-1.25)
align(Y, CRASH, 'head_pos', 3.22)
Y.key(154, 'i2', pos=(3.75, 0, -0.62), pitch=-1.45, head=(0, 0, 0), hR=(-0.15, -0.4, -0.05),
      hL=(-0.15, 0.4, -0.1), fR=(-0.12, -0.15, 0.12), fL=(-0.1, 0.16, 0.1), xeyes=1.0, mouth='open', mouth_amt=0.5)
Y.key(155.5, 'o', pos=(3.95, 0, -0.45))
Y.key(157.5, 'i2', pos=(4.1, 0, -0.7))
Y.key(196, pos=(4.15, 0, -0.7))

# final del naranja
O.key(163, 'io', crouch=0.03, lean=0.02, hR=(0.03, -0.15, -0.58), hL=(0.03, 0.15, -0.58), fR=(0.0, -0.12, 0.065),
      fL=(0.03, 0.12, 0.065), head=(0.0, -0.45, 0.05), brow=0.5, brow_h=0.2, mouth='smirk', look=(-0.4, 0.0), eye=0.9)
O.key(HAT_LAND - 0.5)
O.key(HAT_LAND + 1.5, 'o', eye=0.35, head=(0.12, -0.45, 0.05))
O.key(HAT_LAND + 5, 'io', eye=0.9, head=(-0.05, -0.5, 0.08), hR=(0.27, -0.24, 0.43))
O.key(HAT_LAND + 9, hR=(0.3, -0.2, 0.41), brow=0.7)
O.key(HAT_LAND + 14, 'io', hR=(0.3, -0.3, 0.05), mouth='smile')
O.key(196)

O.blinks = [12, 24, 92, 160, 188]
Y.blinks = [8, 33, 90, 106, 126]
O.jiggles = [(C2, 0.32, 'x'), (C1, 0.06, 'x'), (84, 0.12, 'z'), (HAT_LAND, 0.16, 'z'), (104, 0.08, 'z')]
Y.jiggles = [(C1, 0.10, 'x'), (C3, 0.48, 'x'), (CRASH, 0.2, 'x'), (154, 0.14, 'z'), (157.5, 0.06, 'z')]

# ---------------------------------------------------------------------------
# CAMARA
# ---------------------------------------------------------------------------
cam_data = bpy.data.cameras.new('cam')
cam = bpy.data.objects.new('cam', cam_data)
COLL.objects.link(cam)
scene.camera = cam
cam.rotation_mode = 'QUATERNION'
cam_data.sensor_fit = 'AUTO'
cam_data.sensor_width = 36
cam_data.dof.use_dof = True
cam_data.clip_start = 0.05
cam_data.clip_end = 400


def mid_x(s, wo=0.5):
    acc = 0.0
    n = 0
    for k in range(-4, 1):
        ss = max(0.0, s + k * 1.5)
        acc += wo * O.evaluate(ss)['hip'].x + (1 - wo) * Y.evaluate(ss)['hip'].x
        n += 1
    return acc / n


SHOTS = [  # (s_ini, nombre)
    (0, 'wide'), (28, 'close'), (44, 'track'), (73, 'kick'), (80, 'track2'), (104, 'power'),
    (138, 'dash'), (143, 'orbit'), (CRASH, 'crash'), (163, 'hero')]


def shot_at(s):
    cur = SHOTS[0]
    for sh in SHOTS:
        if s >= sh[0] - 1e-6:
            cur = sh
    return cur


KICK_C = None
MEGA_C = None


def camera_at(s):
    s0, name = shot_at(s)
    if name == 'wide':
        t = smooth(s / 28)
        pos = V(0, -7.6, 1.0).lerp(V(0.1, -6.3, 1.2), t)
        tgt = V(0, 0, 1.35)
        lens, fst = 30, 2.8
    elif name == 'close':
        t = smooth((s - 28) / 16)
        hp = O.evaluate(s)['head_pos']
        off = V(1.55, -1.15, 0.05).lerp(V(1.25, -0.92, 0.02), t)
        pos = hp + off
        tgt = hp + V(0.0, 0.0, -0.03)
        lens, fst = 50, 2.0
    elif name in ('track', 'track2'):
        wo = 0.5 if name == 'track' else 0.62
        mx = mid_x(s, wo)
        pos = V(mx, -5.1, 1.22)
        tgt = V(mx, 0, 1.2)
        lens, fst = 32, 2.8
    elif name == 'kick':
        t = smooth((s - 73) / 7)
        th = math.radians(lerp(-62, -40, t))
        c = KICK_C
        pos = c + V(2.1 * math.cos(th), 2.1 * math.sin(th), 0.05)
        tgt = c + V(0.25, 0, -0.15)
        lens, fst = 34, 2.2
    elif name == 'power':
        t = smooth((s - 104) / 34)
        pos = V(-0.6, -2.55, 0.42).lerp(V(-0.9, -2.05, 0.5), t)
        tgt = V(ox2 + 0.05, 0, 1.42)
        lens, fst = 28, 2.8
    elif name == 'dash':
        pos = V(-0.35, -6.1, 1.3)
        tgt = V(-0.35, 0, 1.3)
        lens, fst = 30, 4.0
    elif name == 'orbit':
        t = smooth((s - 143) / 8)
        th = math.radians(lerp(-112, -62, t))
        c = MEGA_C
        r = lerp(2.4, 3.0, t)
        pos = c + V(r * math.cos(th), r * math.sin(th), lerp(0.1, 0.25, t))
        tgt = c.lerp(Y.evaluate(s)['neck'], t * 0.7)
        lens, fst = 30, 2.8
    elif name == 'crash':
        t = smooth((s - CRASH) / 12)
        pos = V(2.0, -3.4, 1.15).lerp(V(2.45, -3.0, 0.95), t)
        tgt = Y.evaluate(s)['hip'] * 0.6 + V(3.9, 0, 0.5) * 0.4
        lens, fst = 30, 2.8
    else:  # hero
        t = smooth((s - 163) / 33)
        hp = O.evaluate(s)['head_pos']
        pos = V(oc3[0] + 1.35, -2.9, 1.45).lerp(V(oc3[0] + 1.05, -2.45, 1.45), t)
        tgt = V(hp.x, 0, hp.z - 0.3)
        lens, fst = 35, 2.0
    return pos, tgt, lens, fst, name


# temblores de camara (en cuadros de salida)
SHAKES = []  # (f0, amp, dur)


def add_shake(s, amp, dur):
    SHAKES.append((f_of(s), amp, dur))


def shake_at(f, s):
    a = 0.0
    for f0, amp, dur in SHAKES:
        if f >= f0:
            t = (f - f0) / dur
            if t < 1:
                a += amp * (1 - t) ** 2
    if 108 <= s < 139:
        a += lerp(0.002, 0.012, clamp((s - 108) / 30))
    return a


# ---------------------------------------------------------------------------
# EFECTOS
# ---------------------------------------------------------------------------
def star_mesh(n=8, r0=1.0, r1=0.38, jitter=0.0, rng=None):
    vs = [(0, 0, 0)]
    for i in range(2 * n):
        r = r0 if i % 2 == 0 else r1
        if jitter and rng and i % 2 == 0:
            r *= rng.uniform(1 - jitter, 1 + jitter)
        a = math.pi * i / n
        vs.append((r * math.cos(a), r * math.sin(a), 0))
    fs = [(0, 1 + i, 1 + (i + 1) % (2 * n)) for i in range(2 * n)]
    return vs, fs


MATVALS = []  # (socket, fn(s,f)) valores por cuadro


class Burst:
    """Estrella de impacto + anillo + luz."""
    def __init__(self, name, s0, pos, size, color=(1.0, 0.75, 0.25), dur=7.0, ring_axis=None):
        rng = random.Random(hash(name) % 1000)
        self.s0, self.pos, self.size, self.dur = s0, pos, size, dur
        m1, self.k1 = mat_emit(name + '_m1', color, 6.0)
        m2, self.k2 = mat_emit(name + '_m2', (1, 1, 0.92), 20.0)
        vs, fs = star_mesh(9, 1.0, 0.33, 0.35, rng)
        self.o1 = mesh_obj(name + '_star', vs, fs, [m1], False)
        vs, fs = star_mesh(9, 0.6, 0.22, 0.3, rng)
        self.o2 = mesh_obj(name + '_star2', vs, fs, [m2], False)
        for o in (self.o1, self.o2):
            o.visible_shadow = False
        tv, tf = torus(1.0, 0.022, 48, 6)
        mr, self.kr = mat_emit(name + '_ring', (1.0, 0.8, 0.5), 4.0)
        self.ring = mesh_obj(name + '_ring', tv, tf, [mr], True)
        self.ring.visible_shadow = False
        self.ring_axis = ring_axis
        self.light = point_light(name + '_L', (1.0, 0.75, 0.4), 0.3)
        self.light.location = pos
        MATVALS.append((self.k1, lambda s, f, me=self: 6.0 * me._fade(s)))
        MATVALS.append((self.k2, lambda s, f, me=self: 22.0 * me._fade(s)))
        MATVALS.append((self.kr, lambda s, f, me=self: 4.0 * me._fade(s)))
        MATVALS.append((self.light.data, lambda s, f, me=self: ('energy', 2500.0 * me.size * me._fade(s) ** 2)))

    def _fade(self, s):
        a = s - self.s0
        if a < 0 or a > self.dur:
            return 0.0
        return 1.0 - smooth(a / self.dur)

    def frame(self, f, s, campos):
        a = s - self.s0
        if a < 0 or a > self.dur:
            for o in (self.o1, self.o2, self.ring):
                hide(o, f)
            return
        grow = smooth(a / 0.55)
        shrink = 1 - EASE['i2'](clamp((a - 0.6) / (self.dur - 0.6)))
        sc = self.size * grow * shrink * (1 + 0.3 * a / self.dur)
        d = (campos - self.pos).normalized()
        q = Vector((0, 0, 1)).rotation_difference(d)
        q1 = q @ Quaternion((0, 0, 1), 0.25 * a)
        q2 = q @ Quaternion((0, 0, 1), -0.4 * a + 0.3)
        put(self.o1, f, self.pos + d * 0.05, q1, (sc, sc, sc))
        put(self.o2, f, self.pos + d * 0.08, q2, (sc, sc, sc))
        rr = self.size * (0.3 + 1.7 * EASE['o'](a / self.dur))
        th = 1.0 - smooth(a / self.dur)
        if self.ring_axis is None:
            qr = q
        else:
            qr = Vector((0, 0, 1)).rotation_difference(Vector(self.ring_axis))
        put(self.ring, f, self.pos, qr, (rr, rr, rr * max(th, 0.01)))


class Sparks:
    def __init__(self, name, s0, pos, n, speed, bias, color=(1.0, 0.8, 0.35), life=(8, 14), g=6.0):
        rng = random.Random(hash(name) % 1000)
        m, k = mat_emit(name + '_m', color, 18.0)
        vs, fs = ellipsoid(1, 1, 1, 8, 6)
        self.items = []
        for i in range(n):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            d = (d + Vector(bias)).normalized()
            v = d * speed * rng.uniform(0.45, 1.0)
            ob = mesh_obj('%s_%d' % (name, i), vs, fs, [m], True)
            ob.visible_shadow = False
            self.items.append((ob, v, rng.uniform(*life), rng.uniform(0.008, 0.016)))
        self.s0, self.pos, self.g = s0, Vector(pos), g

    def frame(self, f, s, campos):
        for ob, v, life, w in self.items:
            a = s - self.s0
            if a < 0 or a > life:
                hide(ob, f)
                continue
            t = a / FPS
            p = self.pos + v * t + Vector((0, 0, -0.5 * self.g * t * t))
            vel = v + Vector((0, 0, -self.g * t))
            k = 1 - a / life
            L = max(0.02, vel.length * 0.028) * k
            q = Vector((0, 0, 1)).rotation_difference(vel.normalized())
            put(ob, f, p, q, (w * k, w * k, L))


PUFF_MAT = mat_principled('puff', (0.62, 0.45, 0.36), rough=1.0, emit=(0.9, 0.55, 0.4), emit_strength=0.08)
_pv, _pf = uv_sphere(18, 12)
_rp = random.Random(5)
_ph = [(_rp.uniform(0, 6), _rp.uniform(0, 6), _rp.uniform(0, 6)) for _ in range(3)]
PUFF_V = []
for (x, y, z) in _pv:
    r = 1 + 0.13 * math.sin(3 * x + _ph[0][0]) * math.sin(3 * y + _ph[0][1]) + 0.1 * math.sin(4 * z + _ph[1][2] + 2 * x)
    PUFF_V.append((x * r, y * r, z * r))
PUFFS = []


def puff(s0, pos, vel=(0, 0, 0.4), size=0.2, life=14):
    ob = mesh_obj('puff%d' % len(PUFFS), PUFF_V, _pf, [PUFF_MAT], True)
    rng = random.Random(len(PUFFS))
    PUFFS.append((ob, s0, Vector(pos), Vector(vel), size, life,
                  Quaternion(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(), rng.uniform(0, 6))))


def puffs_frame(f, s):
    for ob, s0, p0, v, size, life, q in PUFFS:
        a = s - s0
        if a < 0 or a > life:
            hide(ob, f)
            continue
        t = a / FPS
        tau = 0.35
        p = p0 + v * tau * (1 - math.exp(-t / tau)) + Vector((0, 0, 0.15 * t))
        sc = size * smooth(a / (0.22 * life)) * (1 - smooth((a - 0.35 * life) / (0.65 * life))) * (1 + 0.6 * a / life)
        put(ob, f, p, q, (sc, sc, sc * 0.85))


class Debris:
    def __init__(self):
        self.items = []

    def add(self, ob, s0, p0, v, w, rest_z, q0=None):
        self.items.append((ob, s0, Vector(p0), Vector(v), Vector(w), rest_z, q0 or Quaternion()))

    def frame(self, f, s):
        for ob, s0, p0, v, w, rest_z, q0 in self.items:
            a = s - s0
            if a <= 0:
                put(ob, f, p0, q0, (1, 1, 1))
                continue
            t = a / FPS
            tau = 0.6
            xy = p0 + Vector((v.x, v.y, 0)) * tau * (1 - math.exp(-t / tau))
            z = p0.z + v.z * t - 4.9 * t * t
            ang = w.length * tau * (1 - math.exp(-t / tau)) * 1.5
            if z < rest_z:
                # tiempo de contacto -> se queda en el piso
                tc = (v.z + math.sqrt(max(v.z * v.z + 2 * 9.8 * (p0.z - rest_z), 0))) / 9.8
                z = rest_z + max(0.0, 0.15 * abs(math.sin((t - tc) * 9)) * math.exp(-(t - tc) * 6))
                ang = w.length * tau * (1 - math.exp(-tc / tau)) * 1.5
            q = Quaternion(w.normalized(), ang) @ q0 if w.length > 0 else q0
            put(ob, f, Vector((xy.x, xy.y, z)), q, (1, 1, 1))


DEBRIS = Debris()

# piezas de la cerca que se rompe
rngd = random.Random(21)
for yc in BREAK_YS:
    for z in (0.45, 0.85):
        for half in (-1, 1):
            yy = yc + half * 0.4
            ob = mesh_obj('rail', box_verts((0.04, 0.8, 0.1)), BOX_F, [M_WOOD], False)
            DEBRIS.add(ob, CRASH, (3.36, yy, z), (rngd.uniform(2.5, 5.5), half * rngd.uniform(1.0, 2.6), rngd.uniform(2, 4.5)),
                       (rngd.uniform(-9, 9), rngd.uniform(-9, 9), rngd.uniform(-9, 9)), 0.05)
    for i in range(7):
        ob = mesh_obj('splinter', box_verts((0.03, rngd.uniform(0.12, 0.3), 0.03)), BOX_F, [M_WOOD], False)
        p0 = (3.36, yc + rngd.uniform(-0.6, 0.6), rngd.uniform(0.35, 0.9))
        DEBRIS.items.append(None)
        DEBRIS.items.pop()
        DEBRIS.add(ob, CRASH, p0, (rngd.uniform(2, 6), rngd.uniform(-3, 3), rngd.uniform(2, 6)),
                   (rngd.uniform(-15, 15), rngd.uniform(-15, 15), rngd.uniform(-15, 15)), 0.02,
                   Quaternion(Vector((rngd.uniform(-1, 1), rngd.uniform(-1, 1), rngd.uniform(-1, 1))).normalized(), 1.0))
SPLINTER_HIDE = [it for it in DEBRIS.items if it[0].name.startswith('splinter')]

# rocas que levitan durante la carga
ROCK_MAT = mat_principled('rock', (0.2, 0.15, 0.13), rough=0.85)
ROCKS = []
rr = random.Random(9)
for i in range(11):
    vs, fs = uv_sphere(7, 5)
    sz = rr.uniform(0.035, 0.08)
    vs = [(x * sz * rr.uniform(0.75, 1.25), y * sz * rr.uniform(0.75, 1.25), z * sz * rr.uniform(0.6, 1.0)) for x, y, z in vs]
    ob = mesh_obj('rock%d' % i, vs, fs, [ROCK_MAT], False)
    ang = rr.uniform(0, 2 * PI)
    rad = rr.uniform(0.45, 1.3)
    ROCKS.append((ob, ang, rad, sz, rr.uniform(0.3, 1.3), rr.uniform(0, 6), rr.uniform(0, 8)))


def rocks_frame(f, s):
    cx = ox2
    for ob, ang, rad, sz, hmax, ph, delay in ROCKS:
        base = Vector((cx + rad * math.cos(ang), rad * math.sin(ang) * 0.8, sz * 0.6))
        u = smooth((s - 112 - delay) / 16)
        h = u * hmax + u * 0.05 * math.sin(s * 0.4 + ph)
        if s >= 139:
            t = (s - 139) / FPS
            h = max(0.0, (hmax + 0.0) - 9.8 * t * t / 2 + 1.0 * t) if hmax > 0 else 0
            base.x += 2.0 * t
        q = Quaternion((math.sin(ph), math.cos(ph), 0.3), u * (s - 112) * 0.08 + ph)
        put(ob, f, base + Vector((0, 0, h)), q)


# aura de fuego
FL_OUT, FL_K1 = mat_emit('flame_out', (1.0, 0.18, 0.01), 2.5, transparency=0.3)
FL_IN, FL_K2 = mat_emit('flame_in', (1.0, 0.55, 0.05), 3.5, transparency=0.25)
fv, ff = uv_sphere(12, 10)
FLV = []
for x, y, z in fv:
    if z > 0:
        k = (1 - z) ** 0.9
        FLV.append((x * k, y * k, z * 2.4))
    else:
        FLV.append((x, y, z * 0.8))
FLAMES = []
rf = random.Random(4)
for i in range(30):
    ob = mesh_obj('flame%d' % i, FLV, ff, [FL_IN if i % 3 == 0 else FL_OUT], True)
    ob.visible_shadow = False
    FLAMES.append((ob, rf.uniform(0, 2 * PI), rf.uniform(0.45, 0.7), rf.uniform(0, 1), rf.uniform(0.045, 0.085), rf.uniform(8, 12)))


def aura_amount(s):
    return smooth((s - 108) / 10) * (1 - smooth((s - 140) / 5))


def flames_frame(f, s):
    A = aura_amount(s)
    if A <= 0.001:
        for it in FLAMES:
            hide(it[0], f)
        return
    st = O.evaluate(s)
    c = st['hip']
    for ob, ang, rad, ph, w, per in FLAMES:
        u = ((s / per) + ph) % 1.0
        a2 = ang + u * 1.2
        p = Vector((c.x + rad * math.cos(a2) * 0.9, c.y + rad * math.sin(a2), lerp(0.05, 2.3, u)))
        sc = A * w * math.sin(PI * u) ** 0.7 * (1.0 + 0.2 * math.sin(s * 1.7 + ph * 9))
        put(ob, f, p, Quaternion((0, 1, 0), -0.25 * math.cos(a2)) @ Quaternion((1, 0, 0), 0.25 * math.sin(a2)),
            (sc, sc, sc * 2.2))


AURA_L = point_light('aura_light', (1.0, 0.5, 0.15), 0.5)

# anillo de polvo en el suelo (carga + megagolpe)
GR_M, GR_K = mat_emit('ground_ring', (1.0, 0.8, 0.55), 5.0, transparency=0.3)
tv, tf = torus(1.0, 0.06, 64, 8)
GROUND_RINGS = []
for (s0, center, size, dur) in ((112, Vector((0, 0, 0.03)), 2.2, 14), (C3, None, 4.2, 18)):
    ob = mesh_obj('gring', tv, tf, [GR_M], True)
    ob.visible_shadow = False
    GROUND_RINGS.append([ob, s0, center, size, dur])
MATVALS.append((GR_K, lambda s, f: 5.0))


def grings_frame(f, s):
    for ob, s0, c, size, dur in GROUND_RINGS:
        a = s - s0
        if a < 0 or a > dur:
            hide(ob, f)
            continue
        r = 0.2 + size * EASE['o'](a / dur)
        th = 1 - smooth(a / dur)
        put(ob, f, c, Quaternion(), (r, r, max(0.01, 0.6 * th)))


# estrellitas de mareo
DIZZY_M, _ = mat_emit('dizzy', (1.0, 0.85, 0.2), 6.0)
DIZZY = []
for i in range(3):
    vs, fs = star_mesh(5, 1.0, 0.45)
    n = len(vs)
    vs2 = [(x, y, 0.25) for x, y, z in vs] + [(x, y, -0.25) for x, y, z in vs]
    fs2 = [f_ for f_ in fs] + [tuple(reversed([i_ + n for i_ in f_])) for f_ in fs]
    for k in range(1, n):
        k2 = 1 + (k % (n - 1))
        fs2.append((k, k + n, k2 + n, k2))
    ob = mesh_obj('dizzy%d' % i, vs2, fs2, [DIZZY_M], False)
    ob.visible_shadow = False
    DIZZY.append(ob)


def dizzy_frame(f, s):
    for i, ob in enumerate(DIZZY):
        a = s - 155
        if a < 0:
            hide(ob, f)
            continue
        st = Y.evaluate(s)
        c = st['head_pos'] + Vector((0.0, 0, 0.42))
        ang = a * 0.22 + i * 2 * PI / 3
        p = c + Vector((0.36 * math.cos(ang), 0.36 * math.sin(ang), 0.05 * math.sin(ang * 2)))
        sc = 0.06 * smooth(a / 5)
        put(ob, f, p, Quaternion((0, 0, 1), ang * 1.5) @ Quaternion((1, 0, 0), PI / 2), (sc, sc, sc))


# gota de sudor
vs, fs = uv_sphere(14, 10)
SWEAT = mesh_obj('sweat', [((x * (1 - z) ** 0.6 if z > 0 else x), (y * (1 - z) ** 0.6 if z > 0 else y), z * 1.8) for x, y, z in vs], fs, [M_SWEAT], True)


def sweat_frame(f, s):
    a = s - 117
    if a < 0 or s > 143:
        hide(SWEAT, f)
        return
    st = Y.evaluate(s)
    loc = Vector((0.16, -0.27, 0.2 - 0.06 * smooth(a / 20)))  # lado derecho de la cara (hacia camara)
    M = st['Mhead'] @ Matrix.LocRotScale(loc, Quaternion((1, 0, 0), 0.3), Vector((0.03, 0.03, 0.03)) * smooth(a / 3))
    put_matrix(SWEAT, f, M)


# destello en el ojo (primer plano)
GLINT_M, _ = mat_emit('glint', (1, 1, 1), 25.0)
vs, fs = star_mesh(4, 1.0, 0.12)
GLINT = mesh_obj('glint', vs, fs, [GLINT_M], False)
GLINT.visible_shadow = False


def glint_frame(f, s, campos):
    a = s - 33
    if a < 0 or a > 9:
        hide(GLINT, f)
        return
    st = O.evaluate(s)
    eye_local = Vector((HA + 0.04, -0.115, 0.08))
    p = st['Mhead'] @ eye_local
    d = (campos - p).normalized()
    q = Vector((0, 0, 1)).rotation_difference(d) @ Quaternion((0, 0, 1), a * 0.25)
    sc = 0.05 * math.sin(PI * a / 9) ** 0.8
    put(GLINT, f, p + d * 0.03, q, (sc, sc, sc))


# --- eventos de impacto -----------------------------------------------------
o1 = O.evaluate(C1)['handR']
BURSTS = []
SPARKS = []
BURSTS.append(Burst('hit1', C1, o1 + Vector((0.08, -0.05, 0.02)), 0.32))
SPARKS.append(Sparks('sp1', C1, o1, 16, 5.0, (0.4, 0, 0.4)))
add_shake(C1, 0.035, 10)

okh = Y.evaluate(C2)['footL']
KICK_C = O.evaluate(C2)['head_pos'].copy()
BURSTS.append(Burst('hit2', C2, okh + Vector((-0.05, -0.08, 0)), 0.42, color=(1.0, 0.6, 0.2), dur=9))
SPARKS.append(Sparks('sp2', C2, okh, 20, 6.0, (-0.6, 0, 0.6), life=(12, 22), g=3.0))
add_shake(C2, 0.04, 14)

o3 = O.evaluate(C3)['handR']
MEGA_C = o3.copy()
BURSTS.append(Burst('hit3', C3, o3 + Vector((0.05, -0.1, 0.02)), 0.95, color=(1.0, 0.55, 0.12), dur=12, ring_axis=(1, 0, 0)))
SPARKS.append(Sparks('sp3', C3, o3, 34, 7.5, (0.9, 0, 0.3), color=(1.0, 0.7, 0.25), life=(14, 30), g=2.0))
GROUND_RINGS[1][2] = Vector((o3.x, 0, 0.03))
add_shake(C3, 0.09, 30)
add_shake(CRASH, 0.05, 14)
add_shake(84, 0.02, 8)
add_shake(HAT_LAND, 0.012, 8)

GROUND_RINGS[0][2] = Vector((ox2, 0, 0.03))

# polvo
rp = random.Random(33)
for s0 in (57, 58.5, 60, 61.5):
    st = Y.evaluate(s0)
    for sd in ('R', 'L'):
        fp = st['foot' + sd]
        puff(s0, (fp.x, fp.y, 0.08), (0.4, rp.uniform(-0.3, 0.3), 0.35), rp.uniform(0.09, 0.15), 14)
for s0 in (48.5, 50):
    fp = O.evaluate(s0)['footR']
    puff(s0, (fp.x, fp.y, 0.08), (-0.7, rp.uniform(-0.3, 0.3), 0.3), 0.14, 14)
for s0 in (84, 85, 86.5, 88, 90):
    st = O.evaluate(s0)
    for k in (0.0, -0.6):
        p = st['hip'] + Vector((k, rp.uniform(-0.2, 0.2), 0))
        puff(s0, (p.x, p.y, 0.1), (-0.6, rp.uniform(-0.5, 0.5), 0.4), rp.uniform(0.14, 0.24), 16)
for sd in ('R', 'L'):
    fp = O.evaluate(104)['foot' + sd]
    puff(103.5, (fp.x, fp.y, 0.06), (rp.uniform(-0.4, 0.4), rp.uniform(-0.4, 0.4), 0.2), 0.12, 12)
for i in range(10):
    s0 = 112 + i * 2.6
    a = rp.uniform(0, 2 * PI)
    p = Vector((ox2 + 0.55 * math.cos(a), 0.55 * math.sin(a), 0.07))
    puff(s0, p, (1.4 * math.cos(a), 1.4 * math.sin(a), 0.25), rp.uniform(0.12, 0.22), 16)
for i in range(5):
    puff(139 + i * 0.4, (ox2 + rp.uniform(-0.3, 0.1), rp.uniform(-0.25, 0.25), 0.08), (-1.5, rp.uniform(-0.6, 0.6), 0.5), rp.uniform(0.18, 0.28), 18)
for i in range(16):
    a = 2 * PI * i / 16 + rp.uniform(-0.15, 0.15)
    p = Vector((o3.x + 0.3 * math.cos(a), 0.3 * math.sin(a), 0.08))
    puff(C3 + 0.3, p, (4.5 * math.cos(a), 4.5 * math.sin(a), 0.3), rp.uniform(0.2, 0.36), 26)
for i in range(12):
    p = (3.35, rp.uniform(-0.9, 0.9), rp.uniform(0.15, 0.95))
    puff(CRASH + rp.uniform(0, 2), p, (rp.uniform(0.5, 2.5), rp.uniform(-1.2, 1.2), rp.uniform(0, 1.2)), rp.uniform(0.18, 0.34), 22)
for s0 in (154, 157.5):
    hp = Y.evaluate(s0)['hip']
    for k in range(4):
        puff(s0, (hp.x + rp.uniform(-0.8, 0.9), rp.uniform(-0.3, 0.3), 0.08), (rp.uniform(-0.8, 0.8), rp.uniform(-0.8, 0.8), 0.4), rp.uniform(0.14, 0.24), 16)

# ---------------------------------------------------------------------------
# sombreros (voladores)
# ---------------------------------------------------------------------------
def hat_O_matrix(s):
    st = O.evaluate(s)
    if s < C2:
        return st['Mhead'] @ O.hat_off
    if s < 100:
        M0 = O.evaluate(C2)['Mhead'] @ O.hat_off
        loc0, q0, _ = M0.decompose()
        t = (s - C2) / FPS
        p = loc0 + Vector((-1.2, -0.5, 7.0)) * t + Vector((0, 0, -2.0 * t * t))
        q = Quaternion(Vector((0.3, 1.0, 0.2)).normalized(), 16 * t) @ q0
        return Matrix.LocRotScale(p, q, None)
    if s < 156:
        return Matrix.LocRotScale(Vector((0, 0, -60)), None, Vector((0, 0, 0)))
    # cae del cielo directo a la cabeza
    u = clamp((s - 156) / (HAT_LAND - 156))
    Mh = st['Mhead'] @ O.hat_off
    loc, q, sc = Mh.decompose()
    h = 4.2 * (1 - EASE['i2'](u))
    sway = Vector((0.25 * math.sin(u * 9) * (1 - u), 0.15 * math.cos(u * 7) * (1 - u), 0))
    spin = 5 * PI * (1 - u) ** 2
    qq = q @ Quaternion((0, 0, 1), spin) @ Quaternion((1, 0, 0), 0.4 * math.sin(u * 8) * (1 - u))
    if u >= 1:
        return Mh
    return Matrix.LocRotScale(loc + Vector((0, 0, h)) + sway, qq, sc)


def hat_Y_matrix(s):
    if s < C3:
        return Y.evaluate(s)['Mhead'] @ Y.hat_off
    M0 = Y.evaluate(C3)['Mhead'] @ Y.hat_off
    loc0, q0, _ = M0.decompose()
    v = Vector((3.8, -1.6, 3.2))
    t = (s - C3) / FPS
    tc = (v.z + math.sqrt(v.z ** 2 + 2 * 9.8 * (loc0.z - 0.02))) / 9.8
    if t < tc:
        p = loc0 + v * t + Vector((0, 0, -4.9 * t * t))
        q = Quaternion(Vector((0.2, 1, 0.5)).normalized(), 13 * t) @ q0
    else:
        p = loc0 + v * tc + Vector((0, 0, -4.9 * tc * tc))
        p.z = 0.02 + 0.08 * abs(math.sin((t - tc) * 10)) * math.exp(-(t - tc) * 7)
        qa = Quaternion(Vector((0.2, 1, 0.5)).normalized(), 13 * tc) @ q0
        q = qa.slerp(Quaternion((0, 0, 1), 0.8), smooth((t - tc) / 0.25))
    return Matrix.LocRotScale(p, q, None)


# ---------------------------------------------------------------------------
# construir todas las transformaciones por cuadro
# ---------------------------------------------------------------------------
def seg_put(ch, key, f, A, B, r):
    d = B - A
    L = max(d.length, 1e-4)
    dn = d / L
    prev_d = ch.prev_d.get(key)
    if prev_d is None:
        q = Vector((0, 0, 1)).rotation_difference(dn)
    else:
        q = prev_d.rotation_difference(dn) @ ch.prev_q[key]
    ch.prev_d[key] = dn
    ch.prev_q[key] = q
    put(ch.segs[key], f, A, q, (r, r, L))


def char_frame(ch, f, s, hat_M):
    st = ch.evaluate(s)
    p = st['p']
    seg_put(ch, 'torso', f, st['hip'], st['neck'], 0.036)
    for sd in ('R', 'L'):
        seg_put(ch, 'ua' + sd, f, st['sh' + sd], st['el' + sd], 0.027)
        seg_put(ch, 'fa' + sd, f, st['el' + sd], st['hand' + sd], 0.027)
        seg_put(ch, 'th' + sd, f, st['hp' + sd], st['kn' + sd], 0.031)
        seg_put(ch, 'sh' + sd, f, st['kn' + sd], st['foot' + sd], 0.031)
        put(ch.hands[sd], f, st['hand' + sd])
        put(ch.feet[sd], f, st['foot' + sd] + st['root_rot'] @ Vector((0.03, 0, 0)), st['root_rot'])
    put(ch.joints['sh'], f, st['sc'], st['torso_rot'], (0.04, 0.09, 0.035))
    put(ch.joints['hip'], f, st['hip'], st['torso_rot'], (0.04, 0.1, 0.04))
    for sd in ('R', 'L'):
        put(ch.joints['el' + sd], f, st['el' + sd], None, (0.03, 0.03, 0.03))
        put(ch.joints['kn' + sd], f, st['kn' + sd], None, (0.034, 0.034, 0.034))
    tq = st['torso_rot']
    put(ch.scarf, f, st['neck'] - tq @ Vector((0, 0, 0.0)), tq, (1, 1, 0.8))
    put(ch.flap, f, st['neck'] + tq @ Vector((0.055, -0.0, -0.12)), tq @ Quaternion((0, 1, 0), 0.12))
    put(ch.head, f, st['head_pos'], st['head_rot'], st['head_scale'])
    # cara (local a la cabeza)
    blink = st['blink']
    eye = p['eye']
    xe = p['xeyes'] > 0.5
    for side, er, parts, brow in ch.eyes:
        ex = HA - 0.002
        put(er, f, (ex, 0.112 * side, 0.045), Quaternion((0, 0, 1), 0.13 * side),
            (1, 1 + (eye - 1) * 0.35, max(0.05, eye * blink)))
        vis = 0.0 if xe else 1.0
        put(parts['outline'], f, (-0.002, 0, 0), None, (0.008 * vis, 0.094 * vis, 0.104 * vis))
        put(parts['white'], f, (0.0, 0, 0), None, (0.012 * vis, 0.083 * vis, 0.093 * vis))
        ly, lz = p['look']
        pu = p['pupil']
        put(parts['pupil'], f, (0.011, ly * 0.035 * side * 0 + ly * 0.035, lz * 0.035), None,
            (0.006 * vis, 0.034 * pu * vis, 0.04 * pu * vis))
        put(parts['hi'], f, (0.017, ly * 0.035 + 0.012 * pu, lz * 0.035 + 0.016 * pu), None,
            (0.003 * vis, 0.011 * pu * vis, 0.011 * pu * vis))
        xs = 1.0 if xe else 0.0
        put(parts['x1'], f, (0.004, 0, 0), Quaternion((1, 0, 0), 0.75), (0.008 * xs, 0.08 * xs, 0.014 * xs))
        put(parts['x2'], f, (0.004, 0, 0), Quaternion((1, 0, 0), -0.75), (0.008 * xs, 0.08 * xs, 0.014 * xs))
        br = p['brow']
        put(brow, f, (HA + 0.0, 0.112 * side, 0.175 + p['brow_h'] * 0.035 - abs(br) * 0.012 + (0.02 if xe else 0)),
            Quaternion((0, 0, 1), 0.13 * side) @ Quaternion((1, 0, 0), side * br * 0.42),
            (0.008, 0.068, 0.0135))
    for mname, mob in ch.mouths.items():
        on = (p['mouth'] == mname)
        if mname == 'open':
            amt = p['mouth_amt']
            sc = (1, 0.8 + 0.25 * amt, amt) if on else ZERO3
            put(mob, f, (HA - 0.004, 0, -0.12 - 0.012 * amt), None, sc)
        else:
            put(mob, f, (HA - 0.002, 0, -0.115), None, (1, 1, 1) if on else ZERO3)
    put_matrix(ch.hat, f, hat_M)
    return st


POST = {'frames': []}


def project(campos, camq, lens, pt):
    pc = camq.inverted() @ (Vector(pt) - campos)
    if pc.z >= -1e-4:
        return None
    th_v = 18.0 / lens
    th_h = th_v * W / H
    u = 0.5 + (pc.x / -pc.z) / (2 * th_h)
    v = 0.5 - (pc.y / -pc.z) / (2 * th_v)
    return [round(u, 4), round(v, 4)]


CAMV = []
prev_shot = None
for f in range(NF):
    s = S[f]
    pos, tgt, lens, fst, name = camera_at(s)
    d = (tgt - pos)
    q = d.to_track_quat('-Z', 'Y')
    sh = shake_at(f, s)
    if sh > 0:
        e = Euler((noise1(f * 1.9, 1) * sh, noise1(f * 2.3, 2) * sh, noise1(f * 1.7, 3) * sh * 0.6), 'XYZ')
        q = q @ e.to_quaternion()
    put(cam, f, pos, q)
    focus = d.length
    cut = (name != prev_shot)
    prev_shot = name
    CAMV.append(dict(lens=lens, fstop=fst, focus=focus, cut=cut, shot=name))
    hO = hat_O_matrix(s)
    hY = hat_Y_matrix(s)
    sto = char_frame(O, f, s, hO)
    sty = char_frame(Y, f, s, hY)
    for b in BURSTS:
        b.frame(f, s, pos)
    for sp in SPARKS:
        sp.frame(f, s, pos)
    puffs_frame(f, s)
    DEBRIS.frame(f, s)
    for it in SPLINTER_HIDE:
        if s < CRASH:
            hide(it[0], f)
    rocks_frame(f, s)
    flames_frame(f, s)
    grings_frame(f, s)
    dizzy_frame(f, s)
    sweat_frame(f, s)
    glint_frame(f, s, pos)
    for i, m in enumerate(MOTES):
        t = f / FPS
        put(m, f, (0.25 * t * (1 + i * 0.3) + 0.05 * math.sin(t * 1.3 + i), 0.1 * math.sin(t * 0.7 + i * 2), 0.06 * math.sin(t * 0.9 + i)))
    AURA_A = aura_amount(s)
    CAMV[-1]['aura'] = AURA_A
    CAMV[-1]['aura_pos'] = tuple(sto['neck'])
    pts = {
        'O_head': project(pos, q, lens, sto['head_pos']),
        'Y_head': project(pos, q, lens, sty['head_pos']),
        'O_hand': project(pos, q, lens, sto['handR']),
        'O_hip': project(pos, q, lens, sto['hip']),
        'Y_hip': project(pos, q, lens, sty['hip']),
        'hit1': project(pos, q, lens, BURSTS[0].pos),
        'hit2': project(pos, q, lens, BURSTS[1].pos),
        'hit3': project(pos, q, lens, BURSTS[2].pos),
    }
    POST['frames'].append(dict(f=f, s=round(s, 3), shot=name, cut=cut, pts=pts))

POST['events'] = dict(C1=C1, C2=C2, C3=C3, CRASH=CRASH, HAT_LAND=HAT_LAND,
                      f_C1=f_of(C1), f_C2=f_of(C2), f_C3=f_of(C3), f_CRASH=f_of(CRASH),
                      f_HAT=f_of(HAT_LAND))

# ---------------------------------------------------------------------------
# keyframes (solo donde cambia)
# ---------------------------------------------------------------------------
def same(a, b, eps=1e-6):
    for x, y in zip(a, b):
        for u, v in zip(x, y):
            if abs(u - v) > eps:
                return False
    return True


nkeys = 0
for ob, lst in ANIM.items():
    # rellenar huecos con el ultimo valor conocido
    last = None
    for i in range(NF):
        if lst[i] is None:
            lst[i] = last
        last = lst[i]
    first = next(x for x in lst if x is not None)
    for i in range(NF):
        if lst[i] is None:
            lst[i] = first
    # continuidad de cuaterniones
    for i in range(1, NF):
        l, q, sc = lst[i]
        pq = lst[i - 1][1]
        if sum(a * b for a, b in zip(q, pq)) < 0:
            lst[i] = (l, tuple(-c for c in q), sc)
    ob.rotation_mode = 'QUATERNION'
    static = all(same(lst[i], lst[0]) for i in range(1, NF))
    for i in range(NF):
        if static and i > 0:
            break
        if 0 < i < NF - 1 and same(lst[i], lst[i - 1]) and same(lst[i], lst[i + 1]):
            continue
        l, q, sc = lst[i]
        ob.location = l
        ob.rotation_quaternion = q
        ob.scale = sc
        if not static:
            ob.keyframe_insert('location', frame=i)
            ob.keyframe_insert('rotation_quaternion', frame=i)
            ob.keyframe_insert('scale', frame=i)
            nkeys += 1
print('keyframes:', nkeys, 'objetos animados:', len(ANIM))

# ---------------------------------------------------------------------------
# render
# ---------------------------------------------------------------------------
scene.frame_start = 0
scene.frame_end = NF - 1
scene.render.fps = FPS
scene.render.engine = 'CYCLES'
scene.cycles.device = 'CPU'
scene.cycles.samples = args.samples
scene.cycles.use_adaptive_sampling = True
scene.cycles.adaptive_threshold = 0.02
scene.cycles.use_denoising = True
try:
    scene.cycles.denoiser = 'OPENIMAGEDENOISE'
except Exception:
    pass
scene.cycles.max_bounces = 6
scene.cycles.diffuse_bounces = 2
scene.cycles.glossy_bounces = 3
scene.cycles.transmission_bounces = 4
scene.cycles.transparent_max_bounces = 10
scene.cycles.volume_bounces = 0
scene.cycles.blur_glossy = 1.0
scene.cycles.caustics_reflective = False
scene.cycles.caustics_refractive = False
scene.render.use_persistent_data = True
scene.render.resolution_x = int(round(W * args.res / 2) * 2)
scene.render.resolution_y = int(round(H * args.res / 2) * 2)
scene.render.resolution_percentage = 100
scene.render.motion_blur_shutter = 0.5
scene.render.image_settings.file_format = 'PNG'
scene.render.image_settings.color_depth = '8'
try:
    scene.view_settings.view_transform = args.view
    try:
        scene.view_settings.look = args.look
    except Exception as e:
        print('WARN look', e)
except Exception as e:
    print('WARN colour', e)
scene.view_settings.exposure = args.exposure

if args.save_blend:
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save_blend))

os.makedirs(args.out, exist_ok=True)
for i, cv in enumerate(CAMV):
    POST['frames'][i]['lens'] = cv['lens']
with open(os.path.join(args.out, 'post.json'), 'w') as fh:
    json.dump(POST, fh)

if args.no_render:
    sys.exit(0)

if args.frames == 'all':
    frames = list(range(NF))
elif '-' in args.frames:
    a, b = args.frames.split('-')
    frames = list(range(int(a), int(b) + 1))
else:
    frames = [int(x) for x in args.frames.split(',')]

import time
for f in frames:
    path = os.path.join(os.path.abspath(args.out), '%04d.png' % f)
    if args.skip_existing and os.path.exists(path):
        continue
    t0 = time.time()
    scene.frame_set(f)
    s = S[f]
    cv = CAMV[f]
    cam_data.lens = cv['lens']
    cam_data.dof.aperture_fstop = cv['fstop']
    cam_data.dof.focus_distance = cv['focus']
    nxt_cut = f + 1 < NF and CAMV[f + 1]['cut']
    scene.render.use_motion_blur = not (cv['cut'] or nxt_cut)
    for sock, fn in MATVALS:
        v = fn(s, f)
        if isinstance(v, tuple):
            setattr(sock, v[0], v[1])
        else:
            sock.default_value = v
    A = cv['aura']
    FL_K1.default_value = 2.5 * (0.8 + 0.2 * math.sin(f * 1.3))
    FL_K2.default_value = 3.5
    AURA_L.location = cv['aura_pos']
    AURA_L.data.energy = 260.0 * A * (0.85 + 0.15 * math.sin(f * 2.1))
    glow = A
    O.m_pupil.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 16.0 * glow
    O.m_hand.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 0.12 + 2.5 * glow
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print('frame %d listo (%.1fs) s=%.2f shot=%s' % (f, time.time() - t0, s, cv['shot']), flush=True)
