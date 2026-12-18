"""
gomi.py - Motor de animacion de las gomitas 3D (v2).

Novedades frente al episodio 1:
  * Interpolacion PCHIP por canal (las poses fluyen a traves de las keys sin
    frenarse en cada una, sin rebasar).
  * Movimiento secundario simulado: la cabeza de gomita va con resorte
    (se estira y rebota), bufandas y colas de bandana con fisica de cadena.
  * "Smear" estilo anime: las manos se estiran en la direccion del golpe.
  * Teletransporte (param vis), auras, rayos, crateres, rocas que se rompen.

Un episodio importa este modulo, construye su escenario, define personajes,
keys y camara, y llama a run().
"""
import json, math, os, random, sys, time
import bpy
from mathutils import Vector, Matrix, Quaternion, Euler

FPS = 30
W, H = 1080, 1920
PI = math.pi


# =============================================================================
# utilidades
# =============================================================================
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


class Timeline:
    """Cuadros de salida -> tiempo de historia (camara lenta / congelados)."""
    def __init__(self, segs):
        self.S = []
        for a, b, n in segs:
            for k in range(n):
                self.S.append(a + (b - a) * k / n)
        self.NF = len(self.S)

    def f_of(self, s):
        for i, v in enumerate(self.S):
            if v >= s - 1e-6:
                return i
        return self.NF - 1


# PCHIP (Fritsch-Carlson) -----------------------------------------------------
def pchip_slopes(ts, vs):
    n = len(ts)
    m = [0.0] * n
    if n < 2:
        return m
    h = [ts[i + 1] - ts[i] for i in range(n - 1)]
    d = [(vs[i + 1] - vs[i]) / h[i] if h[i] > 1e-9 else 0.0 for i in range(n - 1)]
    for i in range(1, n - 1):
        if d[i - 1] * d[i] <= 0:
            m[i] = 0.0
        else:
            w1 = 2 * h[i] + h[i - 1]
            w2 = h[i] + 2 * h[i - 1]
            m[i] = (w1 + w2) / (w1 / d[i - 1] + w2 / d[i])
    return m


def hermite(t0, t1, v0, v1, m0, m1, t):
    h = t1 - t0
    u = (t - t0) / h
    u2, u3 = u * u, u * u * u
    return ((2 * u3 - 3 * u2 + 1) * v0 + (u3 - 2 * u2 + u) * h * m0 +
            (-2 * u3 + 3 * u2) * v1 + (u3 - u2) * h * m1)


# =============================================================================
# escena / materiales
# =============================================================================
COLL = None
scene = None
ANIM = {}
MATVALS = []          # (callable(s, f)) que ajustan materiales/luces por cuadro
CURVE_ANIM = {}       # curve_obj -> list[NF] de listas de puntos


def init_scene():
    global COLL, scene
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    COLL = scene.collection
    try:
        bpy.context.preferences.edit.keyframe_new_interpolation_type = 'LINEAR'
    except Exception as e:
        print('WARN interp', e)
    return scene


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


def principled_node(m):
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
    b = principled_node(m)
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


def emission_socket(m):
    return principled_node(m).inputs['Emission Strength']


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


HAZE = dict(color=(0.95, 0.5, 0.52), dist=60.0, strength=0.75)


def mat_env(name, color, rough=0.85, color2=None, noise_scale=8.0, bump=0.0,
            haze=0.92, emit=None, emit_strength=0.0, coat=0.0, coord='Object',
            height_ramp=None):
    """Material de escenario con neblina por distancia.
    height_ramp=(pos, color) mezcla hacia color por encima de la altura
    normalizada (coordenadas Generated z), p. ej. nieve en picos."""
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
    tc = nt.nodes.new('ShaderNodeTexCoord')
    col_out = None
    if color2 is not None or bump > 0:
        nz = nt.nodes.new('ShaderNodeTexNoise')
        nz.inputs['Scale'].default_value = noise_scale
        nz.inputs['Detail'].default_value = 8.0
        nt.links.new(tc.outputs[coord], nz.inputs['Vector'])
        if color2 is not None:
            cr = nt.nodes.new('ShaderNodeValToRGB')
            cr.color_ramp.elements[0].position = 0.3
            cr.color_ramp.elements[0].color = c4(color)
            cr.color_ramp.elements[1].position = 0.7
            cr.color_ramp.elements[1].color = c4(color2)
            nt.links.new(nz.outputs['Fac'], cr.inputs['Fac'])
            col_out = cr.outputs['Color']
        if bump > 0:
            bp = nt.nodes.new('ShaderNodeBump')
            bp.inputs['Strength'].default_value = bump
            nz2 = nt.nodes.new('ShaderNodeTexNoise')
            nz2.inputs['Scale'].default_value = noise_scale * 6
            nz2.inputs['Detail'].default_value = 4.0
            nt.links.new(tc.outputs[coord], nz2.inputs['Vector'])
            nt.links.new(nz2.outputs['Fac'], bp.inputs['Height'])
            nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
    if height_ramp is not None:
        pos, hcol = height_ramp
        sep = nt.nodes.new('ShaderNodeSeparateXYZ')
        nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        mr = nt.nodes.new('ShaderNodeMapRange')
        mr.inputs['From Min'].default_value = pos
        mr.inputs['From Max'].default_value = pos + 0.05
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'
        nt.links.new(mr.outputs['Result'], mix.inputs[0])
        if col_out is not None:
            nt.links.new(col_out, mix.inputs[6])
        else:
            mix.inputs[6].default_value = c4(color)
        mix.inputs[7].default_value = c4(hcol)
        col_out = mix.outputs[2]
    if col_out is not None:
        nt.links.new(col_out, b.inputs['Base Color'])
    shader_out = b.outputs[0]
    if haze > 0:
        cd = nt.nodes.new('ShaderNodeCameraData')
        m1 = nt.nodes.new('ShaderNodeMath'); m1.operation = 'MULTIPLY'
        m1.inputs[1].default_value = -1.0 / HAZE['dist']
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
        he.inputs['Color'].default_value = c4(HAZE['color'])
        he.inputs['Strength'].default_value = HAZE['strength']
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(m4.outputs[0], mx.inputs[0])
        nt.links.new(shader_out, mx.inputs[1])
        nt.links.new(he.outputs[0], mx.inputs[2])
        shader_out = mx.outputs[0]
    nt.links.new(shader_out, o.inputs['Surface'])
    m.diffuse_color = c4(color)
    return m


