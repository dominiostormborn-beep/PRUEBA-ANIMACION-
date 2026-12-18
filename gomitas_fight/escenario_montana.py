"""Escenario compartido: cima de montana al atardecer (episodios 2 y 3).

Uso:  import escenario_montana as E;  M_ROCK = E.build_world();  E.build_atmosphere()
      y en cada cuadro E.atmosphere_frame(f, s).
"""
import math, random
import gomi as G
from gomi import V, Vector, Quaternion, Euler, PI, lerp

ARENA = Vector((1.0, 0.0, 0.0))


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




MOTES = []
WIND = []


def build_atmosphere():
    global MOTES, WIND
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



def wind_frame(f, s):
    for i, (ob, ph, y, z, sp) in enumerate(WIND):
        u = ((s / G.FPS) * 0.45 * sp + ph) % 1.0
        x = lerp(9, -8, u)
        L = 0.9 + 0.6 * math.sin(i)
        k = math.sin(PI * u)
        G.put(ob, f, (x + ARENA.x, y, z + 0.15 * math.sin(u * 6 + i)), Quaternion((0, 1, 0), PI / 2), (0.012 * k, 0.012 * k, L * k))




def atmosphere_frame(f, s):
    # usa el tiempo de historia: en camara lenta el polvo y el viento tambien van lentos
    for i, m in enumerate(MOTES):
        t = s / G.FPS
        G.put(m, f, (0.3 * t * (1 + i * 0.3) + 0.05 * math.sin(t * 1.3 + i), 0.12 * math.sin(t * 0.7 + i * 2), 0.06 * math.sin(t * 0.9 + i)))
    wind_frame(f, s)
