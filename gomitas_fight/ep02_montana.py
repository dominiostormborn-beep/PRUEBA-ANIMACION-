#!/usr/bin/env python3
"""
Episodio 2 - "Duelo en la cima"
Azul (gomita de mora azul, heroe con bufanda roja) vs Lima (gomita verde ninja).
Escenario: cima de montana rodeada de rocas gigantes, mar de nubes y picos nevados.

  python3 ep02_montana.py --out frames2 --res 0.6667 --samples 24
  python3 ep02_montana.py --out prev --res 0.25 --samples 6 --frames every2 --no-blur
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gomi as G
from gomi import V, Vector, Quaternion, Matrix, Euler, PI, smooth, lerp, clamp, EASE, noise1

args = G.std_args(exposure=-0.45)
scene = G.init_scene()

TL = G.Timeline([
    (0, 33, 33), (33, 33, 4), (33, 107, 74), (107, 109, 7), (109, 109, 3), (109, 112, 10),
    (112, 151, 39), (151, 151, 4), (151, 155, 16), (155, 185, 30), (185, 185, 4), (185, 193, 27),
    (193, 242, 49)])
S = TL.S
G.NF = NF = TL.NF
f_of = TL.f_of
assert NF == 300, NF
G.HAZE.update(color=(1.0, 0.6, 0.52), dist=95.0, strength=0.6)

# =============================================================================
# ESCENARIO: cima de montana
# =============================================================================
ARENA = Vector((1.0, 0.0, 0.0))
BOULDER_C = Vector((5.35, 0.45, 0.0))
BOULDER_R = 1.15
CRATER_C = None   # se calcula con la coreografia


def ground_h(x, y):
    r = math.hypot(x - ARENA.x, (y - ARENA.y) * 1.1)
    h = 0.025 * math.sin(x * 1.7) * math.sin(y * 1.3)
    if r > 8:
        h += (r - 8) * 0.18 * (0.6 + 0.4 * math.sin(x * 0.5 + y * 0.7))
    if r > 17:
        h -= (r - 17) ** 1.6 * 1.2
    return h


def build_world():
    G.sky_world([(0.0, (1.0, 0.55, 0.28)), (0.07, (1.0, 0.45, 0.33)), (0.2, (0.88, 0.4, 0.55)),
                 (0.45, (0.36, 0.3, 0.72)), (1.0, (0.04, 0.07, 0.28))],
                sun_dir=(0.35, 1.0, 0.07), sun_col=(1.0, 0.62, 0.3), sun_pow=22, strength=1.0)
    G.sun_light('sun_key', Euler((math.radians(62), 0, math.radians(-38)), 'XYZ'), 5.0, (1.0, 0.7, 0.45), 3.0)
    G.sun_light('sun_rim', Euler((math.radians(-72), 0, math.radians(22)), 'XYZ'), 3.2, (1.0, 0.5, 0.45))
    G.area_light('fill', (0, -9, 4), Euler((math.radians(65), 0, 0), 'XYZ'), 550, (0.65, 0.72, 1.0))

    m_ground = G.mat_env('ground', (0.40, 0.28, 0.22), rough=0.95, color2=(0.58, 0.43, 0.32), noise_scale=0.9, bump=0.35)
    m_rock = G.mat_env('rock', (0.44, 0.34, 0.30), rough=0.85, color2=(0.62, 0.5, 0.43), noise_scale=1.3, bump=0.45)
    m_rock2 = G.mat_env('rock2', (0.38, 0.3, 0.3), rough=0.85, color2=(0.55, 0.42, 0.36), noise_scale=1.7, bump=0.45)
    m_peak = G.mat_env('peak', (0.34, 0.30, 0.36), rough=0.9, color2=(0.42, 0.36, 0.42), noise_scale=0.08,
                       haze=0.72, height_ramp=(0.55, (1.0, 0.86, 0.85)), coord='Generated')
    m_cloud = G.mat_env('cloud', (1.0, 0.86, 0.84), rough=1.0, emit=(1.0, 0.72, 0.66), emit_strength=0.55, haze=0.55)
    m_grass = G.mat_env('grass', (0.55, 0.5, 0.16), rough=0.6, color2=(0.8, 0.62, 0.24), noise_scale=0.7,
                        emit=(0.5, 0.4, 0.1), emit_strength=0.06)
    rng = random.Random(42)

    # terreno
    n = 110
    vs, fs = [], []
    for j in range(n + 1):
        for i in range(n + 1):
            x = -44 + 88 * i / n + ARENA.x
            y = -44 + 88 * j / n
            vs.append((x, y, ground_h(x, y)))
    for j in range(n):
        for i in range(n):
            a = j * (n + 1) + i
            fs.append((a, a + 1, a + n + 2, a + n + 1))
    G.mesh_obj('terrain', vs, fs, [m_ground], True)

    # rocas gigantes alrededor
    rocks = [(-7, 5, 2.8), (-3, 8.5, 3.6), (2, 10.5, 4.6), (7.5, 7, 3.2), (10.5, 2.2, 3.4), (-9.5, -1, 2.6),
             (-6.5, 12.5, 5.2), (5, 14.5, 6.2), (12.5, 9, 4.2), (-12.5, 6, 4.2), (9.5, -6.5, 2.6), (-8.5, -7.5, 2.4),
             (0, -12.5, 3.2), (-2.2, 5.6, 1.2), (3.2, 4.8, 1.0), (-4.8, -3.2, 0.75), (8.0, -2.6, 1.1),
             (-5.4, 2.6, 0.9), (13, -2, 3.0), (-13, -4, 3.4), (4.5, -9.5, 2.2)]
    for k, (x, y, hgt) in enumerate(rocks):
        vs, fs = G.rock_mesh(rng)
        w = hgt * rng.uniform(0.85, 1.25)
        d = hgt * rng.uniform(0.8, 1.2)
        rot = G.Rz(rng.uniform(0, 6.28))
        z0 = ground_h(x, y)
        vs = [tuple(rot @ Vector((vx * w * 0.5, vy * d * 0.5, (vz + 0.35) * hgt * 0.55)) + Vector((x, y, z0 - 0.1))) for vx, vy, vz in vs]
        G.mesh_obj('boulder%d' % k, vs, fs, [m_rock if k % 2 else m_rock2], True)

    # pasto seco en manchones
    vs, fs = [], []
    for i in range(6000):
        a = rng.uniform(0, 2 * PI)
        r = rng.uniform(3.5, 15)
        x = ARENA.x + r * math.cos(a)
        y = r * math.sin(a)
        if -2 < y < 2.0 and -3.5 < x < 6.5:
            continue
        if math.sin(x * 0.9) * math.sin(y * 0.8) < 0.1:
            continue
        hgt = rng.uniform(0.12, 0.42)
        aa = rng.uniform(0, PI)
        lean = Vector((rng.uniform(-0.2, 0.2), rng.uniform(-0.1, 0.35), 0))
        wv = Vector((math.cos(aa), math.sin(aa), 0)) * 0.018
        base = Vector((x, y, ground_h(x, y)))
        o = len(vs)
        vs += [tuple(base - wv), tuple(base + wv), tuple(base + lean * hgt + Vector((0, 0, hgt)))]
        fs.append((o, o + 1, o + 2))
    G.mesh_obj('grass', vs, fs, [m_grass], False)

    # picos lejanos
    peaks = [(-70, 130, 55, 50), (25, 170, 85, 70), (95, 120, 52, 45), (-150, 180, 95, 80), (170, 200, 100, 85),
             (-35, 260, 130, 100), (65, 95, 34, 32), (-110, 95, 40, 36), (130, 140, 60, 55)]
    for k, (x, y, hgt, rad) in enumerate(peaks):
        seeds = [(rng.uniform(1, 3), rng.uniform(1, 3), rng.uniform(1, 3), rng.uniform(0, 6)) for _ in range(5)]
        rings, seg = 14, 36
        vs, fs = [], []
        for i in range(rings):
            t = i / (rings - 1)
            rr = rad * (1 - t) ** 1.15
            for j in range(seg):
                a = 2 * PI * j / seg
                p = Vector((math.cos(a), math.sin(a), t * 2))
                nz = 1 + 0.28 * G.fbm3(p * 1.3, seeds)
                vs.append((x + rr * nz * math.cos(a), y + rr * nz * math.sin(a), -45 + (hgt + 45) * t + 3 * G.fbm3(p * 2, seeds)))
        top = len(vs)
        vs.append((x, y, hgt))
        for i in range(rings - 1):
            for j in range(seg):
                a = i * seg + j
                b = i * seg + (j + 1) % seg
                fs.append((a, b, b + seg, a + seg))
        li = (rings - 1) * seg
        for j in range(seg):
            fs.append((li + j, li + (j + 1) % seg, top))
        G.mesh_obj('peak%d' % k, vs, fs, [m_peak], False)

    # mar de nubes
    pv, pf = G.uv_sphere(20, 12)
    mb = G.MB()
    for k in range(110):
        a = rng.uniform(-0.25 * PI, 1.25 * PI) if k % 4 else rng.uniform(0, 2 * PI)
        r = rng.uniform(32, 170)
        cx = ARENA.x + r * math.cos(a)
        cy = r * math.sin(a)
        sz = rng.uniform(5, 15) * (r / 90 + 0.5)
        cz = -sz * 0.55 + rng.uniform(-3, 1) - 2
        ph = rng.uniform(0, 6)
        for q in range(3):
            ox, oy = rng.uniform(-1, 1) * sz, rng.uniform(-1, 1) * sz * 0.6
            s2 = sz * rng.uniform(0.6, 1.0)
            vs = []
            for (x, y, z) in pv:
                rr = 1 + 0.12 * math.sin(3 * x + ph) * math.sin(3 * y + ph * 2)
                vs.append((cx + ox + x * s2 * rr, cy + oy + y * s2 * rr, cz + z * s2 * 0.55 * rr))
            mb.add(vs, pf)
    mb.obj('clouds', [m_cloud], smooth_shade=True)
    return m_rock


M_ROCK = build_world()

# polvo flotante
m_mote, _ = G.mat_emit('mote', (1.0, 0.85, 0.6), 4.0)
MOTES = []
rngm = random.Random(11)
for g in range(3):
    mb = G.MB()
    for i in range(60):
        r = rngm.uniform(0.006, 0.016)
        vs, fs = G.ellipsoid(r, r, r, 6, 4, (rngm.uniform(-6, 8), rngm.uniform(-6, 8), rngm.uniform(0.1, 4.5)))
        mb.add(vs, fs)
    MOTES.append(mb.obj('motes%d' % g, [m_mote]))

# lineas de viento (anime)
m_wind, _ = G.mat_emit('windline', (1.0, 0.95, 0.9), 1.6, transparency=0.55)
WIND = []
rngw = random.Random(17)
for i in range(10):
    vs, fs = G.ellipsoid(1, 1, 1, 10, 6)
    ob = G.no_shadow(G.mesh_obj('wind%d' % i, vs, fs, [m_wind], True))
    WIND.append((ob, rngw.uniform(0, 1), rngw.uniform(-1, 5), rngw.uniform(0.4, 3.5), rngw.uniform(0.9, 1.8)))

# roca que se rompe
rngb = random.Random(77)
vs, fs = G.rock_mesh(rngb, 30, 20, 0.18)
BOULDER_H = 2.5
bvs = [tuple(Vector((vx * BOULDER_R, vy * BOULDER_R * 0.95, (vz + 0.35) * BOULDER_H * 0.55)) + BOULDER_C) for vx, vy, vz in vs]
BOULDER = G.mesh_obj('boulder_break', bvs, fs, [M_ROCK], True)
CHUNKS = []
for i in range(16):
    vs, fs = G.rock_mesh(random.Random(100 + i), 12, 8, 0.25)
    sz = rngb.uniform(0.25, 0.5)
    vs = [(x * sz, y * sz * rngb.uniform(0.7, 1.1), z * sz * 0.8) for x, y, z in vs]
    ob = G.mesh_obj('chunk%d' % i, vs, fs, [M_ROCK], True)
    a = rngb.uniform(0, 2 * PI)
    rr = rngb.uniform(0.2, 0.85) * BOULDER_R
    p0 = BOULDER_C + Vector((rr * math.cos(a), rr * math.sin(a), rngb.uniform(0.3, 2.0)))
    CHUNKS.append((ob, p0, sz))

# crater
m_crater = G.mat_principled('crater', (0.07, 0.05, 0.05), rough=1.0)
vs, fs = G.ellipsoid(1, 1, 1, 32, 10)
CRATER = G.mesh_obj('crater', vs, fs, [m_crater], True)
CRACKS = []
for i in range(9):
    ob = G.mesh_obj('crack%d' % i, G.box_verts((1.0, 0.04, 0.02), (0.5, 0, 0)), G.BOX_F, [m_crater], False)
    CRACKS.append((ob, 2 * PI * i / 9 + rngb.uniform(-0.2, 0.2), rngb.uniform(1.4, 2.4)))

# =============================================================================
# PERSONAJES
# =============================================================================
AZ = G.Char('azul', (0.02, 0.3, 1.0), emit=0.32, eye_glow=(0.5, 0.85, 1.0))
LI = G.Char('lima', (0.3, 0.92, 0.02), emit=0.28, eye_glow=(0.6, 1.0, 0.3))
M_SCARF = G.mat_principled('scarf', (0.85, 0.01, 0.02), rough=0.55, sss=0.2)
M_WB = G.mat_principled('wrist', (0.92, 0.92, 0.9), rough=0.6)
M_BAND = G.mat_principled('band', (0.03, 0.04, 0.12), rough=0.5, coat=0.3)
M_PLATE = G.mat_principled('plate', (0.75, 0.78, 0.82), rough=0.18, metal=1.0)
AZ.add_neck_wrap(M_SCARF, flap=False)
AZ.add_scarf(M_SCARF, n=14, seglen=0.1, width=0.12)
AZ.add_wristbands(M_WB)
LI.add_headband(M_BAND, M_PLATE)
LI.add_neck_wrap(M_BAND, flap=False)

STANCE = G.STANCE
NINJA = dict(crouch=0.2, lean=0.22, hR=(0.12, -0.16, -0.05), hL=(0.36, 0.05, 0.08),
             fR=(-0.3, -0.16, 0.065), fL=(0.3, 0.14, 0.065))
CHARGE = dict(crouch=0.34, lean=0.5, hR=(-0.16, -0.16, 0.0), hL=(0.25, 0.1, 0.12),
              fR=(-0.4, -0.13, 0.065), fL=(0.32, 0.12, 0.065))
DASH = dict(lean=0.48, crouch=0.18, fR=(-0.6, -0.13, 0.22), fL=(0.36, 0.12, 0.065))
PUNCH = dict(lean=0.3, crouch=0.14, hR=(0.62, 0.0, 0.2), hL=(0.05, 0.12, 0.0),
             fR=(-0.46, -0.14, 0.065), fL=(0.42, 0.12, 0.065))
TAU = 2 * PI


def align(ch, s, part, target, axes='x'):
    st = ch.kin(s) if part != 'head_pos' else ch.evaluate(s)
    cur = st[part]
    for k in ch.keys:
        if abs(k[0] - s) < 1e-6 and 'pos' in k[1]:
            p = list(k[1]['pos'])
            for ax in axes:
                i = 'xyz'.index(ax)
                p[i] += target[i] - cur[i]
            k[1]['pos'] = tuple(p)
            ch._cache = None
            return Vector(p)
    raise RuntimeError('sin key pos en %s' % s)


# ---------------- intro + choque de punos --------------------------------------
AZ.keyp(0, STANCE, pos=(-1.6, 0, 0), yaw=0.0, pitch=0.0, bounce=1.0, brow=0.8, mouth='frown', eye=0.9, look=(0, 0),
        head=(0, 0, 0), vis=1.0, fist=0.0)
AZ.key(20, pos=(-1.6, 0, 0), bounce=1.0)
AZ.keyp(24, CHARGE, pos=(-1.6, 0, 0), bounce=0.0, mouth='grit', eye=0.8, lean=0.32, crouch=0.3)
AZ.keyp(28, DASH, pos=(-1.0, 0, 0.06), hR=(-0.15, -0.18, 0.02), hL=(0.2, 0.1, 0.12))
AZ.keyp(33, PUNCH, 'p', pos=(-0.5, 0, 0), mouth='open', mouth_amt=1.25)
LI.keyp(0, NINJA, pos=(1.6, 0, 0), yaw=PI, pitch=0.0, bounce=0.6, brow=0.6, mouth='smirk', eye=0.95, head=(0, 0, 0),
        vis=1.0, fist=0.0, look=(0, 0))
LI.key(20, pos=(1.6, 0, 0), bounce=0.6)
LI.keyp(24, CHARGE, pos=(1.6, 0, 0), bounce=0.0, mouth='grit', lean=0.32, crouch=0.3, brow=1.0)
LI.keyp(28, DASH, pos=(1.0, 0, 0.06), hR=(-0.15, -0.18, 0.02), hL=(0.2, 0.1, 0.12))
LI.keyp(33, PUNCH, pos=(0.5, 0, 0), mouth='open', mouth_amt=1.25)
align(AZ, 33, 'handR', V(-0.085, 0, 0))
align(LI, 33, 'handR', V(0.085, 0, 0))
CLASH1 = (AZ.kin(33)['handR'] + LI.kin(33)['handR']) / 2

# ---------------- rafaga ---------------------------------------------------------
AZ.keyp(37, STANCE, pos=(-0.62, 0, 0), crouch=0.16, lean=0.08, mouth='grit', hL=(0.15, 0.1, 0.15))
AZ.key(40, 'o', hL=(0.6, 0.04, 0.24), lean=0.22, hR=(0.18, -0.1, 0.1))
AZ.key(42, hL=(0.28, 0.07, 0.12), lean=0.12)
AZ.key(44, hL=(0.32, -0.18, 0.24), head=(0, 0.15, 0.1), lean=0.05)
AZ.key(46, hR=(-0.05, -0.2, 0.05), hL=(0.25, 0.07, 0.15), head=(0, 0, 0))
AZ.key(48, 'o', hR=(0.42, 0.18, 0.24), yaw=0.35, lean=0.25)
AZ.key(50, hR=(0.2, -0.1, 0.08), yaw=0.0)
AZ.key(51.5, 'o', lean=-0.35, head=(-0.25, 0, 0), hR=(0.0, -0.3, 0.1), hL=(0.0, 0.3, 0.1), crouch=0.05)
AZ.key(53.5, lean=0.1, crouch=0.14, hR=(0.2, -0.1, 0.05), hL=(0.28, 0.07, 0.1), head=(0, 0, 0), pos=(-0.62, 0, 0))
AZ.key(55, 'o', fR=(0.78, -0.05, 0.72), pos=(-0.42, 0, 0), lean=-0.18, hR=(0.15, -0.2, 0.1), hL=(0.2, 0.2, 0.15),
       mouth='open', mouth_amt=0.9)
AZ.key(57, fR=(-0.23, -0.14, 0.065), lean=0.12, mouth='grit')
AZ.key(58.5, hR=(0.22, -0.28, 0.28), head=(0, 0.2, 0))
AZ.key(60, hR=(-0.1, -0.18, 0.05), head=(0, 0, 0))
AZ.keyp(62, PUNCH, 'o', pos=(-0.42, 0, 0), fR=(-0.3, -0.14, 0.065), fL=(0.3, 0.12, 0.065))
LI.keyp(37, NINJA, pos=(0.62, 0, 0), mouth='grit', brow=1.0)
LI.key(40, hR=(0.24, -0.04, 0.22), hL=(0.22, 0.05, 0.18), head=(0.12, 0, 0), crouch=0.22)
LI.key(42, hR=(-0.1, -0.18, 0.05), hL=(0.3, 0.06, 0.12), head=(0, 0, 0))
LI.key(44, 'o', hR=(0.6, 0.0, 0.22), lean=0.3)
LI.key(46, hR=(0.15, -0.15, 0.0), lean=0.2)
LI.key(48, crouch=0.45, lean=0.55, head=(0.3, 0, 0))
LI.key(51.5, 'o', hR=(0.42, -0.05, 0.55), crouch=0.1, lean=0.12, head=(-0.15, 0, 0))
LI.keyp(53.5, NINJA, head=(0, 0, 0), pos=(0.62, 0, 0))
LI.key(55, hR=(0.22, 0.03, 0.02), hL=(0.22, -0.03, 0.07), crouch=0.24, pos=(0.62, 0, 0))
LI.key(57, 'o', pos=(0.95, 0, 0), lean=0.05, yaw=PI)
LI.key(58, yaw=PI - 1.6, hL=(0.05, 0.55, 0.15), pos=(0.85, 0, 0))
LI.key(59.5, 'o', yaw=PI - 3.3, hL=(0.15, 0.6, 0.18), pos=(0.75, 0, 0))
LI.key(60.5, yaw=-PI, hL=(0.36, 0.05, 0.08), hR=(-0.1, -0.18, 0.05))
LI.keyp(62, PUNCH, 'o', pos=(0.62, 0, 0), fR=(-0.3, -0.14, 0.065), fL=(0.3, 0.12, 0.065))
align(AZ, 62, 'handR', V(0.0, 0, 0))
align(LI, 62, 'handR', V(0.17, 0, 0))
HIT_JAB = AZ.kin(40)['handL']
HIT_P2 = LI.kin(44)['handR']
HIT_KICK = AZ.kin(55)['footR']
HIT_BACKFIST = LI.kin(59.5)['handL']
CLASH2 = (AZ.kin(62)['handR'] + LI.kin(62)['handR']) / 2

# ---------------- barrida + mortal hacia atras + patada voladora --------------------
ax62 = AZ.keys[-1][1]['pos'][0]
AZ.keyp(63.5, STANCE, pos=(ax62 - 0.08, 0, 0), crouch=0.2, lean=0.1)
AZ.key(65, crouch=0.32, eye=1.2, mouth='open', mouth_amt=0.5, pitch=0.0, pos=(ax62 - 0.1, 0, 0))
AZ.key(67, pos=(ax62 - 0.35, 0, 0.45), pitch=-0.6, crouch=0.35, fR=(0.15, -0.1, 0.45), fL=(0.2, 0.1, 0.5),
       hR=(0.1, -0.15, -0.25), hL=(0.1, 0.15, -0.25))
AZ.key(70, pos=(ax62 - 0.7, 0, 1.0), pitch=-2.5)
AZ.key(73, pos=(ax62 - 0.95, 0, 0.8), pitch=-4.5)
AZ.key(75.5, pos=(ax62 - 1.1, 0, 0.12), pitch=-6.0, crouch=0.3, fR=(-0.2, -0.14, 0.065), fL=(0.22, 0.12, 0.065),
       hR=(0.2, -0.2, 0.1), hL=(0.25, 0.2, 0.1))
AZ.key(77, pos=(ax62 - 1.12, 0, 0), pitch=-TAU, crouch=0.24, mouth='grit', eye=1.0)
AZ.key(77.01, 'step', pitch=0.0)
AZ.key(79, hR=(0.22, 0.03, 0.15), hL=(0.22, -0.03, 0.2), crouch=0.18, lean=0.05, eye=1.15, pos=(ax62 - 1.12, 0, 0))
AZ.key(82, pos=(ax62 - 1.12, 0, 0))
AZ.key(85.5, 'o', pos=(ax62 - 1.72, 0, 0), crouch=0.22, lean=-0.05)
AZ.key(86.5, look=(-0.8, 0), head=(0, -0.5, 0), eye=1.2, brow=-0.3, mouth='open', mouth_amt=0.4,
       hR=(0.2, -0.1, 0.05), hL=(0.28, 0.07, 0.1), lean=0.1)
AZ.key(88.3, look=(0.8, 0), head=(0, 0.5, 0))
AZ.key(89.6, eye=1.45, head=(0, 0, 0), look=(0, 0.3), pos=(ax62 - 1.72, 0, 0), pitch=0.0)

LI.key(63.5, crouch=0.2, lean=0.15, yaw=-PI)
LI.key(65, 'o', crouch=0.55, lean=0.6, fL=(0.75, 0.25, 0.065), fR=(-0.1, -0.2, 0.065), hR=(0.2, -0.25, -0.5),
       hL=(0.15, 0.3, -0.3), yaw=-PI - 1.0, pos=(0.6, 0, 0))
LI.key(69, 'l', yaw=-3 * PI + 0.4)
LI.key(70.5, yaw=-3 * PI, crouch=0.28, lean=0.25, fL=(0.3, 0.14, 0.065), fR=(-0.3, -0.16, 0.065), hR=(0.12, -0.16, -0.05),
       hL=(0.36, 0.05, 0.08), pos=(0.6, 0, 0))
LI.key(72.5, pos=(0.35, 0, 0.45), crouch=0.3, fL=(0.3, 0.12, 0.5), fR=(-0.2, -0.14, 0.3), lean=0.1)
LI.key(77, pos=(-0.2, 0, 0.8), lean=-0.15, fL=(0.55, 0.1, 0.7))
LI.key(82, 'o', pos=(-0.5, 0, 0.55), fL=(0.85, 0.08, 0.82), lean=-0.32, hR=(-0.1, -0.3, 0.2), hL=(0.1, 0.3, 0.25),
       mouth='open', mouth_amt=1.0)
ag = AZ.kin(82)
align(LI, 82, 'footL', (ag['handR'] + ag['handL']) / 2 + V(0.09, 0, 0), 'xz')
HIT_FLY = LI.kin(82)['footL']
lx82 = LI.keys[-1][1]['pos'][0]
LI.keyp(84.5, NINJA, pos=(lx82 + 0.3, 0, 0), crouch=0.32, mouth='smirk', vis=1.0)
LI.key(85.6, 'l', vis=0.0)
azx = AZ.kin(89.6)['hip'].x
LI.key(86.5, 'step', pos=(azx - 0.6, 0, 0), yaw=-2 * TAU)
LI.key(87.2, vis=0.0)
LI.keyp(88.2, NINJA, 'o', vis=1.0, crouch=0.36, lean=0.3, fR=(0.1, -0.12, 0.2), pos=(azx - 0.6, 0, 0))
LI.key(90, 'o', fR=(0.5, -0.05, 0.9), lean=-0.3, crouch=0.15, pos=(azx - 0.6, 0, 0), mouth='open')
align(LI, 90, 'footR', AZ.kin(90)['hip'] - V(0.08, 0, 0), 'x')
lx90 = LI.keys[-1][1]['pos'][0]
LI.key(91.5, fR=(0.25, -0.06, 1.45), lean=-0.4)
LI.key(93, fR=(-0.3, -0.16, 0.065), crouch=0.38, lean=0.25, mouth='grit')
HIT_LAUNCH = LI.kin(90)['footR']

# ---------------- combo aereo -----------------------------------------------------
AZ.key(90, pos=(azx - 0.0 + (ax62 - 1.72 - azx), 0, 0))
AZ.key(92, pos=(ax62 - 1.62, 0, 0.7), pitch=0.5, crouch=0.1, hR=(0.0, -0.35, 0.25), hL=(0.05, 0.35, 0.3),
       fR=(-0.3, -0.15, 0.2), fL=(-0.2, 0.15, 0.3), head=(-0.3, 0, 0), mouth='open', mouth_amt=1.1, eye=1.3, brow=-0.6, look=(0, 0))
AZ.key(96, pos=(ax62 - 1.5, 0, 2.0), pitch=1.0)
AZ.key(100, pos=(ax62 - 1.42, 0, 2.7), pitch=1.3)
AZ.key(101, pos=(ax62 - 1.3, 0, 2.82), pitch=1.45, hR=(0.3, -0.3, 0.1))
AZ.key(103.6, pos=(ax62 - 1.2, 0, 2.95), pitch=1.55, hL=(0.3, 0.3, 0.1))
AZ.key(106, pos=(ax62 - 1.15, 0, 2.95), pitch=1.57, eye=0.5)
AZ.key(109, pos=(ax62 - 1.12, 0, 2.85), pitch=1.57)
AZ.key(112, 'i2', pos=(ax62 - 1.0, 0, -0.68), pitch=1.5, hR=(0.1, -0.4, 0.05), hL=(0.1, 0.4, 0.05),
       fR=(0.1, -0.15, 0.1), fL=(0.1, 0.15, 0.1), head=(0, 0, 0), eye=0.35, mouth='open', mouth_amt=0.5)
LI.key(94.5, pos=(lx90 + 0.05, 0, 0.4), crouch=0.2, fR=(-0.1, -0.12, 0.35), fL=(0.15, 0.12, 0.45), lean=0.1)
LI.key(100, 'o', pos=(lx90 + 0.15, 0, 2.3), hR=(0.62, 0.0, 0.3), hL=(0.05, 0.15, 0.0), lean=0.25, crouch=0.15,
       fR=(-0.25, -0.12, 0.2), fL=(0.1, 0.12, 0.35), mouth='open', mouth_amt=1.0)
align(LI, 100, 'handR', AZ.kin(100)['hip'] + V(-0.05, 0, 0.05), 'xz')
HIT_AIR1 = LI.kin(100)['handR']
lp100 = Vector(LI.keys[-1][1]['pos'])
LI.key(103.6, 'o', pos=tuple(lp100 + V(0.15, 0, 0.35)), fL=(0.35, 0.1, 0.62), hR=(0.15, -0.15, 0.05), lean=0.15)
align(LI, 103.6, 'knL', AZ.kin(103.6)['hip'] + V(-0.08, 0, -0.05), 'xz')
HIT_AIR2 = LI.kin(103.6)['knL']
LI.key(106, pos=tuple(Vector(AZ.kin(106)['hip']) + V(-0.45, 0, 0.55)), fR=(0.25, -0.1, 1.65), fL=(-0.1, 0.12, 0.2),
       lean=-0.15, hR=(-0.1, -0.3, 0.25), hL=(0.1, 0.3, 0.3), mouth='grit')
LI.key(107.6, fR=(0.22, -0.1, 1.72), lean=-0.25)
LI.key(109, 'o', pos=tuple(Vector(AZ.kin(109)['hip']) + V(-0.55, 0, 0.6)), fR=(0.5, -0.06, 0.05), lean=0.3,
       mouth='open', mouth_amt=1.3)
align(LI, 109, 'footR', AZ.kin(109)['hip'] + V(0.0, 0, 0.1), 'xz')
HIT_AXE = LI.kin(109)['footR']
lp109 = Vector(LI.keys[-1][1]['pos'])
crx = AZ.kin(112)['hip'].x
CRATER_C = Vector((crx + 0.1, 0, 0))
land_x = crx + 2.0
LI.key(111, pos=tuple(lp109 + V(0.3, 0, 0.15)), pitch=0.8, crouch=0.35, fR=(0.2, -0.12, 0.4), fL=(0.2, 0.12, 0.4), lean=0.2)
LI.key(114, pos=(lerp(lp109.x, land_x, 0.7), 0, 1.6), pitch=TAU - 1.0)
LI.key(117, 'i2', pos=(land_x, 0, 0), pitch=TAU, crouch=0.46, lean=0.32, hL=(0.28, 0.16, -0.6), hR=(0.05, -0.3, 0.05),
       fR=(-0.25, -0.18, 0.065), fL=(0.25, 0.16, 0.065), mouth='smirk', yaw=-2 * TAU)
LI.key(117.01, 'step', pitch=0.0)
LI.key(119.5, yaw=-2 * TAU - PI)
LI.keyp(122, NINJA, crouch=0.06, lean=0.02, hR=(0.12, 0.12, -0.12), hL=(0.12, -0.12, -0.08), fR=(-0.05, -0.14, 0.065),
        fL=(0.05, 0.14, 0.065), brow=0.35, brow_h=0.6, mouth='smirk', pos=(land_x, 0, 0))

# ---------------- se levanta + carga de poder ------------------------------------------
cx = AZ.keys[-1][1]['pos'][0]
AZ.key(116, pos=(cx, 0, -0.68), pitch=1.5)
AZ.key(119, pos=(cx, 0, -0.6), pitch=1.25, hR=(0.35, -0.25, -0.25), hL=(0.35, 0.25, -0.25), eye=0.6)
AZ.key(122, pos=(cx - 0.05, 0, -0.32), pitch=0.75, crouch=0.35, fR=(-0.05, -0.15, 0.065), fL=(0.15, 0.15, 0.065))
AZ.key(125, pos=(cx - 0.1, 0, 0), pitch=0.0, crouch=0.3, lean=0.3, head=(0.3, 0, 0), hR=(0.05, -0.25, -0.4),
       hL=(0.05, 0.25, -0.4), fR=(-0.05, -0.2, 0.065), fL=(0.05, 0.2, 0.065), mouth='grit', eye=0.6, brow=1.0)
AZ.key(128, head=(0.35, 0, 0), eye=0.5, crouch=0.32, tremble=0.5)
AZ.key(132, 'o', head=(-0.25, 0, 0), mouth='open', mouth_amt=1.4, eye=1.0, crouch=0.25, lean=-0.05,
       hR=(0.1, -0.38, -0.25), hL=(0.1, 0.38, -0.25), tremble=1.5, fist=1.0)
AZ.key(141, tremble=1.8)
AZ.keyp(144.5, CHARGE, mouth='grit', head=(0.08, 0, 0), tremble=0.5, eye=0.75, pos=(cx - 0.1, 0, 0))
AZ.key(146, tremble=0.0, pos=(cx - 0.12, 0, 0))
AZ.keyp(151, PUNCH, 'oo', pos=(cx + 1.0, 0, 0.06), lean=0.35, crouch=0.12, hR=(0.62, 0, 0.28), fR=(-0.52, -0.14, 0.2),
        mouth='open', mouth_amt=1.4, fist=1.0)
LI.key(128, eye=0.95)
LI.key(133, 'o', eye=1.4, pupil=0.55, brow=-0.9, brow_h=0.5, mouth='open', mouth_amt=0.55, hR=(0.18, -0.13, 0.12),
       hL=(0.18, 0.13, 0.12), lean=-0.12, crouch=0.05, tremble=1.0, pos=(land_x, 0, 0))
LI.key(146, tremble=1.3, pos=(land_x + 0.05, 0, 0))
LI.key(151, tremble=0.0, eye=1.5, pos=(land_x + 0.05, 0, 0))
align(AZ, 151, 'handR', LI.evaluate(151)['head_pos'] - V(G.HA + 0.06, 0, 0), 'x')
HIT_MEGA = AZ.kin(151)['handR']
ax151 = AZ.keys[-1][1]['pos'][0]
AZ.key(154, pos=(ax151 + 0.15, 0, 0.03), hR=(0.58, 0, 0.42))
AZ.keyp(162, STANCE, pos=(ax151 + 0.1, 0, 0), mouth='frown', eye=0.85, lean=0.1, fist=0.0, head=(0, 0, 0))

# ---------------- vuela contra la roca --------------------------------------------------
lx = land_x + 0.05
LI.key(151.6, 'l', pos=(lx + 0.05, 0, 0.0))
LI.key(153.5, pos=(lx + 0.9, 0, 0.35), pitch=-0.5, head=(-0.5, 0.1, 0.2), hR=(0.35, -0.25, 0.3), hL=(0.38, 0.28, 0.25),
       fR=(0.45, -0.12, 0.3), fL=(0.5, 0.14, 0.45), eye=0.25, mouth='open', mouth_amt=1.2, brow=-0.6, lean=0.1, pupil=1.0)
LI.key(158, 'l', pos=(3.2, 0, 0.5), pitch=-1.2)
align(LI, 158, 'head_pos', BOULDER_C + V(-BOULDER_R - 0.05, 0, 0), 'x')
lx158 = LI.keys[-1][1]['pos'][0]
LI.key(160.5, 'o', pos=(lx158 - 0.25, 0, -0.35), pitch=-0.95, head=(0.3, 0, 0.3))
LI.key(164, pos=(lx158 - 0.3, 0, -0.5), pitch=-0.7, eye=0.4, xeyes=0.0, hR=(0.1, -0.35, -0.3), hL=(0.1, 0.35, -0.3),
       fR=(0.35, -0.15, 0.1), fL=(0.3, 0.15, 0.1), crouch=0.3, mouth='open', mouth_amt=0.4)
LI.keyp(169, NINJA, 'o', pos=(lx158 - 0.35, 0, 0), pitch=0.0, head=(0, 0, 0), eye=0.8, brow=1.0, mouth='grit',
        fist=1.0, tremble=0.6, crouch=0.28, lean=0.25)

# ---------------- choque final -----------------------------------------------------------
AZ.key(168, crouch=0.2, hR=(0.1, -0.3, -0.2), hL=(0.1, 0.3, -0.2), mouth='grit', fist=1.0, brow=1.0)
AZ.keyp(177, CHARGE, pos=(ax151 + 0.1, 0, 0))
LI.keyp(177, CHARGE, pos=(lx158 - 0.35, 0, 0), tremble=0.0)
mid = (ax151 + 0.1 + lx158 - 0.35) / 2
AZ.keyp(181, DASH, pos=(lerp(ax151, mid, 0.5), 0, 0.06), hR=(-0.15, -0.18, 0.02), hL=(0.2, 0.1, 0.12))
LI.keyp(181, DASH, pos=(lerp(lx158 - 0.35, mid, 0.5), 0, 0.06), hR=(-0.15, -0.18, 0.02), hL=(0.2, 0.1, 0.12))
AZ.keyp(185, PUNCH, 'o', pos=(mid - 0.75, 0, 0), hR=(0.62, 0, 0.24), mouth='open', mouth_amt=1.3)
LI.keyp(185, PUNCH, 'o', pos=(mid + 0.75, 0, 0), hR=(0.62, 0, 0.24), mouth='open', mouth_amt=1.3)
align(AZ, 185, 'handR', V(mid - 0.085, 0, 0))
align(LI, 185, 'handR', V(mid + 0.085, 0, 0))
CLASH3 = (AZ.kin(185)['handR'] + LI.kin(185)['handR']) / 2
a185 = Vector(AZ.keys[-1][1]['pos'])
l185 = Vector(LI.keys[-1][1]['pos'])
AZ.key(189, tremble=1.5, mouth='grit', pos=tuple(a185 + V(0.02, 0, 0)))
LI.key(189, tremble=1.5, mouth='grit', eye=0.7, pos=tuple(l185 + V(0.02, 0, 0)))
AZ.key(192, mouth='open', mouth_amt=1.5, tremble=2.0, pos=tuple(a185 + V(0.06, 0, 0)))
LI.key(192, eye=1.4, pupil=0.6, mouth='open', mouth_amt=0.7, tremble=2.0, pos=tuple(l185 + V(0.08, 0, 0)))
AZ.key(193.5, 'o', hR=(0.66, 0, 0.32), pos=tuple(a185 + V(0.32, 0, 0)), lean=0.45, tremble=0.0)
AZ.key(199, lean=0.2, crouch=0.1, hR=(0.5, 0, 0.42), pos=tuple(a185 + V(0.45, 0, 0)))
AZ.key(206, crouch=0.05, lean=0.03, hR=(0.03, -0.15, -0.58), hL=(0.03, 0.15, -0.58), fR=(0.0, -0.12, 0.065),
       fL=(0.03, 0.12, 0.065), fist=0.0, mouth='frown', brow=0.6, pos=tuple(a185 + V(0.45, 0, 0)))
AZ.key(213, head=(0.0, -0.55, 0.05), mouth='smirk', brow=0.5, brow_h=0.3, look=(-0.5, 0.0), eye=0.9)
AZ.key(220, 'o', hR=(0.28, -0.3, 0.05))
AZ.key(226, 'io', head=(0, 0, 0), look=(0, 0), mouth='smirk', brow=0.75, brow_h=0.0, eye=0.85)
AZ.key(242)
LI.key(193, tremble=0.0, pos=tuple(l185 + V(0.1, 0, 0)), yaw=-2 * TAU - PI, pitch=0.0, roll=0.0)
LI.key(195, 'o', pos=tuple(l185 + V(1.4, 1.0, 1.3)), pitch=-0.8, roll=0.6, hR=(0.35, -0.3, 0.35), hL=(0.4, 0.3, 0.3),
       fR=(0.45, -0.15, 0.35), fL=(0.5, 0.15, 0.45), mouth='open', mouth_amt=1.2, eye=0.3, brow=-0.6, fist=0.0, pupil=1.0)
LI.key(201, 'l', pos=tuple(l185 + V(4.5, 3.6, 4.8)), pitch=-3.5, roll=2.0)
LI.key(209, 'l', pos=tuple(l185 + V(9, 7.5, 9.5)), pitch=-7.0, roll=4.0)
LI.key(218, 'l', pos=tuple(l185 + V(14, 12, 14.5)), pitch=-10.5, roll=6.0, vis=1.0)
LI.key(220, vis=0.0)
LI.key(242, pos=tuple(l185 + V(16, 14, 16.5)))

AZ.blinks = [10, 18, 64, 128, 160, 200, 226]
LI.blinks = [6, 21, 70, 120, 138]
AZ.jiggles = [(33, 0.08, 'x'), (62, 0.05, 'x'), (90, 0.18, 'z'), (100, 0.15, 'x'), (103.6, 0.12, 'x'), (109, 0.3, 'z'),
              (112, 0.25, 'x'), (185, 0.08, 'x'), (125, 0.06, 'z')]
LI.jiggles = [(33, 0.08, 'x'), (40, 0.05, 'x'), (55, 0.07, 'x'), (62, 0.05, 'x'), (117, 0.12, 'z'), (151, 0.5, 'x'),
              (158, 0.25, 'x'), (185, 0.08, 'x'), (193.5, 0.3, 'x')]


def AZ_aura(s):
    return smooth((s - 129) / 6) * (1 - smooth((s - 156) / 6)) + smooth((s - 168) / 6) * (1 - smooth((s - 200) / 10))


def LI_aura(s):
    return smooth((s - 166) / 5) * (1 - smooth((s - 193) / 2))


def wind(s):
    up = 9.0 * (AZ_aura(s) if s < 160 else 0.0)
    return Vector((0.4, 2.4, 0.5 + up)) + Vector((noise1(s * 0.15, 5) * 1.5, noise1(s * 0.2, 6) * 1.0, 0))


print('simulando fisica secundaria...')
G.simulate([AZ, LI], 243, wind)

# =============================================================================
# EFECTOS
# =============================================================================
BURSTS, SPARKS = [], []
PUFFS = G.Puffs((0.6, 0.52, 0.48), (0.95, 0.75, 0.6), 0.1)
DEB = G.Debris()
GR = G.GroundRing('gring', (1.0, 0.82, 0.6), 4.0)
GLINT = G.Glint('glint', (1, 1, 1), 25.0)
rp = random.Random(33)
POST_HITS = {}


def hit(name, s0, pos, size, sparks=10, speed=4.5, bias=(0, 0, 0.3), color=(1.0, 0.75, 0.25), dur=7.0, light=True,
        ring_axis=None, life=(8, 14)):
    BURSTS.append(G.Burst(name, s0, pos, size, color=color, dur=dur, ring_axis=ring_axis, light=light))
    if sparks:
        SPARKS.append(G.Sparks(name + '_sp', s0, pos, sparks, speed, bias, color=color, life=life))
    POST_HITS[name] = Vector(pos)


hit('clash1', 33, CLASH1, 0.7, 26, 6.5, (0, 0, 0.4), ring_axis=(1, 0, 0), dur=9, life=(10, 20))
G.SHOCK = [G.Shockwave('shock1', 33, CLASH1, 1.4, 9, (0.85, 0.9, 1.0))]
GR.add(33, (CLASH1.x, 0, 0.03), 2.6, 14)
PUFFS.ring(33.3, (CLASH1.x, 0), 12, 0.35, 3.2, 0.09, 13, rp)
hit('jab', 40, HIT_JAB, 0.22, 8, 3.5, (0.5, 0, 0.3), light=False, dur=5)
hit('p2', 44, HIT_P2, 0.22, 8, 3.5, (-0.5, 0, 0.3), light=False, dur=5)
hit('kick', 55, HIT_KICK, 0.3, 10, 4.0, (0.6, 0, 0.3), dur=6)
hit('backfist', 59.5, HIT_BACKFIST, 0.25, 8, 3.5, (-0.5, -0.3, 0.3), light=False, dur=5)
hit('clash2', 62, CLASH2, 0.42, 16, 5.0, (0, 0, 0.4), ring_axis=(1, 0, 0), dur=7)
hit('fly', 82, HIT_FLY, 0.4, 14, 5.0, (-0.6, 0, 0.3), dur=7)
hit('launch', 90, HIT_LAUNCH, 0.45, 14, 5.5, (0.2, 0, 0.9), dur=7)
hit('air1', 100, HIT_AIR1, 0.3, 10, 4.0, (0.5, 0, 0.2), dur=6)
hit('air2', 103.6, HIT_AIR2, 0.3, 10, 4.0, (0.5, 0, 0.3), dur=6)
hit('axe', 109, HIT_AXE, 0.62, 22, 6.0, (0, 0, -0.6), color=(1.0, 0.6, 0.2), dur=10, life=(12, 22))
hit('slam', 112, CRATER_C + V(0, 0, 0.3), 0.75, 24, 6.5, (0, 0, 1.2), color=(1.0, 0.7, 0.3), dur=9, ring_axis=(0, 0, 1),
    life=(14, 26))
hit('mega', 151, HIT_MEGA, 0.8, 34, 7.5, (0.9, 0, 0.3), color=(0.45, 0.75, 1.0), dur=12, ring_axis=(1, 0, 0), life=(14, 30))
hit('boulder', 158, BOULDER_C + V(-BOULDER_R, -0.2, 1.0), 0.6, 16, 5.0, (-0.5, 0, 0.5), color=(1.0, 0.75, 0.4), dur=8)
hit('clash3', 185, CLASH3, 0.8, 40, 8.0, (0, 0, 0.4), color=(0.6, 1.0, 0.6), dur=16, ring_axis=(1, 0, 0), life=(16, 34))
hit('blast', 193.5, CLASH3 + V(0.4, 0, 0.1), 0.9, 24, 7.0, (1.0, 0.6, 0.5), color=(0.5, 0.8, 1.0), dur=10)
G.SHOCK.append(G.Shockwave('shock_mega', 151, HIT_MEGA, 1.5, 10, (0.6, 0.85, 1.0)))
G.SHOCK.append(G.Shockwave('shock_c3a', 185, CLASH3, 2.2, 12, (0.4, 0.7, 1.0)))
G.SHOCK.append(G.Shockwave('shock_c3b', 187.5, CLASH3, 3.2, 10, (0.5, 1.0, 0.4)))
GR.add(112, (CRATER_C.x, 0, 0.03), 3.2, 16)
GR.add(151, (HIT_MEGA.x, 0, 0.03), 3.6, 16)
GR.add(185, (CLASH3.x, 0, 0.03), 5.0, 20)
GR.add(129, (cx - 0.1, 0, 0.03), 2.2, 14)

# polvo
for s0, ch, fp in ((28, AZ, 'footR'), (28, LI, 'footR'), (85.5, AZ, 'footR'), (85.5, AZ, 'footL'), (57, LI, 'footR'),
                   (77, AZ, 'footR'), (77, AZ, 'footL'), (117, LI, 'footR'), (117, LI, 'footL'), (144, AZ, 'footR'),
                   (177, AZ, 'footR'), (177, LI, 'footR')):
    p = ch.kin(s0)[fp]
    PUFFS.add(s0, (p.x, p.y, 0.08), (rp.uniform(-0.6, 0.6), rp.uniform(-0.4, 0.4), 0.35), rp.uniform(0.12, 0.2), 14)
for s0 in (85.6, 87.2):     # teletransporte
    p = LI.kin(s0 - 0.3)['hip'] if s0 < 86 else LI.kin(88)['hip']
    for k in range(5):
        PUFFS.add(s0, (p.x + rp.uniform(-0.3, 0.3), p.y + rp.uniform(-0.3, 0.3), p.z + rp.uniform(-0.6, 0.6)),
                  (rp.uniform(-0.8, 0.8), rp.uniform(-0.8, 0.8), rp.uniform(0, 0.8)), rp.uniform(0.14, 0.24), 12)
PUFFS.ring(112.2, (CRATER_C.x, 0), 16, 0.5, 4.0, 0.19, 20, rp)
PUFFS.ring(151.3, (HIT_MEGA.x, 0), 14, 0.3, 4.5, 0.18, 20, rp)
PUFFS.ring(185.3, (CLASH3.x, 0), 18, 0.4, 5.5, 0.2, 22, rp)
for i in range(14):
    p = BOULDER_C + V(rp.uniform(-1.2, 0.6), rp.uniform(-1.0, 1.0), rp.uniform(0.2, 2.2))
    PUFFS.add(158 + rp.uniform(0, 2), p, (rp.uniform(-1.5, 2.0), rp.uniform(-1.5, 1.5), rp.uniform(0, 1.2)), rp.uniform(0.15, 0.28), 22)
for i in range(8):
    a = rp.uniform(0, 2 * PI)
    PUFFS.add(129 + i * 2, (cx - 0.1 + 0.6 * math.cos(a), 0.6 * math.sin(a), 0.07), (1.4 * math.cos(a), 1.4 * math.sin(a), 0.3),
              rp.uniform(0.12, 0.22), 16)

# rocas del crater y de la roca rota
rock_pieces = []
for i in range(12):
    vs, fs = G.rock_mesh(random.Random(300 + i), 8, 6, 0.3)
    sz = rp.uniform(0.05, 0.13)
    ob = G.mesh_obj('crater_rock%d' % i, [(x * sz, y * sz, z * sz) for x, y, z in vs], fs, [M_ROCK], True)
    a = 2 * PI * i / 12 + rp.uniform(-0.2, 0.2)
    p0 = CRATER_C + V(0.7 * math.cos(a), 0.7 * math.sin(a), 0.05)
    DEB.add(ob, 112, p0, (2.5 * math.cos(a), 2.5 * math.sin(a), rp.uniform(3, 5.5)),
            (rp.uniform(-12, 12), rp.uniform(-12, 12), rp.uniform(-12, 12)), sz * 0.6, hide_before=True)
for i in range(10):
    vs, fs = G.rock_mesh(random.Random(400 + i), 8, 6, 0.3)
    sz = rp.uniform(0.05, 0.12)
    ob = G.mesh_obj('clash_rock%d' % i, [(x * sz, y * sz, z * sz) for x, y, z in vs], fs, [M_ROCK], True)
    a = 2 * PI * i / 10 + rp.uniform(-0.2, 0.2)
    p0 = Vector((CLASH3.x + 0.8 * math.cos(a), 0.8 * math.sin(a), 0.05))
    DEB.add(ob, 185.5, p0, (2.0 * math.cos(a), 2.0 * math.sin(a), rp.uniform(2, 4)),
            (rp.uniform(-12, 12), rp.uniform(-12, 12), rp.uniform(-12, 12)), sz * 0.6, hide_before=True, g=3.0)
for ob, p0, sz in CHUNKS:
    d = (p0 - BOULDER_C)
    d.z = 0
    d = d.normalized() if d.length > 1e-4 else V(1, 0, 0)
    v = d * rp.uniform(2.5, 5.5) + V(rp.uniform(0.5, 2.5), 0, rp.uniform(1.5, 5))
    DEB.add(ob, 158, p0, v, (rp.uniform(-9, 9), rp.uniform(-9, 9), rp.uniform(-9, 9)), sz * 0.5, hide_before=True)

AURA_AZ = G.Aura('aura_az', AZ, AZ_aura, (0.05, 0.35, 1.0), (0.55, 0.85, 1.0), 30, 4)
AURA_LI = G.Aura('aura_li', LI, LI_aura, (0.15, 0.85, 0.05), (0.7, 1.0, 0.4), 26, 9)
BOLTS = G.Bolts('bolt', AZ, lambda s: AZ_aura(s) if s < 158 else 0.6 * AZ_aura(s), (0.6, 0.85, 1.0), 6, 12)
BOLTS2 = G.Bolts('bolt2', LI, lambda s: 0.7 * LI_aura(s), (0.75, 1.0, 0.5), 4, 22)

# rocas que levitan durante la carga
LEV = []
rl = random.Random(9)
for i in range(10):
    vs, fs = G.uv_sphere(7, 5)
    sz = rl.uniform(0.035, 0.08)
    vs = [(x * sz * rl.uniform(0.75, 1.25), y * sz * rl.uniform(0.75, 1.25), z * sz * rl.uniform(0.6, 1.0)) for x, y, z in vs]
    LEV.append((G.mesh_obj('lev%d' % i, vs, fs, [M_ROCK], False), rl.uniform(0, 2 * PI), rl.uniform(0.5, 1.4), sz,
                rl.uniform(0.3, 1.3), rl.uniform(0, 6), rl.uniform(0, 8)))


def lev_frame(f, s):
    c = cx - 0.1
    for ob, ang, rad, sz, hmax, ph, delay in LEV:
        base = Vector((c + rad * math.cos(ang), rad * math.sin(ang) * 0.8, sz * 0.6))
        u = smooth((s - 130 - delay) / 12)
        h = u * hmax + u * 0.05 * math.sin(s * 0.4 + ph)
        if s >= 146:
            t = (s - 146) / G.FPS
            h = max(0.0, hmax + 0.8 * t - 4.9 * t * t)
            base.x += 2.2 * t
        q = Quaternion((math.sin(ph), math.cos(ph), 0.3), u * (s - 130) * 0.08 + ph)
        G.put(ob, f, base + Vector((0, 0, h)), q)


def crater_frame(f, s):
    k = smooth((s - 112) / 1.5)
    if k <= 0:
        G.hide(CRATER, f)
        for ob, a, L in CRACKS:
            G.hide(ob, f)
        return
    G.put(CRATER, f, CRATER_C + V(0, 0, 0.005), None, (1.1 * k, 0.95 * k, 0.03))
    for ob, a, L in CRACKS:
        G.put(ob, f, CRATER_C + V(0.8 * math.cos(a), 0.8 * math.sin(a), 0.01), Quaternion((0, 0, 1), a), (L * k, 1, 1))


def boulder_frame(f, s):
    if s >= 158:
        G.hide(BOULDER, f)
    else:
        G.put(BOULDER, f, (0, 0, 0))


def wind_frame(f, s):
    for i, (ob, ph, y, z, sp) in enumerate(WIND):
        u = ((f / G.FPS) * 0.45 * sp + ph) % 1.0
        x = lerp(9, -8, u)
        L = 0.9 + 0.6 * math.sin(i)
        k = math.sin(PI * u)
        G.put(ob, f, (x + ARENA.x, y, z + 0.15 * math.sin(u * 6 + i)), Quaternion((0, 1, 0), PI / 2), (0.012 * k, 0.012 * k, L * k))


def twinkle_pos(s):
    pos, tgt, lens, fst, name = camera_at(s)
    q = G.look_quat(pos, tgt)
    return pos + q @ Vector((0.2 * 30, 0.55 * 30 * 1.0, -30 * 1.8))


GLINT.add(213, 12, lambda s: twinkle_pos(s), 1.4)

# =============================================================================
# CAMARA
# =============================================================================
cam = G.make_camera()
SHOTS = [(0, 'drone'), (22, 'wide'), (33, 'orbit'), (64, 'track'), (88, 'launch'), (107, 'air'), (112, 'crater'),
         (126, 'power'), (145, 'dash'), (151, 'orbit2'), (158, 'boulder'), (168, 'wide2'), (185, 'clash'), (199, 'hero')]


def shot_at(s):
    cur = SHOTS[0]
    for sh in SHOTS:
        if s >= sh[0] - 1e-6:
            cur = sh
    return cur


def smooth_pt(fn, s, s0, n=5, step=1.5):
    acc = Vector((0, 0, 0))
    for k in range(n):
        acc += fn(max(s0, s - k * step))
    return acc / n


AIR_C = (AZ.kin(109)['hip'] + LI.kin(109)['hip']) / 2


def camera_at(s):
    s0, name = shot_at(s)
    if name == 'drone':
        t = smooth(s / 22)
        pos = V(-4.5, -9.5, 6.5).lerp(V(-0.6, -6.2, 1.45), t)
        pos = pos + V(2.5 * math.sin(t * PI) * 0.6, 0, 0)
        tgt = V(0, 0, 0.6).lerp(V(0, 0, 1.25), t)
        lens, fst = lerp(22, 30, t), 4.0
    elif name == 'wide':
        t = smooth((s - 22) / 11)
        pos = V(0, -5.6, 1.25).lerp(V(0, -4.9, 1.2), t)
        tgt = V(0, 0, 1.22)
        lens, fst = 30, 2.8
    elif name == 'orbit':
        t = smooth((s - 33) / 31)
        c = smooth_pt(lambda ss: (AZ.kin(ss)['hip'] + LI.kin(ss)['hip']) / 2, s, 33)
        th = math.radians(lerp(-100, -58, t))
        r = 3.1
        pos = V(c.x + r * math.cos(th), r * math.sin(th), 1.35)
        tgt = V(c.x, 0, 1.2)
        lens, fst = 30, 2.8
    elif name == 'track':
        c = smooth_pt(lambda ss: (AZ.kin(ss)['hip'] + LI.kin(ss)['hip']) / 2, s, 64)
        zm = max(AZ.kin(s)['hip'].z, LI.kin(s)['hip'].z) - 0.8
        pos = V(c.x, -5.4, 1.4 + 0.3 * zm)
        tgt = V(c.x, 0, 1.15 + 0.45 * zm)
        lens, fst = 28, 2.8
    elif name == 'launch':
        h = smooth_pt(lambda ss: AZ.kin(ss)['hip'], s, 88, 4, 1.0)
        pos = V(h.x + 1.3, -4.4, 0.55 + 0.5 * (h.z - 0.8))
        tgt = V(h.x + 0.2, 0, 0.5 + 0.85 * h.z)
        lens, fst = 26, 3.2
    elif name == 'air':
        t = smooth((s - 107) / 5)
        th = math.radians(lerp(-128, -84, t))
        c = smooth_pt(lambda ss: (AZ.kin(ss)['hip'] + LI.kin(ss)['hip']) / 2, s, 107, 4, 0.5)
        c = AIR_C.lerp(c, 0.7)
        pos = c + V(3.4 * math.cos(th), 3.4 * math.sin(th), -0.35)
        tgt = c + V(0, 0, 0.2)
        lens, fst = 28, 2.8
    elif name == 'crater':
        t = smooth((s - 112) / 14)
        pos = V(CRATER_C.x + 2.1, -4.0, 3.0).lerp(V(CRATER_C.x + 1.9, -3.6, 2.6), t)
        tgt = V(CRATER_C.x + 1.1, 0, 0.45)
        lens, fst = 28, 2.8
    elif name == 'power':
        t = smooth((s - 126) / 19)
        b = cx - 0.1
        pos = V(b + 0.8, -2.0, 0.42).lerp(V(b + 0.62, -1.62, 0.52), t)
        hp = AZ.kin(s)['head_pos0']
        tgt = V(b + 0.05, 0, hp.z - 0.12)
        lens, fst = 26, 2.8
    elif name == 'dash':
        m = (cx - 0.1 + land_x) / 2
        pos = V(m, -6.0, 1.3)
        tgt = V(m, 0, 1.25)
        lens, fst = 30, 4.0
    elif name == 'orbit2':
        t = smooth((s - 151) / 7)
        th = math.radians(lerp(-112, -58, t))
        c = HIT_MEGA
        r = lerp(2.6, 3.9, t)
        pos = c + V(r * math.cos(th), r * math.sin(th), lerp(0.1, 0.3, t))
        tgt = c.lerp(LI.kin(s)['neck'], t * 0.92)
        lens, fst = 30, 2.8
    elif name == 'boulder':
        t = smooth((s - 158) / 10)
        pos = V(2.4, -4.4, 1.35).lerp(V(2.7, -4.0, 1.25), t)
        tgt = V(4.4, 0.3, 1.0)
        lens, fst = 28, 2.8
    elif name == 'wide2':
        t = smooth((s - 168) / 17)
        m = mid
        pos = V(m, -6.4, 1.35).lerp(V(m, -5.6, 1.3), t)
        tgt = V(m, 0, 1.25)
        lens, fst = 28, 3.2
    elif name == 'clash':
        t = smooth((s - 185) / 14)
        th = math.radians(lerp(-95, -148, t))
        c = CLASH3
        r = lerp(2.4, 3.2, t)
        pos = c + V(r * math.cos(th), r * math.sin(th), lerp(0.05, 0.35, t))
        u = smooth((s - 193) / 6)
        tgt = c.lerp(LI.kin(min(s, 199))['hip'], u * 0.55)
        lens, fst = 28, 3.2
    else:  # hero
        t = smooth((s - 199) / 43)
        hp = AZ.kin(s)['head_pos0']
        b = AZ.kin(s)['hip']
        pos = V(b.x + 1.35, -1.95, 0.42).lerp(V(b.x + 1.1, -1.6, 0.5), t)
        tgt = V(lerp(b.x + 0.05, hp.x, 0.7), 0, hp.z - 0.05)
        lens, fst = 28, 2.4
    return pos, tgt, lens, fst, name


SHAKES = []


def add_shake(s, amp, dur):
    SHAKES.append((f_of(s), amp, dur))


for s0, amp, dur in ((33, 0.06, 16), (40, 0.01, 5), (44, 0.01, 5), (55, 0.02, 6), (59.5, 0.012, 5), (62, 0.025, 8),
                     (82, 0.025, 8), (90, 0.03, 8), (100, 0.018, 6), (103.6, 0.018, 6), (109, 0.05, 12), (112, 0.075, 18),
                     (151, 0.09, 30), (158, 0.05, 14), (185, 0.1, 40), (193.5, 0.06, 20)):
    add_shake(s0, amp, dur)


def shake_at(f, s):
    a = 0.0
    for f0, amp, dur in SHAKES:
        if f >= f0:
            t = (f - f0) / dur
            if t < 1:
                a += amp * (1 - t) ** 2
    a += 0.012 * AZ_aura(s) if 128 <= s < 151 else 0.0
    if 185 <= s < 193:
        a += 0.01
    return a


# =============================================================================
# CONSTRUIR CUADROS
# =============================================================================
POST = {'frames': [], 'fx': [], 'audio': {}}
CAMV = []
prev_shot = None
for f in range(NF):
    s = S[f]
    pos, tgt, lens, fst, name = camera_at(s)
    q = G.look_quat(pos, tgt)
    sh = shake_at(f, s)
    if sh > 0:
        q = q @ Euler((noise1(f * 1.9, 1) * sh, noise1(f * 2.3, 2) * sh, noise1(f * 1.7, 3) * sh * 0.6), 'XYZ').to_quaternion()
    G.put(cam, f, pos, q)
    cut = (name != prev_shot)
    prev_shot = name
    CAMV.append(dict(lens=lens, fstop=fst, focus=(tgt - pos).length, cut=cut, shot=name))
    s_prev = S[f - 1] if (f > 0 and not cut) else s
    sta = G.draw_char(AZ, f, s, s_prev, pos)
    stl = G.draw_char(LI, f, s, s_prev, pos)
    for b in BURSTS:
        b.frame(f, s, pos)
    for sp in SPARKS:
        sp.frame(f, s, pos)
    for sw in G.SHOCK:
        sw.frame(f, s)
    PUFFS.frame(f, s, pos)
    DEB.frame(f, s)
    GR.frame(f, s)
    AURA_AZ.frame(f, s)
    AURA_LI.frame(f, s)
    BOLTS.frame(f, s)
    BOLTS2.frame(f, s)
    GLINT.frame(f, s, pos)
    lev_frame(f, s)
    crater_frame(f, s)
    boulder_frame(f, s)
    wind_frame(f, s)
    for i, m in enumerate(MOTES):
        t = f / G.FPS
        G.put(m, f, (0.3 * t * (1 + i * 0.3) + 0.05 * math.sin(t * 1.3 + i), 0.12 * math.sin(t * 0.7 + i * 2), 0.06 * math.sin(t * 0.9 + i)))
    pts = {'AZ_head': G.project(pos, q, lens, sta['head_pos']), 'LI_head': G.project(pos, q, lens, stl['head_pos']),
           'AZ_hand': G.project(pos, q, lens, sta['handR']), 'LI_hand': G.project(pos, q, lens, stl['handR']),
           'AZ_hip': G.project(pos, q, lens, sta['hip']), 'LI_hip': G.project(pos, q, lens, stl['hip'])}
    for k, v in POST_HITS.items():
        pts[k] = G.project(pos, q, lens, v)
    POST['frames'].append(dict(f=f, s=round(s, 3), shot=name, cut=cut, pts=pts))

# --- materiales con brillo: ojos y punos ------------------------------------------
az_pupil = G.emission_socket(AZ.m_pupil)
li_pupil = G.emission_socket(LI.m_pupil)
az_hand = G.emission_socket(AZ.m_hand)
li_hand = G.emission_socket(LI.m_hand)


def per_frame(f, s):
    a = AZ_aura(s)
    l = LI_aura(s)
    az_pupil.default_value = 14.0 * a
    li_pupil.default_value = 14.0 * l
    az_hand.default_value = 0.32 + 3.0 * a * AZ.pose(s)['fist']
    li_hand.default_value = 0.28 + 3.0 * l * LI.pose(s)['fist']


G.bake_keys()
G.setup_render(args)

# =============================================================================
# FX de post y audio (cues)
# =============================================================================
fx = POST['fx']
F = f_of
fx.append(dict(type='title', f0=2, f1=15, txt='READY?', size=140, y=0.2, rot=0, cols=[[255, 255, 255], [190, 210, 255]], pop=1.2))
fx.append(dict(type='title', f0=15, f1=28, txt='FIGHT!', size=220, y=0.2, rot=-4, cols=[[255, 245, 90], [255, 70, 10]], pop=1.4))
fx.append(dict(type='title', f0=F(193.5) + 26, f1=NF, txt='K.O.!', size=300, y=0.15, rot=-6, cols=[[255, 250, 110], [255, 40, 20]], pop=1.45))
for f0, vals in ((F(33), [0.7, 0.45, 0.25, 0.1]), (F(62), [0.3, 0.15]), (F(82), [0.25, 0.1]), (F(90), [0.3, 0.12]),
                 (F(109), [0.6, 0.4, 0.2, 0.1]), (F(112), [0.5, 0.3, 0.15]), (F(151) + 2, [0.85, 0.55, 0.35, 0.2, 0.1]),
                 (F(158), [0.4, 0.2, 0.1]), (F(185) + 2, [0.9, 0.6, 0.4, 0.25, 0.12, 0.06]), (F(193.5), [0.5, 0.3, 0.15])):
    fx.append(dict(type='flash', f=f0, vals=vals))
for f0, k in ((F(33), 0.016), (F(109), 0.014), (F(112), 0.016), (F(151), 0.02), (F(185), 0.024), (F(193.5), 0.016)):
    fx.append(dict(type='chroma', f=f0, k=k, dur=10))
fx.append(dict(type='invert', f=F(151), mode=1))
fx.append(dict(type='invert', f=F(151) + 1, mode=2))
fx.append(dict(type='invert', f=F(185), mode=1))
fx.append(dict(type='invert', f=F(185) + 1, mode=3))
for a, b, pt, st, inner in ((24, 33, 'clash1', 0.9, 0.3), (65, 77, 'AZ_hip', 0.5, 0.32), (88, 101, 'AZ_hip', 0.7, 0.3),
                            (107, 112, 'axe', 0.9, 0.26), (126, 145, 'AZ_head', 0.8, 0.3), (145, 151, 'mega', 1.0, 0.24),
                            (151, 158, 'mega', 0.8, 0.26), (176, 185, 'clash3', 0.8, 0.28), (185, 198, 'clash3', 1.0, 0.24)):
    fx.append(dict(type='speed', f0=F(a), f1=F(b), pt=pt, strength=st, inner=inner, ramp=(a == 126)))
fx.append(dict(type='afterimage', f0=F(146), f1=F(151)))
fx.append(dict(type='bloom', f0=F(126), f1=F(200), amt=0.25))
for s0, txt, pt, rot, size, c0, c1 in ((33, 'BOOM!', 'clash1', -8, 200, [255, 255, 200], [255, 120, 20]),
                                      (55, 'PAM!', 'kick', 8, 130, [255, 255, 255], [255, 200, 40]),
                                      (90, 'POW!', 'launch', -10, 150, [255, 255, 255], [255, 200, 40]),
                                      (109, 'WHAM!', 'axe', 10, 180, [255, 250, 120], [255, 90, 20]),
                                      (112, 'CRASH!', 'slam', -6, 170, [255, 230, 160], [200, 90, 30]),
                                      (151, 'BOOM!!', 'mega', -8, 230, [220, 240, 255], [40, 110, 255]),
                                      (158, 'KRAK!', 'boulder', 7, 160, [255, 230, 160], [200, 90, 30]),
                                      (185, 'KA-BOOM!', 'clash3', -6, 200, [230, 255, 200], [40, 200, 30])):
    fx.append(dict(type='ono', f=F(s0) + (4 if s0 in (151, 185) else 0), txt=txt, pt=pt, rot=rot, size=size, cols=[c0, c1]))

cues = []


def cue(s, kind, **kw):
    d = dict(f=F(s), kind=kind)
    d.update(kw)
    cues.append(d)


cue(1, 'whoosh', dur=0.9, f0=300, f1=1800, gain=0.5)
cue(15, 'gong', gain=0.45)
cue(15, 'punch', gain=0.4, pitch=1.3, tail=0.1)
cue(25, 'whoosh', dur=0.35, f0=500, f1=3000, gain=0.6)
cue(33, 'boom', gain=1.0, dur=1.6)
cue(33, 'punch', gain=0.8, pitch=0.9, tail=0.3)
for s0, p in ((40, 1.3), (44, 1.2), (59.5, 1.25)):
    cue(s0 - 1, 'whoosh', dur=0.12, f0=800, f1=4000, gain=0.35)
    cue(s0, 'punch', gain=0.6, pitch=p, tail=0.05)
cue(48, 'whoosh', dur=0.15, f0=700, f1=3500, gain=0.35)
cue(51.5, 'whoosh', dur=0.15, f0=900, f1=4000, gain=0.35)
cue(55, 'punch', gain=0.8, pitch=1.0, tail=0.15)
cue(57, 'scrape', dur=0.25, gain=0.35)
cue(62, 'punch', gain=0.85, pitch=0.85, tail=0.2)
cue(65, 'whoosh', dur=0.4, f0=300, f1=1500, gain=0.5)
cue(67, 'whoosh', dur=0.35, f0=600, f1=2500, gain=0.4)
cue(77, 'punch', gain=0.3, pitch=1.2, tail=0.05)
cue(74, 'whoosh', dur=0.3, f0=500, f1=3000, gain=0.5)
cue(82, 'punch', gain=0.9, pitch=0.95, tail=0.2)
cue(83, 'scrape', dur=0.35, gain=0.45)
cue(85.6, 'teleport', gain=0.6)
cue(87.2, 'teleport', gain=0.6)
cue(90, 'punch', gain=1.0, pitch=0.9, tail=0.25)
cue(90.5, 'whoosh', dur=0.6, f0=400, f1=2000, gain=0.5)
cue(100, 'punch', gain=0.8, pitch=1.1, tail=0.1)
cue(103.6, 'punch', gain=0.8, pitch=1.0, tail=0.1)
cue(105, 'whoosh', dur=0.4, f0=300, f1=1800, gain=0.5)
cue(109, 'punch', gain=1.1, pitch=0.7, tail=0.5)
cue(109.5, 'whoosh', dur=0.5, f0=2000, f1=300, gain=0.5)
cue(112, 'boom', gain=1.0, dur=2.0)
cue(112, 'rockcrash', gain=0.7)
cue(117, 'punch', gain=0.3, pitch=1.2, tail=0.05)
cue(128, 'charge', dur=(F(146) - F(128)) / 30.0, gain=0.9)
cue(130, 'zap', dur=(F(146) - F(130)) / 30.0, gain=0.35)
cue(146, 'whoosh', dur=0.2, f0=800, f1=5000, gain=1.0)
cue(151, 'boom', gain=1.25, dur=3.0)
cue(151, 'whoosh', dur=1.0, f0=1200, f1=200, gain=0.5)
cue(158, 'rockcrash', gain=1.0)
cue(158, 'boom', gain=0.6, dur=1.2)
cue(166, 'charge', dur=(F(185) - F(166)) / 30.0, gain=0.7)
cue(168, 'zap', dur=(F(185) - F(168)) / 30.0, gain=0.3)
cue(179, 'whoosh', dur=0.25, f0=600, f1=4000, gain=0.8)
cue(185, 'boom', gain=1.3, dur=3.5)
cue(185, 'zap', dur=(F(193) - F(185)) / 30.0, gain=0.5)
cue(193.5, 'boom', gain=1.0, dur=2.0)
cue(194, 'whoosh', dur=1.2, f0=1500, f1=300, gain=0.6)
cue(213, 'twinkle', gain=0.6)
cue(201.5, 'gong', gain=0.35)
POST['audio'] = dict(cues=cues, bpm=160, music_env=[[F(107), F(112), 0.35, 0.35], [F(112), F(112) + 4, 0.35, 1.0],
                                                    [F(128), F(146), 0.85, 0.5], [F(146), F(151), 0.5, 0.0],
                                                    [F(151), F(158), 0.0, 0.0], [F(158), F(158) + 6, 0.0, 1.0],
                                                    [F(177), F(185), 1.0, 0.3], [F(185), F(193.5), 0.0, 0.0],
                                                    [F(193.5), F(193.5) + 8, 0.0, 1.0]],
                     lowpass=[[F(107), F(112)], [F(151), F(158)], [F(185), F(193.5)]])
POST['events'] = dict(names=list(POST_HITS.keys()))

os.makedirs(args.out, exist_ok=True)
with open(os.path.join(args.out, 'post.json'), 'w') as fh:
    json.dump(POST, fh)
if args.save_blend:
    import bpy
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save_blend))
if args.no_render:
    sys.exit(0)
G.render_frames(args, S, CAMV, cam, per_frame)