def sky_world(stops, sun_dir=(0, 1, 0.05), sun_col=(1, 0.6, 0.3), sun_pow=18.0, strength=1.0,
              zmin=-0.05, zmax=0.75):
    w = bpy.data.worlds.new('sky')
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
    mr.inputs['From Min'].default_value = zmin
    mr.inputs['From Max'].default_value = zmax
    nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
    cr = nt.nodes.new('ShaderNodeValToRGB')
    ramp = cr.color_ramp
    ramp.elements[0].position = stops[0][0]
    ramp.elements[0].color = c4(stops[0][1])
    ramp.elements[1].position = stops[-1][0]
    ramp.elements[1].color = c4(stops[-1][1])
    for p, c in stops[1:-1]:
        e = ramp.elements.new(p)
        e.color = c4(c)
    nt.links.new(mr.outputs['Result'], cr.inputs['Fac'])
    dot = nt.nodes.new('ShaderNodeVectorMath'); dot.operation = 'DOT_PRODUCT'
    dot.inputs[1].default_value = tuple(Vector(sun_dir).normalized())
    nt.links.new(tc.outputs['Generated'], dot.inputs[0])
    mx0 = nt.nodes.new('ShaderNodeMath'); mx0.operation = 'MAXIMUM'
    mx0.inputs[1].default_value = 0.0
    nt.links.new(dot.outputs['Value'], mx0.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'
    pw.inputs[1].default_value = sun_pow
    nt.links.new(mx0.outputs[0], pw.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.blend_type = 'ADD'
    nt.links.new(pw.outputs[0], mix.inputs[0])
    nt.links.new(cr.outputs['Color'], mix.inputs[6])
    mix.inputs[7].default_value = c4(sun_col)
    nt.links.new(mix.outputs[2], bg.inputs['Color'])
    bg.inputs['Strength'].default_value = strength
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    return w


def sun_light(name, rot, energy, color, angle=2.0):
    ld = bpy.data.lights.new(name, 'SUN')
    ld.energy = energy
    ld.color = color
    ld.angle = math.radians(angle)
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    ob.rotation_euler = rot
    return ob


def area_light(name, loc, rot, energy, color, size=6):
    ld = bpy.data.lights.new(name, 'AREA')
    ld.energy = energy
    ld.size = size
    ld.color = color
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    ob.location = loc
    ob.rotation_euler = rot
    return ob


def point_light(name, color, radius=0.2):
    ld = bpy.data.lights.new(name, 'POINT')
    ld.energy = 0.0
    ld.color = color
    ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld)
    COLL.objects.link(ob)
    return ob


# =============================================================================
# geometria
# =============================================================================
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


def no_shadow(ob):
    ob.visible_shadow = False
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


class MB:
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


def fbm3(p, seeds, octaves=4):
    """ruido fractal barato basado en senos (determinista)."""
    v, amp, fr = 0.0, 1.0, 1.0
    for o in range(octaves):
        a, b, c, ph = seeds[o]
        v += amp * math.sin(fr * (a * p[0] + b * p[1] + c * p[2]) + ph) * \
            math.sin(fr * (b * p[0] - c * p[1] + a * p[2]) + ph * 1.7)
        amp *= 0.5
        fr *= 2.1
    return v


def rock_mesh(rng, seg=28, rings=18, rough=0.22, flat_bottom=True):
    seeds = [(rng.uniform(1.5, 3), rng.uniform(1.5, 3), rng.uniform(1.5, 3), rng.uniform(0, 6)) for _ in range(5)]
    vs, fs = uv_sphere(seg, rings)
    out = []
    # caras planas grandes (facetas) para aspecto de roca
    planes = [(Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 0.6))).normalized(), rng.uniform(0.72, 0.9)) for _ in range(7)]
    for x, y, z in vs:
        p = Vector((x, y, z))
        r = 1.0 + rough * fbm3(p, seeds)
        q = p * r
        for n, dd in planes:
            k = q.dot(n)
            if k > dd:
                q -= n * (k - dd)
        if flat_bottom and q.z < -0.35:
            q.z = -0.35 + (q.z + 0.35) * 0.15
        out.append(tuple(q))
    return out, fs


def add_hull(ob, t, mat):
    me = ob.data
    vs = [tuple(v.co + v.normal * t) for v in me.vertices]
    fs = [tuple(reversed(p.vertices[:])) for p in me.polygons]
    h = mesh_obj(ob.name + '_hull', vs, fs, [mat], parent=ob)
    for attr in ('visible_shadow', 'visible_diffuse', 'visible_glossy',
                 'visible_transmission', 'visible_volume_scatter'):
        setattr(h, attr, False)
    return h


def curve_obj(name, pts, bevel, mat, parent=None, kind='POLY', bevel_obj=None):
    cu = bpy.data.curves.new(name, 'CURVE')
    cu.dimensions = '3D'
    if bevel_obj is not None:
        cu.bevel_mode = 'OBJECT'
        cu.bevel_object = bevel_obj
        cu.use_fill_caps = True
    else:
        cu.bevel_depth = bevel
        cu.bevel_resolution = 3
        cu.use_fill_caps = True
    sp = cu.splines.new(kind)
    sp.points.add(len(pts) - 1)
    for p, q in zip(sp.points, pts):
        p.co = (q[0], q[1], q[2], 1.0)
    if kind == 'NURBS':
        sp.use_endpoint_u = True
        sp.order_u = 3
        sp.resolution_u = 6
    cu.materials.append(mat)
    ob = bpy.data.objects.new(name, cu)
    COLL.objects.link(ob)
    ob.rotation_mode = 'QUATERNION'
    if parent is not None:
        ob.parent = parent
    return ob


def ribbon_profile(name, width, thick):
    cu = bpy.data.curves.new(name, 'CURVE')
    sp = cu.splines.new('POLY')
    sp.points.add(3)
    for p, c in zip(sp.points, [(-width / 2, -thick / 2), (width / 2, -thick / 2), (width / 2, thick / 2), (-width / 2, thick / 2)]):
        p.co = (c[0], c[1], 0, 1)
    sp.use_cyclic_u = True
    ob = bpy.data.objects.new(name, cu)
    COLL.objects.link(ob)
    ob.hide_render = True
    ob.location = (0, 0, -100)
    return ob


# =============================================================================
# registro de animacion
# =============================================================================
NF = 0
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


def put_curve(ob, f, pts):
    lst = CURVE_ANIM.setdefault(ob, [None] * NF)
    lst[f] = [tuple(p) for p in pts]


def _same(a, b, eps=1e-6):
    for x, y in zip(a, b):
        for u, v in zip(x, y):
            if abs(u - v) > eps:
                return False
    return True


def bake_keys():
    nkeys = 0
    for ob, lst in ANIM.items():
        last = None
        for i in range(NF):
            if lst[i] is None:
                lst[i] = last
            last = lst[i]
        first = next(x for x in lst if x is not None)
        for i in range(NF):
            if lst[i] is None:
                lst[i] = first
        for i in range(1, NF):
            l, q, sc = lst[i]
            pq = lst[i - 1][1]
            if sum(a * b for a, b in zip(q, pq)) < 0:
                lst[i] = (l, tuple(-c for c in q), sc)
        ob.rotation_mode = 'QUATERNION'
        static = all(_same(lst[i], lst[0]) for i in range(1, NF))
        for i in range(NF):
            if static and i > 0:
                break
            if 0 < i < NF - 1 and _same(lst[i], lst[i - 1]) and _same(lst[i], lst[i + 1]):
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
    for ob, lst in CURVE_ANIM.items():
        sp = ob.data.splines[0]
        for i in range(NF):
            pts = lst[i] or lst[i - 1]
            lst[i] = pts
            for p, q in zip(sp.points, pts):
                p.co = (q[0], q[1], q[2], 1.0)
                p.keyframe_insert('co', frame=i)
        nkeys += NF
    print('keyframes:', nkeys, 'objetos:', len(ANIM), 'curvas:', len(CURVE_ANIM))


# =============================================================================
# PERSONAJE
# =============================================================================
HA, HB, HC, HE = 0.26, 0.31, 0.30, 0.6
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
               bounce=0.0, tremble=0.0, xeyes=0.0, vis=1.0, glow=0.0, fist=0.0)

STANCE = dict(crouch=0.12, lean=0.12, hR=(0.2, -0.1, 0.03), hL=(0.3, 0.07, 0.1),
              fR=(-0.23, -0.14, 0.065), fL=(0.24, 0.12, 0.065))

_M = {}


def common_mats():
    if _M:
        return _M
    _M['outline'] = mat_outline()
    _M['black'] = mat_principled('stick_black', (0.012, 0.010, 0.012), rough=0.32, coat=0.4)
    _M['eye_white'] = mat_principled('eye_white', (0.95, 0.95, 0.95), rough=0.35, emit=(1, 1, 1), emit_strength=0.35)
    _M['ink'] = mat_principled('ink', (0.008, 0.006, 0.006), rough=0.25, coat=0.5)
    _M['hilite'], _ = mat_emit('eye_hilite', (1, 1, 1), 3.0)
    _M['mouth_in'] = mat_principled('mouth_in', (0.25, 0.02, 0.03), rough=0.4)
    _M['teeth'] = mat_principled('teeth', (0.95, 0.95, 0.92), rough=0.3, emit=(1, 1, 1), emit_strength=0.2)
    return _M


def gummy(name, color, emit=0.3):
    return mat_principled(name, color, rough=0.14, coat=0.9, coat_rough=0.02,
                          sss=0.35, sss_rad=(1.0, 0.4, 0.15), sss_scale=0.1,
                          emit=color, emit_strength=emit, spec=0.6)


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


def head_section(z):
    """semiejes de la seccion de la cabeza a la altura z (local)."""
    R = max(1e-4, 1 - abs(z / HC) ** (2 / HE))
    k = R ** (HE / 2)
    return HA * k, HB * k


class Chain:
    """Cadena con fisica (bufanda / colas de bandana), dibujada como cinta."""
    def __init__(self, name, n, seglen, anchor_fn, mat, width, thick=0.012, taper=0.6,
                 gravity=6.0, flutter=1.0, stiff=0.18):
        self.name, self.n, self.L = name, n, seglen
        self.anchor_fn = anchor_fn
        self.g = gravity
        self.flutter = flutter
        self.stiff = stiff
        prof = ribbon_profile(name + '_prof', width, thick)
        pts = [(0, 0, -i * seglen) for i in range(n)]
        self.ob = curve_obj(name, pts, 0, mat, kind='NURBS', bevel_obj=prof)
        sp = self.ob.data.splines[0]
        for i, p in enumerate(sp.points):
            p.radius = 1.0 - taper * (i / (n - 1)) ** 1.3
        self.ob.data.twist_mode = 'MINIMUM'
        self.hist = []   # lista de (s, [Vector])
        self.p = None


class Char:
    def __init__(self, name, color, emit=0.3, eye_glow=(1.0, 0.55, 0.1)):
        M = common_mats()
        self.name = name
        self.color = color
        self.keys = []
        self.jiggles = []
        self.blinks = []
        self.chains = []
        self.extras = []        # callables(ch, f, s, st)
        self.m_head = gummy(name + '_gummy', color, emit)
        self.m_hand = gummy(name + '_hand', color, emit)
        self.m_pupil = mat_principled(name + '_pupil', (0.006, 0.005, 0.005), rough=0.2, coat=0.6,
                                      emit=eye_glow, emit_strength=0.0)
        self.prev_q, self.prev_d = {}, {}
        self._cache = None
        self.dyn = None
        self.hat = None
        self.hat_fn = None
        self._build(M)

    # --- construccion -----------------------------------------------------
    def _build(self, M):
        n = self.name
        vs, fs = superellipsoid(HA, HB, HC, HE)
        self.head = mesh_obj(n + '_head', vs, fs, [self.m_head])
        add_hull(self.head, 0.013, M['outline'])
        self.eyes = []
        for side in (1, -1):
            er = empty(n + '_eye%d' % side, self.head)
            parts = {}
            vs, fs = ellipsoid(1, 1, 1, 24, 14)
            parts['outline'] = mesh_obj(n + '_eyeout', vs, fs, [M['ink']], parent=er)
            parts['white'] = mesh_obj(n + '_eyewhite', vs, fs, [M['eye_white']], parent=er)
            parts['pupil'] = mesh_obj(n + '_pupil', vs, fs, [self.m_pupil], parent=er)
            parts['hi'] = no_shadow(mesh_obj(n + '_hi', vs, fs, [M['hilite']], parent=er))
            parts['x1'] = mesh_obj(n + '_x1', vs, fs, [M['ink']], parent=er)
            parts['x2'] = mesh_obj(n + '_x2', vs, fs, [M['ink']], parent=er)
            brow = mesh_obj(n + '_brow', vs, fs, [M['ink']], parent=self.head)
            self.eyes.append((side, er, parts, brow))
        self.mouths = {}

        def arc(fn):
            return [(0.0, y, fn(y)) for y in [(-0.07 + 0.14 * k / 10) for k in range(11)]]
        self.mouths['smile'] = curve_obj(n + '_smile', arc(lambda y: 4.6 * y * y), 0.0075, M['ink'], self.head)
        self.mouths['frown'] = curve_obj(n + '_frown', arc(lambda y: -4.0 * y * y + 0.012), 0.0075, M['ink'], self.head)
        self.mouths['smirk'] = curve_obj(n + '_smirk', arc(lambda y: 4.0 * y * y - 0.16 * y), 0.0075, M['ink'], self.head)
        vs, fs = ellipsoid(1, 1, 1, 24, 14)
        mo = empty(n + '_open', self.head)
        mesh_obj(n + '_open_in', [(x * 0.006, y * 0.045, z * 0.05) for x, y, z in vs], fs, [M['mouth_in']], parent=mo)
        mesh_obj(n + '_open_out', [(x * 0.004 - 0.004, y * 0.055, z * 0.06) for x, y, z in vs], fs, [M['ink']], parent=mo)
        self.mouths['open'] = mo
        gr = empty(n + '_grit', self.head)
        mesh_obj(n + '_grit_t', [(x * 0.006, y * 0.075, z * 0.028) for x, y, z in vs], fs, [M['teeth']], parent=gr)
        mesh_obj(n + '_grit_o', [(x * 0.004 - 0.004, y * 0.086, z * 0.038) for x, y, z in vs], fs, [M['ink']], parent=gr)
        mesh_obj(n + '_grit_l', box_verts((0.004, 0.13, 0.005), (0.006, 0, 0)), BOX_F, [M['ink']], False, parent=gr)
        self.mouths['grit'] = gr
        cv, cf = cylinder(10)
        self.segs = {}
        for s in ('torso', 'uaR', 'faR', 'uaL', 'faL', 'thR', 'shR', 'thL', 'shL'):
            self.segs[s] = mesh_obj(n + '_' + s, cv, cf, [M['black']])
        sv, sf = uv_sphere(12, 8)
        self.joints = {}
        for j in ('sh', 'elR', 'elL', 'hip', 'knR', 'knL'):
            self.joints[j] = mesh_obj(n + '_j' + j, sv, sf, [M['black']])
        vs, fs = ellipsoid(1, 1, 1, 24, 14)
        self.hands = {}
        for s in ('R', 'L'):
            h = mesh_obj(n + '_hand' + s, vs, fs, [self.m_hand])
            add_hull(h, 0.11, M['outline'])
            self.hands[s] = h
        vs, fs = ellipsoid(0.125, 0.075, 0.062, 24, 14)
        self.feet = {}
        for s in ('R', 'L'):
            ft = mesh_obj(n + '_foot' + s, vs, fs, [self.m_hand])
            add_hull(ft, 0.009, M['outline'])
            self.feet[s] = ft

    # --- accesorios ----------------------------------------------------------
    def add_neck_wrap(self, mat, flap=True):
        tv, tf = torus(1.0, 0.5, 32, 10)
        ob = mesh_obj(self.name + '_wrap', [(x * 0.07, y * 0.07, z * 0.07) for x, y, z in tv], tf, [mat])
        fl = mesh_obj(self.name + '_flap', box_verts((0.03, 0.10, 0.24)), BOX_F, [mat], smooth_shade=False) if flap else None

        def fn(ch, f, s, st):
            tq = st['torso_rot']
            sc = st['vis']
            put(ob, f, st['neck'], tq, (sc, sc, 0.85 * sc))
            if fl is not None:
                put(fl, f, st['neck'] + tq @ Vector((0.055, 0, -0.12)), tq @ Quaternion((0, 1, 0), 0.12), (sc, sc, sc))
        self.extras.append(fn)

    def add_scarf(self, mat, n=14, seglen=0.1, width=0.12):
        def anchor(st):
            tq = st['torso_rot']
            return st['neck'] + tq @ Vector((-0.06, 0.0, -0.01)), tq @ Vector((-1.0, 0.0, -0.5))
        ch = Chain(self.name + '_scarf', n, seglen, anchor, mat, width, 0.014, 0.45, gravity=5.0, flutter=1.0)
        self.chains.append(ch)

    def add_headband(self, mat_band, mat_plate, z0=0.245, tails=2, tail_len=0.95):
        h0, h1 = z0 - 0.04, z0 + 0.04
        vs, fs = [], []
        nth = 64
        rows = 3
        for r in range(rows):
            z = lerp(h0, h1, r / (rows - 1))
            a, b = head_section(z)
            for j in range(nth):
                th = 2 * math.pi * j / nth
                x = a * math.copysign(abs(math.cos(th)) ** HE, math.cos(th)) * 1.035 + 0.004
                y = b * math.copysign(abs(math.sin(th)) ** HE, math.sin(th)) * 1.035
                vs.append((x, y, z))
        for r in range(rows - 1):
            for j in range(nth):
                a = r * nth + j
                b = r * nth + (j + 1) % nth
                fs.append((a, b, b + nth, a + nth))
        band = mesh_obj(self.name + '_band', vs, fs, [mat_band], parent=self.head)
        sol = band.modifiers.new('sol', 'SOLIDIFY')
        sol.thickness = 0.012
        sol.offset = 1.0
        a, b = head_section(z0)
        mesh_obj(self.name + '_plate', box_verts((0.012, 0.17, 0.068), (a * 1.035 + 0.016, 0, z0)), BOX_F,
                 [mat_plate], False, parent=self.head)
        kv, kf = ellipsoid(0.03, 0.035, 0.03, 12, 8, (-a * 1.035 - 0.015, 0, z0))
        mesh_obj(self.name + '_knot', kv, kf, [mat_band], parent=self.head)
        for k in range(tails):
            side = -1 if k == 0 else 1

            def anchor(st, side=side, a=a):
                M = st['Mhead']
                p = M @ Vector((-a * 1.035 - 0.03, 0.025 * side, z0))
                d = st['head_rot'] @ Vector((-1.0, 0.35 * side, -0.25))
                return p, d
            ch = Chain('%s_tail%d' % (self.name, k), 10, tail_len / 9, anchor, mat_band, 0.06, 0.01, 0.3,
                       gravity=7.0, flutter=1.2)
            self.chains.append(ch)

    def add_wristbands(self, mat):
        tv, tf = torus(1.0, 0.35, 24, 8)
        bands = {}
        for s in ('R', 'L'):
            bands[s] = mesh_obj(self.name + '_wb' + s, [(x * 0.045, y * 0.045, z * 0.06) for x, y, z in tv], tf, [mat])

        def fn(ch, f, s, st):
            for sd in ('R', 'L'):
                d = (st['hand' + sd] - st['el' + sd])
                if d.length < 1e-5:
                    d = Vector((0, 0, -1))
                d.normalize()
                q = Vector((0, 0, 1)).rotation_difference(d)
                v = st['vis']
                put(bands[sd], f, st['hand' + sd] - d * 0.1, q, (v, v, v))
        self.extras.append(fn)

    # --- keys ------------------------------------------------------------------
    def key(self, s, ease='p', **kw):
        # hereda el estado completo de la key anterior (evita derivas entre keys lejanas)
        base = dict(DEFAULT)
        for t, d, e in self.keys:
            if t <= s + 1e-9:
                base = dict(d)
        base.update(kw)
        self.keys.append((s, base, ease))
        self.keys.sort(key=lambda k: k[0])
        self._cache = None

    def keyp(self, s, pose, ease='p', **kw):
        d = dict(pose)
        d.update(kw)
        self.key(s, ease, **d)

    def _build_cache(self):
        chans = {}
        for s, d, e in self.keys:
            for k, v in d.items():
                chans.setdefault(k, []).append((s, v, e))
        cache = {}
        for k, lst in chans.items():
            ts = [x[0] for x in lst]
            vals = [x[1] for x in lst]
            eases = [x[2] for x in lst]
            if isinstance(vals[0], str):
                cache[k] = ('cat', ts, vals, eases, None)
                continue
            if isinstance(vals[0], (tuple, list)):
                comps = [[float(v[i]) for v in vals] for i in range(len(vals[0]))]
            else:
                comps = [[float(v) for v in vals]]
            slopes = [pchip_slopes(ts, c) for c in comps]
            cache[k] = ('num', ts, comps, eases, slopes, isinstance(vals[0], (tuple, list)))
        self._cache = cache

    def pose(self, s):
        if self._cache is None:
            self._build_cache()
        out = dict(DEFAULT)
        for k, c in self._cache.items():
            if c[0] == 'cat':
                _, ts, vals, eases, _ = c
                v = vals[0]
                for t, x in zip(ts, vals):
                    if s >= t - 1e-6:
                        v = x
                out[k] = v
                continue
            _, ts, comps, eases, slopes, is_vec = c
            res = []
            for ci, vals in enumerate(comps):
                if s <= ts[0]:
                    res.append(vals[0]); continue
                if s >= ts[-1]:
                    res.append(vals[-1]); continue
                i = 0
                while not (ts[i] <= s < ts[i + 1]):
                    i += 1
                e = eases[i + 1]
                if e == 'p':
                    res.append(hermite(ts[i], ts[i + 1], vals[i], vals[i + 1], slopes[ci][i], slopes[ci][i + 1], s))
                elif e == 'step':
                    res.append(vals[i])
                else:
                    t = EASE[e]((s - ts[i]) / (ts[i + 1] - ts[i]))
                    res.append(lerp(vals[i], vals[i + 1], t))
            out[k] = tuple(res) if is_vec else res[0]
        return out

    # --- cinematica ------------------------------------------------------------
    def kin(self, s):
        p = self.pose(s)
        st = {'p': p, 'vis': clamp(p['vis'])}
        crouch = p['crouch'] + p['bounce'] * 0.035 * (0.5 + 0.5 * math.sin(2 * math.pi * s / 11.0))
        pos = Vector(p['pos'])
        if p['tremble'] > 0:
            pos += Vector((noise1(s * 3.1, len(self.name) * 7), noise1(s * 2.7, len(self.name) * 13), 0)) * 0.012 * p['tremble']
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

        def W_(v):
            return Mroot @ v
        st['hip'] = W_(hip); st['neck'] = W_(neck); st['sc'] = W_(sc)
        for sd, sgn in (('R', -1), ('L', 1)):
            sh = sc + Rt @ Vector((0, 0.06 * sgn, 0))
            tgt = sc + Vector(p['h' + sd])
            el, hand = ik2(sh, tgt, ARM1, ARM2, Vector((-0.35, sgn * 1.0, -0.7)))
            st['sh' + sd] = W_(sh); st['el' + sd] = W_(el); st['hand' + sd] = W_(hand)
            hp_ = hip + Vector((0, 0.075 * sgn, 0))
            ft = Vector(p['f' + sd])
            kn, foot = ik2(hp_, ft, LEG1, LEG2, Vector((1.0, sgn * 0.2, 0.0)))
            st['hp' + sd] = W_(hp_); st['kn' + sd] = W_(kn); st['foot' + sd] = W_(foot)
        st['head_rot'] = (Rroot @ Rh).to_quaternion()
        st['head_pos0'] = W_(hc)
        st['torso_rot'] = (Rroot @ Rt).to_quaternion()
        st['root_rot'] = Rroot.to_quaternion()
        blink = 1.0
        for b in self.blinks:
            d = abs(s - b)
            if d < 2.5:
                blink = min(blink, 0.08 + 0.92 * (d / 2.5) ** 1.5)
        st['blink'] = blink
        return st

    def evaluate(self, s):
        """cinematica + movimiento secundario (si ya se simulo)."""
        st = self.kin(s)
        off = Vector((0, 0, 0))
        if self.dyn is not None:
            off = self.dyn.head_off(s)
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
        # estiramiento de gomita por el resorte de la cabeza
        q = st['head_rot']
        ol = q.inverted() @ off
        k = min(0.22, ol.length * 2.2)
        if ol.length > 1e-6:
            d = ol.normalized()
            sx *= 1 + k * (1.5 * d.x * d.x - 0.5)
            sy *= 1 + k * (1.5 * d.y * d.y - 0.5)
            sz *= 1 + k * (1.5 * d.z * d.z - 0.5)
        v = st['vis']
        st['head_pos'] = st['head_pos0'] + off
        st['head_scale'] = Vector((sx * v, sy * v, sz * v))
        st['Mhead'] = Matrix.LocRotScale(st['head_pos'], q, st['head_scale'])
        return st


class Dyn:
    """Resultado de la simulacion secundaria de un personaje."""
    def __init__(self, ds):
        self.ds = ds
        self.offs = []

    def head_off(self, s):
        i = s / self.ds
        i0 = int(math.floor(i))
        if i0 < 0:
            return self.offs[0].copy()
        if i0 >= len(self.offs) - 1:
            return self.offs[-1].copy()
        t = i - i0
        return self.offs[i0].lerp(self.offs[i0 + 1], t)


def simulate(chars, s_end, wind_fn, ds=0.25):
    """Integra resorte de cabeza y cadenas a lo largo del tiempo de historia."""
    dt = ds / FPS
    for ch in chars:
        dyn = Dyn(ds)
        x = Vector((0, 0, 0)); v = Vector((0, 0, 0))
        prev_n = None; prev_v = None
        w = 2 * PI * 3.2
        z = 0.32
        nsteps = int(s_end / ds) + 2
        for cn in ch.chains:
            cn.hist = []
            cn.p = None
        for k in range(nsteps):
            s = k * ds
            st = ch.kin(s)
            n = st['head_pos0']
            if prev_n is None:
                vel = Vector((0, 0, 0))
            else:
                vel = (n - prev_n) / dt
            acc = Vector((0, 0, 0)) if prev_v is None else (vel - prev_v) / dt
            if (prev_n is not None and (n - prev_n).length > 0.6) or st['vis'] < 0.5:
                acc = Vector((0, 0, 0))
            tgt = -acc * 0.0011
            if tgt.length > 0.11:
                tgt = tgt.normalized() * 0.11
            # integracion semi-implicita
            a = (tgt - x) * (w * w) - v * (2 * z * w)
            v = v + a * dt
            x = x + v * dt
            if x.length > 0.13:
                x = x.normalized() * 0.13
            dyn.offs.append(x.copy())
            prev_n, prev_v = n, vel
            # cadenas
            ch.dyn = None
            for cn in ch.chains:
                st2 = st
                st2['Mhead'] = Matrix.LocRotScale(st['head_pos0'] + x, st['head_rot'], Vector((1, 1, 1)))
                anc, back = cn.anchor_fn(st2)
                back = back.normalized()
                if cn.p is None or (anc - cn.p[0]).length > 0.8:
                    cn.p = [anc + back * cn.L * i for i in range(cn.n)]
                    cn.q = [p.copy() for p in cn.p]
                wind = wind_fn(s)
                newp = [anc.copy()]
                for i in range(1, cn.n):
                    p, q = cn.p[i], cn.q[i]
                    fl = cn.flutter * (i / cn.n)
                    flut = Vector((noise1(s * 0.9 + i * 0.7, 3 + i) * 2.5, noise1(s * 1.1 + i * 0.5, 9 + i) * 2.5,
                                   noise1(s * 1.3 + i * 0.6, 17 + i) * 3.0)) * fl
                    acc_c = Vector((0, 0, -cn.g)) + wind * (0.4 + 0.6 * i / cn.n) + flut
                    np_ = p + (p - q) * 0.975 + acc_c * dt * dt
                    newp.append(np_)
                cn.q = [p.copy() for p in cn.p]
                cn.p = newp
                for it in range(6):
                    cn.p[0] = anc.copy()
                    # rigidez: el primer tramo sale hacia atras
                    want1 = anc + back * cn.L
                    cn.p[1] = cn.p[1].lerp(want1, 0.35)
                    for i in range(1, cn.n - 1):
                        d = cn.p[i] - cn.p[i - 1]
                        want = cn.p[i] + d.normalized() * cn.L if d.length > 1e-6 else cn.p[i + 1]
                        cn.p[i + 1] = cn.p[i + 1].lerp(want, cn.stiff * 0.3)
                    for i in range(cn.n - 1):
                        a_, b_ = cn.p[i], cn.p[i + 1]
                        d = b_ - a_
                        L = d.length
                        if L < 1e-7:
                            continue
                        corr = d * ((L - cn.L) / L)
                        if i == 0:
                            cn.p[i + 1] = b_ - corr
                        else:
                            cn.p[i] = a_ + corr * 0.5
                            cn.p[i + 1] = b_ - corr * 0.5
                    for i in range(1, cn.n):
                        if cn.p[i].z < 0.015:
                            cn.p[i].z = 0.015
                cn.hist.append([p.copy() for p in cn.p])
        ch.dyn = dyn


def chain_at(cn, s, ds=0.25):
    i = s / ds
    i0 = max(0, min(len(cn.hist) - 2, int(math.floor(i))))
    t = clamp(i - i0)
    return [a.lerp(b, t) for a, b in zip(cn.hist[i0], cn.hist[i0 + 1])]


# --- dibujar un personaje en el cuadro f ---------------------------------------
def _seg_put(ch, key, f, A, B, r, vis):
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
    put(ch.segs[key], f, A, q, (r * vis, r * vis, L * (1 if vis > 0.02 else 0)))


def draw_char(ch, f, s, s_prev, campos=None):
    st = ch.evaluate(s)
    stp = ch.evaluate(s_prev) if s_prev is not None else st
    p = st['p']
    v = st['vis']
    _seg_put(ch, 'torso', f, st['hip'], st['neck'], 0.036, v)
    for sd in ('R', 'L'):
        _seg_put(ch, 'ua' + sd, f, st['sh' + sd], st['el' + sd], 0.027, v)
        _seg_put(ch, 'fa' + sd, f, st['el' + sd], st['hand' + sd], 0.027, v)
        _seg_put(ch, 'th' + sd, f, st['hp' + sd], st['kn' + sd], 0.031, v)
        _seg_put(ch, 'sh' + sd, f, st['kn' + sd], st['foot' + sd], 0.031, v)
        # mano con 'smear' en direccion de la velocidad (por cuadro de salida)
        hpos = st['hand' + sd]
        dv = hpos - stp['hand' + sd]
        r = 0.078 * (1 + 0.25 * p['fist'])
        sp = dv.length
        if sp > 0.04 and v > 0.5:
            stretch = 1 + min(1.6, (sp - 0.04) * 4.0)
            dn = dv.normalized()
            q = Vector((0, 0, 1)).rotation_difference(dn)
            put(ch.hands[sd], f, hpos - dn * (stretch - 1) * r * 0.55, q, (r * v / stretch ** 0.25, r * v / stretch ** 0.25, r * stretch * v))
        else:
            put(ch.hands[sd], f, hpos, None, (r * v, r * v, r * v))
        put(ch.feet[sd], f, st['foot' + sd] + st['root_rot'] @ Vector((0.03, 0, 0)), st['root_rot'], (v, v, v))
    put(ch.joints['sh'], f, st['sc'], st['torso_rot'], (0.04 * v, 0.09 * v, 0.035 * v))
    put(ch.joints['hip'], f, st['hip'], st['torso_rot'], (0.04 * v, 0.1 * v, 0.04 * v))
    for sd in ('R', 'L'):
        put(ch.joints['el' + sd], f, st['el' + sd], None, (0.03 * v,) * 3)
        put(ch.joints['kn' + sd], f, st['kn' + sd], None, (0.034 * v,) * 3)
    put(ch.head, f, st['head_pos'], st['head_rot'], st['head_scale'])
    blink = st['blink']
    eye = p['eye']
    xe = p['xeyes'] > 0.5
    for side, er, parts, brow in ch.eyes:
        put(er, f, (HA - 0.002, 0.112 * side, 0.045), Quaternion((0, 0, 1), 0.13 * side),
            (1, 1 + (eye - 1) * 0.35, max(0.05, eye * blink)))
        vi = 0.0 if xe else 1.0
        put(parts['outline'], f, (-0.002, 0, 0), None, (0.008 * vi, 0.094 * vi, 0.104 * vi))
        put(parts['white'], f, (0.0, 0, 0), None, (0.012 * vi, 0.083 * vi, 0.093 * vi))
        ly, lz = p['look']
        pu = p['pupil']
        put(parts['pupil'], f, (0.011, ly * 0.035, lz * 0.035), None, (0.006 * vi, 0.034 * pu * vi, 0.04 * pu * vi))
        put(parts['hi'], f, (0.017, ly * 0.035 + 0.012 * pu, lz * 0.035 + 0.016 * pu), None,
            (0.003 * vi, 0.011 * pu * vi, 0.011 * pu * vi))
        xs = 1.0 if xe else 0.0
        put(parts['x1'], f, (0.004, 0, 0), Quaternion((1, 0, 0), 0.75), (0.008 * xs, 0.08 * xs, 0.014 * xs))
        put(parts['x2'], f, (0.004, 0, 0), Quaternion((1, 0, 0), -0.75), (0.008 * xs, 0.08 * xs, 0.014 * xs))
        br = p['brow']
        put(brow, f, (HA + 0.0, 0.112 * side, 0.175 + p['brow_h'] * 0.03 - abs(br) * 0.012 + (0.02 if xe else 0)),
            Quaternion((0, 0, 1), 0.13 * side) @ Quaternion((1, 0, 0), side * br * 0.42), (0.008, 0.068, 0.0135))
    for mname, mob in ch.mouths.items():
        on = (p['mouth'] == mname)
        if mname == 'open':
            amt = p['mouth_amt']
            put(mob, f, (HA - 0.004, 0, -0.12 - 0.012 * amt), None, (1, 0.8 + 0.25 * amt, amt) if on else ZERO3)
        elif mname == 'grit':
            put(mob, f, (HA - 0.004, 0, -0.12), None, (1, 1, 1) if on else ZERO3)
        else:
            put(mob, f, (HA - 0.002, 0, -0.115), None, (1, 1, 1) if on else ZERO3)
    if ch.hat is not None and ch.hat_fn is not None:
        put_matrix(ch.hat, f, ch.hat_fn(s, st))
    for fn in ch.extras:
        fn(ch, f, s, st)
    for cn in ch.chains:
        pts = chain_at(cn, s)
        if v < 0.3:
            pts = [pts[0]] * len(pts)
        put_curve(cn.ob, f, pts)
    return st


# =============================================================================
# EFECTOS
# =============================================================================
class Burst:
    """Estrella de impacto + anillo + luz."""
    def __init__(self, name, s0, pos, size, color=(1.0, 0.75, 0.25), dur=7.0, ring_axis=None,
                 light=True, core=(1, 1, 0.92), ring_col=(1.0, 0.8, 0.5)):
        rng = random.Random(len(name) * 31 + int(s0 * 10))
        self.s0, self.pos, self.size, self.dur = s0, Vector(pos), size, dur
        m1, self.k1 = mat_emit(name + '_m1', color, 6.0)
        m2, self.k2 = mat_emit(name + '_m2', core, 20.0)
        vs, fs = star_mesh(9, 1.0, 0.33, 0.35, rng)
        self.o1 = no_shadow(mesh_obj(name + '_star', vs, fs, [m1], False))
        vs, fs = star_mesh(9, 0.6, 0.22, 0.3, rng)
        self.o2 = no_shadow(mesh_obj(name + '_star2', vs, fs, [m2], False))
        tv, tf = torus(1.0, 0.022, 48, 6)
        mr, self.kr = mat_emit(name + '_ring', ring_col, 4.0)
        self.ring = no_shadow(mesh_obj(name + '_ring', tv, tf, [mr], True))
        self.ring_axis = ring_axis
        self.light = point_light(name + '_L', color, 0.3) if light else None
        if self.light:
            self.light.location = self.pos
        MATVALS.append(lambda s, f, me=self: setattr(me.k1, 'default_value', 6.0 * me._fade(s)))
        MATVALS.append(lambda s, f, me=self: setattr(me.k2, 'default_value', 22.0 * me._fade(s)))
        MATVALS.append(lambda s, f, me=self: setattr(me.kr, 'default_value', 4.0 * me._fade(s)))
        if self.light:
            MATVALS.append(lambda s, f, me=self: setattr(me.light.data, 'energy', 2500.0 * me.size * me._fade(s) ** 2))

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
        put(self.o1, f, self.pos + d * 0.05, q @ Quaternion((0, 0, 1), 0.25 * a), (sc, sc, sc))
        put(self.o2, f, self.pos + d * 0.08, q @ Quaternion((0, 0, 1), -0.4 * a + 0.3), (sc, sc, sc))
        rr = self.size * (0.3 + 1.7 * EASE['o'](a / self.dur))
        th = 1.0 - smooth(a / self.dur)
        qr = q if self.ring_axis is None else Vector((0, 0, 1)).rotation_difference(Vector(self.ring_axis))
        put(self.ring, f, self.pos, qr, (rr, rr, rr * max(th, 0.01)))


class Sparks:
    def __init__(self, name, s0, pos, n, speed, bias, color=(1.0, 0.8, 0.35), life=(8, 14), g=6.0, width=(0.008, 0.016)):
        rng = random.Random(len(name) * 17 + int(s0 * 10))
        m, k = mat_emit(name + '_m', color, 18.0)
        vs, fs = ellipsoid(1, 1, 1, 8, 6)
        self.items = []
        for i in range(n):
            d = Vector((rng.gauss(0, 1), rng.gauss(0, 1), rng.gauss(0, 1))).normalized()
            d = (d + Vector(bias)).normalized()
            v = d * speed * rng.uniform(0.45, 1.0)
            ob = no_shadow(mesh_obj('%s_%d' % (name, i), vs, fs, [m], True))
            self.items.append((ob, v, rng.uniform(*life), rng.uniform(*width)))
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


class Puffs:
    def __init__(self, color=(0.62, 0.55, 0.5), emit=(0.9, 0.7, 0.55), emit_strength=0.08):
        self.mat = mat_principled('puff', color, rough=1.0, emit=emit, emit_strength=emit_strength)
        pv, self.pf = uv_sphere(18, 12)
        rp = random.Random(5)
        ph = [(rp.uniform(0, 6), rp.uniform(0, 6), rp.uniform(0, 6)) for _ in range(3)]
        self.pv = []
        for (x, y, z) in pv:
            r = 1 + 0.13 * math.sin(3 * x + ph[0][0]) * math.sin(3 * y + ph[0][1]) + 0.1 * math.sin(4 * z + ph[1][2] + 2 * x)
            self.pv.append((x * r, y * r, z * r))
        self.items = []

    def add(self, s0, pos, vel=(0, 0, 0.4), size=0.2, life=14):
        ob = mesh_obj('puff%d' % len(self.items), self.pv, self.pf, [self.mat], True)
        rng = random.Random(len(self.items))
        self.items.append((ob, s0, Vector(pos), Vector(vel), size, life,
                           Quaternion(Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-1, 1))).normalized(), rng.uniform(0, 6))))

    def ring(self, s0, center, n, r0, speed, size, life, rng, z=0.08):
        for i in range(n):
            a = 2 * PI * i / n + rng.uniform(-0.15, 0.15)
            p = Vector((center[0] + r0 * math.cos(a), center[1] + r0 * math.sin(a), z))
            self.add(s0 + rng.uniform(0, 0.6), p, (speed * math.cos(a), speed * math.sin(a), 0.3), size * rng.uniform(0.75, 1.25), life)

    def frame(self, f, s, campos=None):
        for ob, s0, p0, v, size, life, q in self.items:
            a = s - s0
            if a < 0 or a > life:
                hide(ob, f)
                continue
            t = a / FPS
            tau = 0.35
            p = p0 + v * tau * (1 - math.exp(-t / tau)) + Vector((0, 0, 0.15 * t))
            sc = size * smooth(a / (0.22 * life)) * (1 - smooth((a - 0.35 * life) / (0.65 * life))) * (1 + 0.6 * a / life)
            if campos is not None and (p - campos).length < sc + 0.35:
                hide(ob, f)     # no tapar la camara con una nube
                continue
            put(ob, f, p, q, (sc, sc, sc * 0.85))


class Debris:
    def __init__(self):
        self.items = []

    def add(self, ob, s0, p0, v, w, rest_z, q0=None, hide_before=False, g=9.8):
        self.items.append((ob, s0, Vector(p0), Vector(v), Vector(w), rest_z, q0 or Quaternion(), hide_before, g))

    def frame(self, f, s, campos=None):
        for ob, s0, p0, v, w, rest_z, q0, hb, g in self.items:
            a = s - s0
            if a <= 0:
                if hb:
                    hide(ob, f)
                else:
                    put(ob, f, p0, q0, (1, 1, 1))
                continue
            t = a / FPS
            tau = 0.6
            xy = p0 + Vector((v.x, v.y, 0)) * tau * (1 - math.exp(-t / tau))
            z = p0.z + v.z * t - 0.5 * g * t * t
            ang = w.length * tau * (1 - math.exp(-t / tau)) * 1.5
            if z < rest_z:
                tc = (v.z + math.sqrt(max(v.z * v.z + 2 * g * (p0.z - rest_z), 0))) / g
                z = rest_z + max(0.0, 0.15 * abs(math.sin((t - tc) * 9)) * math.exp(-(t - tc) * 6))
                ang = w.length * tau * (1 - math.exp(-tc / tau)) * 1.5
            q = Quaternion(w.normalized(), ang) @ q0 if w.length > 0 else q0
            put(ob, f, Vector((xy.x, xy.y, z)), q, (1, 1, 1))


class Aura:
    """Llamas de energia alrededor de un personaje + luz."""
    def __init__(self, name, ch, amount_fn, c_out, c_in, n=30, seed=4, strength=(2.5, 3.5)):
        self.ch, self.amount = ch, amount_fn
        mo, self.k1 = mat_emit(name + '_out', c_out, strength[0], transparency=0.3)
        mi, self.k2 = mat_emit(name + '_in', c_in, strength[1], transparency=0.25)
        fv, ff = uv_sphere(12, 10)
        FLV = []
        for x, y, z in fv:
            if z > 0:
                k = (1 - z) ** 0.9
                FLV.append((x * k, y * k, z * 2.4))
            else:
                FLV.append((x, y, z * 0.8))
        rf = random.Random(seed)
        self.items = []
        for i in range(n):
            ob = no_shadow(mesh_obj('%s%d' % (name, i), FLV, ff, [mi if i % 3 == 0 else mo], True))
            self.items.append((ob, rf.uniform(0, 2 * PI), rf.uniform(0.45, 0.7), rf.uniform(0, 1), rf.uniform(0.045, 0.085), rf.uniform(8, 12)))
        self.light = point_light(name + '_L', c_out, 0.5)
        st = strength
        MATVALS.append(lambda s, f, me=self, st=st: setattr(me.k1, 'default_value', st[0] * (0.8 + 0.2 * math.sin(f * 1.3))))

    def frame(self, f, s, campos=None):
        A = self.amount(s)
        st = self.ch.evaluate(s)
        if A <= 0.001:
            for it in self.items:
                hide(it[0], f)
            put(self.light, f, (0, 0, -50))
            MATVALS_FRAME.append((self.light.data, 'energy', 0.0, f))
            return
        c = st['hip']
        for ob, ang, rad, ph, w, per in self.items:
            u = ((s / per) + ph) % 1.0
            a2 = ang + u * 1.2
            p = Vector((c.x + rad * math.cos(a2) * 0.9, c.y + rad * math.sin(a2), c.z - 0.85 + lerp(0.05, 2.3, u)))
            sc = A * w * math.sin(PI * u) ** 0.7 * (1.0 + 0.2 * math.sin(s * 1.7 + ph * 9))
            put(ob, f, p, Quaternion((0, 1, 0), -0.25 * math.cos(a2)) @ Quaternion((1, 0, 0), 0.25 * math.sin(a2)),
                (sc, sc, sc * 2.2))
        put(self.light, f, st['neck'])
        MATVALS_FRAME.append((self.light.data, 'energy', 260.0 * A * (0.85 + 0.15 * math.sin(f * 2.1)), f))


MATVALS_FRAME = []   # (obj, attr, value, f) valores puntuales por cuadro


class Bolts:
    """Rayos electricos que parpadean alrededor de un personaje."""
    def __init__(self, name, ch, amount_fn, color=(0.6, 0.85, 1.0), n=6, seed=12):
        self.ch, self.amount = ch, amount_fn
        m, _ = mat_emit(name + '_m', color, 30.0)
        rng = random.Random(seed)
        self.items = []
        for i in range(n):
            pts = [Vector((0, 0, 0))]
            p = Vector((0, 0, 0))
            for k in range(7):
                p = p + Vector((rng.uniform(-0.12, 0.12), rng.uniform(-0.12, 0.12), 0.14))
                pts.append(p.copy())
            mb = MB()
            cv, cf = cylinder(5)
            for a, b in zip(pts[:-1], pts[1:]):
                d = b - a
                q = Vector((0, 0, 1)).rotation_difference(d.normalized())
                vs = [tuple(a + q @ Vector((x * 0.008, y * 0.008, z * d.length))) for x, y, z in cv]
                mb.add(vs, cf)
            self.items.append(no_shadow(mb.obj('%s%d' % (name, i), [m])))
        self.rng = random.Random(seed + 1)

    def frame(self, f, s, campos=None):
        A = self.amount(s)
        st = self.ch.evaluate(s)
        for i, ob in enumerate(self.items):
            r = random.Random(f * 31 + i)
            if A < 0.05 or r.random() > 0.55 * A + 0.1:
                hide(ob, f)
                continue
            c = st['hip'] + Vector((r.uniform(-0.45, 0.45), r.uniform(-0.45, 0.45), r.uniform(-0.6, 0.9)))
            q = Quaternion(Vector((r.uniform(-1, 1), r.uniform(-1, 1), r.uniform(-1, 1))).normalized(), r.uniform(0, 6))
            sc = r.uniform(0.6, 1.3)
            put(ob, f, c, q, (sc, sc, sc))


class GroundRing:
    def __init__(self, name, color=(1.0, 0.8, 0.55), strength=5.0):
        m, self.k = mat_emit(name, color, strength, transparency=0.3)
        tv, tf = torus(1.0, 0.018, 64, 8)
        self.tv, self.tf, self.m = tv, tf, m
        self.items = []

    def add(self, s0, center, size, dur, axis=None):
        ob = no_shadow(mesh_obj('gring', self.tv, self.tf, [self.m], True))
        self.items.append((ob, s0, Vector(center), size, dur, axis))

    def frame(self, f, s, campos=None):
        for ob, s0, c, size, dur, axis in self.items:
            a = s - s0
            if a < 0 or a > dur:
                hide(ob, f)
                continue
            r = 0.2 + size * EASE['o'](a / dur)
            th = 1 - smooth(a / dur)
            q = Quaternion() if axis is None else Vector((0, 0, 1)).rotation_difference(Vector(axis))
            put(ob, f, c, q, (r, r, max(0.01, 0.6 * th)))


class Glint:
    def __init__(self, name, color=(1, 1, 1), strength=25.0):
        m, _ = mat_emit(name, color, strength)
        vs, fs = star_mesh(4, 1.0, 0.12)
        self.ob = no_shadow(mesh_obj(name, vs, fs, [m], False))
        self.items = []    # (s0, dur, pos_fn, size)

    def add(self, s0, dur, pos_fn, size):
        self.items.append((s0, dur, pos_fn, size))

    def frame(self, f, s, campos):
        for s0, dur, pos_fn, size in self.items:
            a = s - s0
            if 0 <= a <= dur:
                p = pos_fn(s)
                d = (campos - p).normalized()
                q = Vector((0, 0, 1)).rotation_difference(d) @ Quaternion((0, 0, 1), a * 0.25)
                sc = size * math.sin(PI * a / dur) ** 0.8
                put(self.ob, f, p + d * 0.03, q, (sc, sc, sc))
                return
        hide(self.ob, f)


class Shockwave:
    """Esfera de energia translucida que se expande (choques de poder)."""
    def __init__(self, name, s0, pos, size, dur, color=(0.7, 0.9, 1.0)):
        # solo borde brillante (fresnel), centro transparente
        m = _new_mat(name)
        nt = m.node_tree
        for n_ in list(nt.nodes):
            nt.nodes.remove(n_)
        o = nt.nodes.new('ShaderNodeOutputMaterial')
        lw = nt.nodes.new('ShaderNodeLayerWeight')
        lw.inputs['Blend'].default_value = 0.25
        pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'
        pw.inputs[1].default_value = 2.5
        nt.links.new(lw.outputs['Facing'], pw.inputs[0])
        inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'
        inv.inputs[0].default_value = 1.0
        nt.links.new(pw.outputs[0], inv.inputs[1])
        em = nt.nodes.new('ShaderNodeEmission')
        em.inputs['Color'].default_value = c4(color)
        em.inputs['Strength'].default_value = 3.0
        tr = nt.nodes.new('ShaderNodeBsdfTransparent')
        mx = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(inv.outputs[0], mx.inputs[0])
        nt.links.new(em.outputs[0], mx.inputs[1])
        nt.links.new(tr.outputs[0], mx.inputs[2])
        nt.links.new(mx.outputs[0], o.inputs['Surface'])
        self.k = em.inputs['Strength']
        vs, fs = uv_sphere(32, 18)
        self.ob = no_shadow(mesh_obj(name, vs, fs, [m], True))
        self.s0, self.pos, self.size, self.dur = s0, Vector(pos), size, dur
        MATVALS.append(lambda s, f, me=self: setattr(me.k, 'default_value', 3.0 * (1 - smooth((s - me.s0) / me.dur))))

    def frame(self, f, s, campos=None):
        a = s - self.s0
        if a < 0 or a > self.dur:
            hide(self.ob, f)
            return
        r = self.size * EASE['o'](a / self.dur)
        put(self.ob, f, self.pos, None, (r, r, r * 0.9))


# =============================================================================
# CAMARA / RENDER
# =============================================================================
def make_camera():
    cd = bpy.data.cameras.new('cam')
    cam = bpy.data.objects.new('cam', cd)
    COLL.objects.link(cam)
    scene.camera = cam
    cam.rotation_mode = 'QUATERNION'
    cd.sensor_fit = 'AUTO'
    cd.sensor_width = 36
    cd.dof.use_dof = True
    cd.clip_start = 0.05
    cd.clip_end = 1000
    return cam


def look_quat(pos, tgt, roll=0.0):
    q = (tgt - pos).to_track_quat('-Z', 'Y')
    if roll:
        q = q @ Quaternion((0, 0, 1), roll)
    return q


def project(campos, camq, lens, pt):
    pc = camq.inverted() @ (Vector(pt) - campos)
    if pc.z >= -1e-4:
        return None
    th_v = 18.0 / lens
    th_h = th_v * W / H
    u = 0.5 + (pc.x / -pc.z) / (2 * th_h)
    v = 0.5 - (pc.y / -pc.z) / (2 * th_v)
    return [round(u, 4), round(v, 4)]


def setup_render(args):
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
    scene.cycles.transparent_max_bounces = 12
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
    scene.view_settings.view_transform = args.view
    try:
        scene.view_settings.look = args.look
    except Exception as e:
        print('WARN look', e)
    scene.view_settings.exposure = args.exposure
    scene.frame_start = 0
    scene.frame_end = NF - 1
    scene.render.fps = FPS


def std_args(exposure=-0.55):
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', default='frames')
    ap.add_argument('--res', type=float, default=0.6667)
    ap.add_argument('--samples', type=int, default=28)
    ap.add_argument('--frames', default='all')
    ap.add_argument('--save-blend', default='')
    ap.add_argument('--no-render', action='store_true')
    ap.add_argument('--skip-existing', action='store_true')
    ap.add_argument('--no-blur', action='store_true')
    ap.add_argument('--view', default='Standard')
    ap.add_argument('--look', default='None')
    ap.add_argument('--exposure', type=float, default=exposure)
    return ap.parse_args()


def render_frames(args, S, CAMV, cam, per_frame=None, skip=()):
    os.makedirs(args.out, exist_ok=True)
    if args.frames == 'all':
        frames = list(range(NF))
    elif '-' in args.frames and ',' not in args.frames:
        a, b = args.frames.split('-')
        frames = list(range(int(a), int(b) + 1))
    elif args.frames.startswith('every'):
        k = int(args.frames[5:])
        frames = list(range(0, NF, k))
    else:
        frames = [int(x) for x in args.frames.split(',')]
    frames = [f for f in frames if f not in skip]
    for f in frames:
        path = os.path.join(os.path.abspath(args.out), '%04d.png' % f)
        if args.skip_existing and os.path.exists(path):
            continue
        t0 = time.time()
        scene.frame_set(f)
        s = S[f]
        cv = CAMV[f]
        cam.data.lens = cv['lens']
        cam.data.dof.aperture_fstop = cv['fstop']
        cam.data.dof.focus_distance = cv['focus']
        nxt_cut = f + 1 < NF and CAMV[f + 1]['cut']
        scene.render.use_motion_blur = (not args.no_blur) and not (cv['cut'] or nxt_cut)
        for fn in MATVALS:
            fn(s, f)
        for ob, attr, val, ff in MATVALS_FRAME:
            if ff == f:
                setattr(ob, attr, val)
        if per_frame:
            per_frame(f, s)
        scene.render.filepath = path
        bpy.ops.render.render(write_still=True)
        print('frame %d listo (%.1fs) s=%.2f shot=%s' % (f, time.time() - t0, s, cv['shot']), flush=True)
