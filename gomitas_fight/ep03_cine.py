#!/usr/bin/env python3
"""
Episodio 3 - "El duelo" (40 s, estilo pelicula / anime)
Azul (gomita azul, bufanda roja) vs Lima (gomita verde ninja), en la cima de la montana del episodio 2.

Edicion (segundos):
  0-1.5   gancho: golpe final en camara lenta extrema, corte a negro
  1.5-4   toma aerea + titulo
  4-10    presentacion de Azul (travelling lateral, plano bajo, primer plano + nombre)
  10-16   presentacion de Lima (igual desde el otro lado, truena los nudillos + nombre)
  16-20   frente a frente, cortes de ojos, pantalla VS
  20-22   corren y chocan punos (camara lenta en el contacto)
  22-33   intercambio de golpes (camara lenta en una preparacion y en un impacto)
  33-37   golpe final (preparacion lenta, primer plano extremo, impact frame, sale volando)
  37-40   perdedor en el suelo, ganador posando, K.O.

  python3 ep03_cine.py --out prev --res 0.25 --samples 8
"""
import json, math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gomi as G
from gomi import V, Vector, Quaternion, Matrix, Euler, PI, smooth, lerp, clamp, EASE, noise1
import escenario_montana as E

args = G.std_args(exposure=-0.45)
scene = G.init_scene()
TAU = 2 * PI

# =============================================================================
# EDICION: planos -> cuadros de salida -> tiempo de historia
# (los tramos lentos se renderizan cuadro por cuadro con la pose interpolada:
#  camara lenta real, no cuadros repetidos)
# =============================================================================
S_FIN = 878.0      # contacto del golpe final
S_CL = 580.0       # choque de punos
S_B3 = 716.0       # gancho ascendente de Lima (preparacion en camara lenta)
S_B5 = 812.0       # golpe de Azul (impacto en camara lenta)

EDIT = [  # (plano, [(s0, s1, cuadros), ...])
    ('hook', [(875.5, 879.2, 37)]),
    ('black', [(879.2, 879.2, 8)]),
    ('aerial', [(0, 75, 75)]),
    ('az_track', [(75, 165, 90)]),
    ('az_low', [(165, 210, 45)]),
    ('az_face', [(210, 255, 45)]),
    ('li_track', [(255, 345, 90)]),
    ('li_low', [(345, 390, 45)]),
    ('li_face', [(390, 435, 45)]),
    ('fo_wide', [(435, 475, 40)]),
    ('eyes_az', [(475, 485, 10)]),
    ('eyes_li', [(485, 495, 10)]),
    ('eyes_az2', [(495, 502, 7)]),
    ('eyes_li2', [(502, 509, 7)]),
    ('vs', [(509, 555, 46)]),
    ('run', [(555, 577, 22)]),
    ('clash', [(577, 583, 24), (583, 597, 14)]),
    ('side_a', [(597, 640, 43)]),
    ('li_attack', [(640, 690, 50)]),
    ('windup', [(690, 700, 10), (700, 712, 60), (712, 716, 4)]),
    ('side_wide', [(716, 750, 34)]),
    ('side_b', [(750, 790, 40)]),
    ('hook_close', [(790, 810, 20)]),
    ('impact', [(810, 818, 40), (818, 822, 4)]),
    ('side_wide2', [(822, 847, 25)]),
    ('final_a', [(847, 859, 12)]),
    ('final_windup', [(859, 872, 39)]),
    ('extreme', [(872, 878, 24), (878, 878, 3)]),
    ('flight', [(878, 920, 42)]),
    ('loser', [(920, 960, 40)]),
    ('winner', [(960, 1010, 50)]),
]
S, SHOT, U, SHOT_F0 = [], [], [], {}
for name, segs in EDIT:
    n_tot = sum(n for _, _, n in segs)
    SHOT_F0[name] = len(S)
    k = 0
    for a, b, n in segs:
        for i in range(n):
            S.append(a + (b - a) * i / n)
            SHOT.append(name)
            U.append(k / max(1, n_tot - 1))
            k += 1
G.NF = NF = len(S)
assert NF == 1200, NF
MAIN0 = SHOT_F0['aerial']
BLACK = set(range(SHOT_F0['black'], MAIN0))


def F(s):
    """cuadro de salida de la secuencia principal (sin el gancho) donde ocurre el tiempo de historia s."""
    for i in range(MAIN0, NF):
        if S[i] >= s - 1e-6:
            return i
    return NF - 1


def FH(s):
    """cuadro dentro del gancho."""
    for i in range(0, MAIN0):
        if S[i] >= s - 1e-6:
            return i
    return MAIN0 - 1


SECTIONS = [('0 gancho', 0, 45), ('1 toma aerea', 45, 120), ('2 presentacion Azul', 120, 300),
            ('3 presentacion Lima', 300, 480), ('4 frente a frente + VS', 480, 600), ('5 carrera y choque', 600, 660),
            ('6 intercambio', 660, 990), ('7 golpe final', 990, 1110), ('8 K.O.', 1110, 1200)]

G.HAZE.update(color=(1.0, 0.6, 0.52), dist=95.0, strength=0.6)
M_ROCK = E.build_world()
E.build_atmosphere()
ARENA = E.ARENA

# polvo que arrastra el viento (sabanas de polvo pegadas al suelo)
m_dust, _ = G.mat_emit('dust', (1.0, 0.78, 0.6), 0.55, transparency=0.82)
DUST = []
rd = random.Random(21)
for i in range(34):
    vs, fs = G.ellipsoid(1, 1, 1, 14, 8)
    ob = G.no_shadow(G.mesh_obj('dust%d' % i, vs, fs, [m_dust], True))
    DUST.append((ob, rd.uniform(-9, 11), rd.uniform(-7, 9), rd.uniform(0.6, 1.8), rd.uniform(0.05, 0.25), rd.uniform(0, 6)))
WIND_V = Vector((-0.9, 1.6, 0))   # m/s


def dust_frame(f, s):
    t = s / G.FPS
    for ob, x0, y0, L, zz, ph in DUST:
        x = (x0 + WIND_V.x * t * 1.2 + 10) % 21 - 10 + ARENA.x
        y = (y0 + WIND_V.y * t * 1.2 + 8) % 17 - 8
        k = 0.5 + 0.5 * math.sin(t * 0.9 + ph)
        q = Quaternion((0, 0, 1), math.atan2(WIND_V.y, WIND_V.x))
        G.put(ob, f, (x, y, zz + 0.05), q, (L * (0.7 + 0.3 * k), 0.35 * L, 0.06 + 0.05 * k))


# =============================================================================
# PERSONAJES (los del episodio 2)
# =============================================================================
AZ = G.Char('azul', (0.02, 0.3, 1.0), emit=0.32, eye_glow=(0.5, 0.85, 1.0))
LI = G.Char('lima', (0.3, 0.92, 0.02), emit=0.28, eye_glow=(0.6, 1.0, 0.3))
M_SCARF = G.mat_principled('scarf', (0.85, 0.01, 0.02), rough=0.55, sss=0.2)
M_WB = G.mat_principled('wrist', (0.92, 0.92, 0.9), rough=0.6)
M_BAND = G.mat_principled('band', (0.03, 0.04, 0.12), rough=0.5, coat=0.3)
M_PLATE = G.mat_principled('plate', (0.75, 0.78, 0.82), rough=0.18, metal=1.0)
AZ.add_neck_wrap(M_SCARF, flap=False)
AZ.add_scarf(M_SCARF, n=15, seglen=0.1, width=0.13)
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
GUARD = dict(hR=(0.22, -0.05, 0.3), hL=(0.24, 0.06, 0.33), crouch=0.2, lean=0.25, head=(0.2, 0, 0))
CROSSED = dict(hR=(0.2, 0.12, 0.04), hL=(0.23, -0.12, 0.07), crouch=0.03, lean=-0.03, fR=(0.0, -0.15, 0.065),
               fL=(0.02, 0.15, 0.065))
STAND = dict(crouch=0.03, lean=-0.03, hR=(0.03, -0.17, -0.57), hL=(0.03, 0.17, -0.57), fR=(0.0, -0.13, 0.065),
             fL=(0.03, 0.13, 0.065), lean_side=0.0)
STEPS = []     # (s, quien, fuerza) para el sonido de pasos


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


def kpos(ch, s):
    return Vector([k for k in ch.keys if abs(k[0] - s) < 1e-6][0][1]['pos'])


def walk(ch, s0, s1, x0, x1, nsteps, lift=0.09, arms=0.15, crouch=0.05, bob=0.03, lean=0.0, run=False, gain=0.5):
    """Caminata/carrera procedural: pies plantados (no patinan), brazos opuestos, rebote de cadera."""
    T = (s1 - s0) / nsteps
    L = abs(x1 - x0) / nsteps
    first = 'R'
    for k in range(2 * nsteps + 1):
        t = s0 + k * T / 2
        x = x0 + (x1 - x0) * k / (2 * nsteps)
        j, half = k // 2, k % 2
        sw = first if j % 2 == 0 else ('L' if first == 'R' else 'R')       # pie que avanza en el paso j
        pl = 'L' if sw == 'R' else 'R'
        fx = {}
        fz = {'R': 0.065, 'L': 0.065}
        if half == 0:
            if j == 0:
                fx = {'R': 0.0, 'L': 0.0}
            else:
                prev_sw = first if (j - 1) % 2 == 0 else ('L' if first == 'R' else 'R')
                prev_pl = 'L' if prev_sw == 'R' else 'R'
                fx[prev_sw] = L / 2
                fx[prev_pl] = -L / 2
                STEPS.append((t, ch.name, gain))
        else:
            st0 = -L / 2 if j > 0 else 0.0
            fx[sw] = (st0 + L / 2) / 2
            fz[sw] = 0.065 + lift
            fx[pl] = ((L / 2 if j > 0 else 0.0) - L / 2) / 2
        kw = dict(fR=(fx['R'], -0.12, fz['R']), fL=(fx['L'], 0.12, fz['L']),
                  crouch=crouch + (bob if half == 0 and j > 0 else 0.0), lean=lean, pos=(x, 0, 0.04 if (run and half) else 0))
        if run:
            a = 1.0 if (half == 0 and j > 0) else 0.0
            sgn = 1 if (half == 0 and j > 0 and fx['R'] > 0) else -1
            kw['hR'] = (0.1 - sgn * 0.25 * a, -0.16, -0.12 + 0.12 * a * (sgn < 0))
            kw['hL'] = (0.1 + sgn * 0.25 * a, 0.16, -0.12 + 0.12 * a * (sgn > 0))
        else:
            if half == 0 and j > 0:
                fwd_R = fx['R'] > 0
                kw['hR'] = (0.03 + (-arms if fwd_R else arms), -0.17, -0.55)
                kw['hL'] = (0.03 + (arms if fwd_R else -arms), 0.17, -0.55)
            else:
                kw['hR'] = (0.03, -0.17, -0.57)
                kw['hL'] = (0.03, 0.17, -0.57)
        ch.key(t, 'p', **kw)
    return s1


# ---------------- AZUL: llega caminando -------------------------------------------------
AZ.keyp(0, STAND, pos=(-7.0, 0, 0), yaw=0.0, pitch=0.0, brow=0.55, mouth='frown', eye=0.88, look=(0, 0), head=(0, 0, 0),
        vis=1.0, fist=0.0)
walk(AZ, 2, 205, -7.0, -1.5, 13, lift=0.08, arms=0.14, crouch=0.04, bob=0.025, lean=-0.02)
AZ.keyp(210, STAND, pos=(-1.5, 0, 0))
AZ.key(218, 'io', head=(0.12, 0, 0), look=(-0.45, 0.15), brow=0.75)
AZ.key(226, 'o', mouth='smirk', brow=0.85, brow_h=0.25, eye=0.8)
AZ.key(250, head=(0.1, 0, 0.04))
AZ.keyp(266, CROSSED, 'io', pos=(-1.5, 0, 0), head=(0, 0, 0), look=(0, 0), eye=0.9, brow=0.6, brow_h=0.0)
AZ.key(435, pos=(-1.5, 0, 0))
# frente a frente
AZ.keyp(446, STANCE, 'io', pos=(-1.5, 0, 0), mouth='frown', brow=0.85, fist=1.0)
AZ.key(470, eye=0.62, brow=1.0)
AZ.key(500, eye=0.55)
AZ.keyp(545, CHARGE, pos=(-1.5, 0, 0), crouch=0.3, lean=0.35, mouth='grit')
AZ.key(552, pos=(-1.5, 0, 0))

# ---------------- LIMA: espera con brazos cruzados y luego llega ---------------------------
LI.keyp(0, CROSSED, pos=(8.2, 0, 0), yaw=PI, pitch=0.0, brow=0.6, mouth='smirk', eye=0.85, head=(0, 0, 0), vis=1.0,
        fist=0.0, look=(0, 0))
LI.key(246, pos=(8.2, 0, 0))
LI.keyp(253, STAND, pos=(8.2, 0, 0), mouth='frown')
walk(LI, 255, 385, 8.2, 3.5, 9, lift=0.1, arms=0.16, crouch=0.07, bob=0.035, lean=0.06)
LI.keyp(390, STAND, pos=(3.5, 0, 0), crouch=0.06, lean=0.08)
# truena los nudillos + cuello
LI.key(396, 'io', hR=(0.25, 0.0, 0.06), hL=(0.25, 0.02, 0.1), head=(0.15, 0, 0), mouth='grit', brow=1.0, eye=0.75)
LI.key(400, 'o', hR=(0.27, 0.03, 0.09), hL=(0.23, -0.01, 0.07))
LI.key(403, hR=(0.25, 0.0, 0.06), hL=(0.25, 0.02, 0.1))
LI.key(407, 'o', hR=(0.23, 0.01, 0.07), hL=(0.27, -0.02, 0.1))
LI.key(411, hR=(0.25, 0.0, 0.06), hL=(0.25, 0.02, 0.1))
LI.key(416, 'io', head=(0.05, 0, 0.38), look=(0.4, 0.1))
LI.key(419, 'o', head=(0.05, 0, 0.42))
LI.key(424, 'io', head=(0.05, 0, -0.36))
LI.key(427, 'o', head=(0.05, 0, -0.4))
LI.key(432, 'io', head=(0.1, 0, 0), mouth='smirk', brow=0.9, look=(0.45, 0.1), eye=0.8,
       hR=(0.1, -0.16, -0.45), hL=(0.1, 0.16, -0.45))
LI.keyp(446, NINJA, 'io', pos=(3.5, 0, 0), mouth='frown', head=(0, 0, 0), look=(0, 0), fist=1.0)
LI.key(470, eye=0.6, brow=1.0)
LI.key(500, eye=0.55)
LI.keyp(545, CHARGE, pos=(3.5, 0, 0), crouch=0.3, lean=0.35, mouth='grit')
LI.key(552, pos=(3.5, 0, 0))

# ---------------- carrera y choque de punos --------------------------------------------------
walk(AZ, 553, 575, -1.5, 0.05, 4, lift=0.16, crouch=0.2, bob=0.04, lean=0.48, run=True, gain=0.8)
walk(LI, 553, 575, 3.5, 1.95, 4, lift=0.16, crouch=0.2, bob=0.04, lean=0.48, run=True, gain=0.8)
AZ.keyp(S_CL, PUNCH, 'o', pos=(0.4, 0, 0), mouth='open', mouth_amt=1.25)
LI.keyp(S_CL, PUNCH, 'o', pos=(1.6, 0, 0), mouth='open', mouth_amt=1.25)
align(AZ, S_CL, 'handR', V(ARENA.x - 0.085, 0, 0))
align(LI, S_CL, 'handR', V(ARENA.x + 0.085, 0, 0))
CLASH = (AZ.kin(S_CL)['handR'] + LI.kin(S_CL)['handR']) / 2
a0 = kpos(AZ, S_CL).x
l0 = kpos(LI, S_CL).x
AZ.key(583, tremble=1.2)
LI.key(583, tremble=1.2)
AZ.keyp(590, STANCE, 'o', pos=(a0 - 0.35, 0, 0), crouch=0.3, lean=0.2, fR=(-0.45, -0.15, 0.065), tremble=0.0, mouth='grit')
LI.keyp(590, NINJA, 'o', pos=(l0 + 0.35, 0, 0), crouch=0.34, lean=0.25, fR=(-0.45, -0.16, 0.065), tremble=0.0, mouth='grit')
AX = a0 - 0.3      # posiciones de pelea
LX = l0 + 0.3
AZ.keyp(597, STANCE, pos=(AX, 0, 0))
LI.keyp(597, NINJA, pos=(LX, 0, 0))

# ---------------- intercambio 1: jab, jab (bloqueados) y recto que conecta ---------------------
AZ.key(600, pos=(AX + 0.12, 0, 0), hL=(0.2, 0.08, 0.2))
AZ.key(603, 'o', hL=(0.6, 0.04, 0.26), lean=0.22)
AZ.key(606, hL=(0.28, 0.07, 0.12), lean=0.12)
AZ.key(609, 'o', hL=(0.6, 0.04, 0.27), lean=0.24, pos=(AX + 0.2, 0, 0))
AZ.key(612, hL=(0.25, 0.07, 0.12), hR=(-0.12, -0.2, 0.12), yaw=0.3, lean=0.1)
AZ.key(616, 'oo', hR=(0.64, 0.0, 0.27), yaw=-0.25, lean=0.32, pos=(AX + 0.3, 0, 0), mouth='open', mouth_amt=0.9)
LI.keyp(601, GUARD, pos=(LX, 0, 0), yaw=PI)
LI.key(604, 'o', head=(0.3, 0, 0), pos=(LX + 0.05, 0, 0))
LI.key(606, head=(0.2, 0, 0))
LI.key(610, 'o', head=(0.3, 0, 0), pos=(LX + 0.1, 0, 0))
LI.key(613, hR=(0.3, -0.1, 0.05), hL=(0.22, 0.08, 0.15), head=(0.05, 0, 0), crouch=0.16)
LI.key(616, pos=(LX + 0.1, 0, 0))
align(AZ, 616, 'handR', LI.evaluate(616)['head_pos'] - V(G.HA + 0.05, 0, 0), 'x')
HIT_CROSS = AZ.kin(616)['handR']
LI.key(619, 'o', head=(-0.5, -0.25, 0.1), lean=-0.25, pos=(LX + 0.35, 0, 0), eye=0.25, mouth='open', mouth_amt=0.8,
       hR=(0.1, -0.3, -0.2), hL=(0.1, 0.3, -0.15))
LI.key(626, head=(0, 0, 0), lean=0.1, eye=0.8, mouth='grit')
LI.keyp(633, NINJA, pos=(LX + 0.2, 0, 0), brow=1.0)
AZ.keyp(622, STANCE, pos=(AX + 0.15, 0, 0), yaw=0.0, mouth='frown')
AZ.key(634, pos=(AX + 0.05, 0, 0))

# ---------------- intercambio 2: Lima al cuerpo + patada alta bloqueada ------------------------
LI.key(640, pos=(LX + 0.05, 0, 0), crouch=0.3, hR=(-0.05, -0.2, -0.05))
LI.key(645, 'oo', hR=(0.58, 0.0, -0.08), lean=0.45, crouch=0.32, mouth='open', mouth_amt=0.8, pos=(LX - 0.15, 0, 0))
ast = AZ.kin(645)
align(LI, 645, 'handR', (ast['hip'] + ast['neck']) / 2 + V(0.1, 0, 0), 'x')
HIT_BODY = LI.kin(645)['handR']
AZ.key(645, pos=(AX + 0.05, 0, 0))
AZ.key(649, 'o', lean=0.55, crouch=0.32, head=(0.35, 0, 0), eye=0.2, mouth='open', mouth_amt=0.6, pos=(AX - 0.08, 0, 0),
       hR=(0.2, -0.05, -0.2), hL=(0.2, 0.05, -0.18))
AZ.key(654, lean=0.2, crouch=0.2, head=(0, 0, 0), eye=0.9, mouth='grit', hR=(0.16, -0.05, 0.42), hL=(0.28, 0.07, 0.12))
LI.key(650, hR=(0.15, -0.15, 0.0), lean=0.2, crouch=0.22, fR=(-0.1, -0.12, 0.25), pos=(LX - 0.05, 0, 0))
LI.key(654, fR=(0.2, -0.1, 0.55), lean=-0.15, yaw=PI + 0.35)
LI.key(658, 'oo', fR=(0.72, 0.02, 0.98), lean=-0.38, yaw=PI + 0.15, hR=(-0.1, -0.3, 0.2), hL=(0.1, 0.3, 0.25),
       mouth='open', mouth_amt=1.0)
align(LI, 658, 'footR', AZ.kin(658)['handR'] + V(0.07, 0, 0), 'x')
HIT_KICK = LI.kin(658)['footR']
AZ.key(658, pos=(AX - 0.08, 0, 0))
AZ.key(664, 'o', pos=(AX - 0.45, 0, 0), crouch=0.3, lean=0.15, fR=(-0.5, -0.14, 0.065))
lx658 = kpos(LI, 658).x
LI.key(662, fR=(0.3, -0.12, 0.35), lean=0.0)
LI.keyp(668, NINJA, pos=(lx658 + 0.15, 0, 0), yaw=PI, mouth='smirk')
AZ.keyp(672, STANCE, pos=(AX - 0.4, 0, 0), mouth='frown', brow=1.0)
AZ.key(690, pos=(AX - 0.3, 0, 0))

# ---------------- intercambio 3: Lima carga (camara lenta) y gancho ascendente ------------------
LX3 = lx658 + 0.15
LI.key(680, pos=(LX3, 0, 0))
LI.key(692, 'io', crouch=0.42, lean=0.42, hR=(-0.3, -0.22, -0.2), hL=(0.3, 0.1, 0.08), fR=(-0.5, -0.14, 0.065),
       fL=(0.35, 0.12, 0.065), mouth='grit', eye=0.65, brow=1.0, pos=(LX3 + 0.05, 0, 0), fist=1.0)
LI.key(706, crouch=0.46, lean=0.46, hR=(-0.34, -0.24, -0.22), tremble=0.8)
LI.key(712, tremble=0.0, pos=(LX3 + 0.05, 0, 0))
LI.keyp(714, DASH, 'l', pos=(LX3 - 0.5, 0, 0.05))
LI.key(S_B3, 'oo', hR=(0.38, 0.0, 0.62), crouch=0.05, lean=0.0, fR=(-0.3, -0.14, 0.2), fL=(0.25, 0.12, 0.065),
       pos=(LX3 - 0.75, 0, 0.12), mouth='open', mouth_amt=1.3)
AZ.key(712, pos=(AX - 0.3, 0, 0), eye=1.3, mouth='open', mouth_amt=0.4)
AZ.key(S_B3, pos=(AX - 0.3, 0, 0))
align(LI, S_B3, 'handR', AZ.evaluate(S_B3)['head_pos'] + V(0.08, 0, -0.18), 'x')
HIT_UPPER = LI.kin(S_B3)['handR']
ax = AX - 0.3
AZ.key(721, 'o', pos=(ax - 0.6, 0, 0.75), pitch=-0.8, head=(-0.5, 0, 0), eye=0.2, mouth='open', mouth_amt=0.9,
       hR=(0.0, -0.35, 0.25), hL=(0.0, 0.35, 0.3), fR=(0.3, -0.12, 0.3), fL=(0.25, 0.12, 0.4))
AZ.key(727, pos=(ax - 1.4, 0, 0.35), pitch=-0.35, head=(0.1, 0, 0), eye=0.8, mouth='grit')
AZ.key(730, 'o', pos=(ax - 1.65, 0, 0), pitch=0.0, crouch=0.46, lean=0.45, hL=(0.33, 0.25, -0.62), hR=(0.0, -0.35, 0.0),
       fR=(-0.5, -0.15, 0.065), fL=(0.3, 0.13, 0.065))
AZ.key(740, pos=(ax - 2.05, 0, 0))
AZ.key(744, 'io', crouch=0.2, lean=0.15, hL=(0.28, 0.07, 0.1), hR=(0.24, -0.05, 0.4), head=(0.05, 0.25, 0))
AZ.key(748, hR=(0.2, -0.17, 0.1), head=(0, 0, 0), mouth='smirk', brow=0.9, eye=0.8)
LI.key(721, hR=(0.25, -0.05, 0.55), crouch=0.08, pos=(LX3 - 0.8, 0, 0))
LI.keyp(730, NINJA, pos=(LX3 - 0.6, 0, 0), mouth='smirk')
LI.key(745, pos=(LX3 - 0.55, 0, 0), mouth='frown', fist=1.0)

# ---------------- intercambio 4: Azul arremete con rafaga --------------------------------------------
axs = ax - 2.05
LX4 = LX3 - 0.55
AZ.keyp(752, CHARGE, pos=(axs, 0, 0), mouth='grit')
AZ.keyp(756, DASH, 'l', pos=(lerp(axs, LX4 - 1.05, 0.6), 0, 0.05))
AZ.keyp(758, STANCE, 'o', pos=(LX4 - 1.0, 0, 0), lean=0.2)
pl = (LX4 - 1.0)
for i, s0 in enumerate((760, 763, 766, 769, 772)):
    hand = 'hL' if i % 2 == 0 else 'hR'
    other = 'hR' if i % 2 == 0 else 'hL'
    kw = {hand: (0.62, 0.04 if hand == 'hL' else -0.02, 0.24 + 0.02 * i), other: (0.2, -0.1 if other == 'hR' else 0.08, 0.15)}
    AZ.key(s0 - 1.3, **{hand: (0.15, 0.06 if hand == 'hL' else -0.06, 0.18)})
    AZ.key(s0, 'o', lean=0.3, yaw=(0.18 if hand == 'hR' else -0.12) * -1, pos=(pl + 0.06 * i, 0, 0), **kw)
AZ.key(775, yaw=0.0, lean=0.15, hR=(0.2, -0.1, 0.1), hL=(0.25, 0.08, 0.15))
LI.keyp(758, GUARD, pos=(LX4, 0, 0), yaw=PI)
for i, s0 in enumerate((760, 763, 766)):
    LI.key(s0, 'o', head=(0.32, 0, 0), pos=(LX4 + 0.04 * (i + 1), 0, 0))
    LI.key(s0 + 1.5, head=(0.2, 0, 0))
LI.key(768, hR=(0.3, -0.2, 0.0), hL=(0.3, 0.2, 0.05), head=(0.0, 0, 0))
LI.key(769, 'o', head=(-0.4, 0.2, 0), pos=(LX4 + 0.25, 0, 0), eye=0.3, mouth='open', mouth_amt=0.7)
LI.key(772, 'o', head=(-0.45, -0.25, 0), pos=(LX4 + 0.38, 0, 0), lean=-0.2)
LI.key(780, head=(0, 0, 0), lean=0.15, pos=(LX4 + 0.55, 0, 0), eye=0.8, mouth='grit', crouch=0.25,
       hR=(0.15, -0.15, 0.0), hL=(0.3, 0.06, 0.1))
for s0 in (769, 772):
    align(AZ, s0, 'handR' if s0 == 769 else 'handL', LI.evaluate(s0 - 0.01)['head_pos'] - V(G.HA + 0.02, 0, 0), 'x')
HIT_FL1 = AZ.kin(769)['handR']
HIT_FL2 = AZ.kin(772)['handL']

# ---------------- intercambio 5: gancho de Azul (impacto en camara lenta) -------------------------
LX5 = LX4 + 0.55
apx = kpos(AZ, 772).x
AZ.key(784, pos=(apx + 0.1, 0, 0))
AZ.key(796, 'io', yaw=0.75, hR=(-0.22, -0.32, 0.22), hL=(0.25, 0.1, 0.2), lean=0.15, crouch=0.24, mouth='grit',
       fist=1.0, pos=(apx + 0.15, 0, 0))
AZ.key(806, yaw=0.85, tremble=0.6)
AZ.key(809, tremble=0.0, pos=(apx + 0.25, 0, 0))
AZ.key(S_B5, 'oo', yaw=-0.55, hR=(0.48, 0.22, 0.32), lean=0.32, crouch=0.16, pos=(apx + 0.4, 0, 0), mouth='open',
       mouth_amt=1.2, fR=(-0.5, -0.14, 0.065), fL=(0.4, 0.12, 0.065))
LI.key(806, pos=(LX5, 0, 0), eye=1.25, mouth='open', mouth_amt=0.4)
LI.key(S_B5, pos=(LX5, 0, 0))
align(AZ, S_B5, 'handR', LI.evaluate(S_B5)['head_pos'] - V(G.HA - 0.02, 0, 0), 'x')
HIT_HOOK = AZ.kin(S_B5)['handR']
LI.key(816, 'o', head=(-0.2, -0.65, 0.25), pos=(LX5 + 0.25, 0.05, 0.05), lean=-0.3, eye=0.2, mouth='open', mouth_amt=1.0,
       hR=(0.1, -0.4, 0.1), hL=(0.1, 0.4, 0.15))
LI.key(822, 'o', pos=(LX5 + 1.0, 0.1, 0.55), pitch=-0.9, yaw=PI + 0.6, fR=(0.35, -0.12, 0.3), fL=(0.4, 0.12, 0.45))
LI.key(828, pos=(LX5 + 1.6, 0.1, 0.2), pitch=-0.4, yaw=PI + 0.2, head=(0.1, 0, 0), eye=0.7)
LI.key(831, 'o', pos=(LX5 + 1.75, 0.1, 0), pitch=0.0, yaw=PI, crouch=0.46, lean=0.45, hL=(0.33, 0.25, -0.62),
       hR=(0.0, -0.35, 0.0), fR=(-0.5, -0.15, 0.065), fL=(0.3, 0.13, 0.065), mouth='grit', eye=0.8, brow=1.0)
LI.key(837, pos=(LX5 + 2.05, 0.1, 0))
LI.keyp(843, NINJA, pos=(LX5 + 2.05, 0.1, 0), brow=1.0, eye=0.65, mouth='grit', fist=1.0, tremble=0.7)
AZ.key(818, 'o', yaw=-0.7, hR=(0.3, 0.3, 0.45), lean=0.2)
AZ.keyp(830, STANCE, pos=(apx + 0.45, 0, 0), yaw=0.0, mouth='frown', brow=1.0, fist=1.0)
AZ.key(845, pos=(apx + 0.45, 0, 0), eye=0.6)

# ---------------- golpe final ---------------------------------------------------------------------
LXF = LX5 + 2.05
AXF = apx + 0.45
LI.key(847, tremble=0.0)
walk(LI, 848, 856, LXF, AXF + 1.2, 2, lift=0.15, crouch=0.2, bob=0.04, lean=0.48, run=True, gain=0.8)
LI.keyp(859, PUNCH, 'o', pos=(AXF + 0.95, 0, 0.03), hR=(0.64, 0.0, 0.34), lean=0.42, mouth='open', mouth_amt=1.3,
        eye=1.1)
LI.key(872, pos=(AXF + 0.82, 0, 0.02), hR=(0.65, 0.0, 0.36), lean=0.48, eye=1.5, pupil=0.55, mouth='open', mouth_amt=0.9,
       brow=-0.7, fist=0.0)
LI.key(S_FIN, pos=(AXF + 0.78, 0, 0.02))
AZ.key(852, pos=(AXF, 0, 0))
AZ.key(858, 'o', crouch=0.46, lean=0.42, head=(0.3, 0, 0), hR=(-0.28, -0.24, -0.15), hL=(0.22, 0.12, 0.05),
       pos=(AXF + 0.05, 0, 0), mouth='grit', eye=0.7, brow=1.0, fist=1.0, fR=(-0.45, -0.15, 0.065), fL=(0.35, 0.13, 0.065))
AZ.key(870, hR=(-0.32, -0.26, -0.2), crouch=0.48, tremble=0.7, head=(-0.15, 0, 0), eye=0.55)
AZ.key(874, tremble=0.0, pos=(AXF + 0.08, 0, 0))
AZ.key(S_FIN, 'oo', crouch=0.02, lean=0.28, hR=(0.52, 0.0, 0.72), hL=(0.0, 0.2, -0.2), head=(-0.2, 0, 0),
       fR=(-0.42, -0.14, 0.065), fL=(0.35, 0.12, 0.065), pos=(AXF + 0.25, 0, 0.04), mouth='open', mouth_amt=1.5, eye=0.9)
align(AZ, S_FIN, 'handR', LI.evaluate(S_FIN)['head_pos'] + V(-0.12, 0, -0.16), 'x')
HIT_FIN = AZ.kin(S_FIN)['handR']
lf = kpos(LI, S_FIN)
LI.key(881, 'o', pos=tuple(lf + V(0.5, 0, 0.6)), pitch=-1.0, head=(-0.6, 0, 0.2), eye=0.2, mouth='open', mouth_amt=1.3,
       hR=(0.3, -0.35, 0.4), hL=(0.35, 0.35, 0.35), fR=(0.4, -0.12, 0.35), fL=(0.5, 0.14, 0.5), lean=0.0, crouch=0.1)
LI.key(890, 'l', pos=tuple(lf + V(2.0, 0, 2.3)), pitch=-3.4, roll=0.3)
LI.key(898, 'l', pos=tuple(lf + V(3.4, 0, 2.2)), pitch=-6.2, roll=0.5)
LI.key(904, 'i2', pos=tuple(lf + V(4.4, 0, 0.0)), pitch=-7.6, roll=0.2, head=(0, 0, 0))
LI.key(907, 'o', pos=tuple(lf + V(4.8, 0, 0.3)), pitch=-7.85)
LI.key(910, 'i2', pos=tuple(lf + V(5.2, 0, -0.62)), pitch=-TAU - 1.5, roll=0.0)
LI.key(918, 'o', pos=tuple(lf + V(5.75, 0, -0.68)), hR=(0.25, -0.4, -0.2), hL=(0.25, 0.4, -0.1), fR=(0.15, -0.2, 0.1),
       fL=(0.1, 0.2, 0.1), xeyes=1.0, mouth='open', mouth_amt=0.6, eye=1.0)
LI.key(950, tremble=0.0)
LI.key(956, tremble=1.5)
LI.key(962, tremble=0.0)
LI.key(1010)
AZ.key(884, 'o', hR=(0.35, -0.05, 0.75), crouch=0.05, lean=0.15, pos=(AXF + 0.35, 0, 0), head=(0, 0, 0), mouth='grit')
AZ.keyp(900, STAND, 'io', pos=(AXF + 0.35, 0, 0), mouth='frown', brow=0.8, eye=0.85, fist=1.0)
AZ.key(955, pos=(AXF + 0.35, 0, 0))
AZ.key(966, 'io', hR=(0.08, -0.12, 0.62), hL=(0.02, 0.28, -0.3), head=(-0.15, 0, 0), mouth='smirk', brow=0.8,
       look=(-0.3, 0.2), crouch=0.0, lean=-0.06)
AZ.key(1010, hR=(0.08, -0.12, 0.64))

AZ.blinks = [40, 120, 190, 240, 300, 360, 420, 640, 750, 900, 980]
LI.blinks = [30, 100, 180, 260, 330, 440, 680, 790]
AZ.jiggles = [(S_CL, 0.08, 'x'), (649, 0.12, 'x'), (S_B3, 0.3, 'z'), (730, 0.12, 'z'), (S_FIN, 0.1, 'x'), (870, 0.03, 'x')]
LI.jiggles = [(S_CL, 0.08, 'x'), (616, 0.28, 'x'), (604, 0.04, 'x'), (610, 0.04, 'x'), (769, 0.18, 'x'), (772, 0.2, 'x'),
              (S_B5, 0.5, 'x'), (831, 0.12, 'z'), (S_FIN, 0.55, 'z'), (904, 0.3, 'z'), (910, 0.25, 'z')]


def AZ_aura(s):
    return 0.6 * smooth((s - 790) / 6) * (1 - smooth((s - 818) / 6)) + smooth((s - 856) / 6) * (1 - smooth((s - 900) / 14))


def LI_aura(s):
    return 0.7 * smooth((s - 690) / 6) * (1 - smooth((s - 718) / 4)) + 0.8 * smooth((s - 836) / 5) * (1 - smooth((s - 859) / 4))


def wind(s):
    gust = 1.0 + 0.8 * smooth((s - 430) / 20) * (1 - smooth((s - 560) / 10))
    up = 8.0 * AZ_aura(s)
    return Vector((WIND_V.x * 1.6 * gust, WIND_V.y * 1.6 * gust, 0.5 + up)) + \
        Vector((noise1(s * 0.15, 5) * 1.5 * gust, noise1(s * 0.2, 6) * 1.0, 0))


print('simulando fisica secundaria...')
G.simulate([AZ, LI], 1012, wind)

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


hit('clash', S_CL, CLASH, 0.7, 26, 6.5, (0, 0, 0.4), ring_axis=(1, 0, 0), dur=9, life=(10, 20))
G.SHOCK = [G.Shockwave('shock1', S_CL, CLASH, 1.6, 10, (0.85, 0.9, 1.0))]
GR.add(S_CL, (CLASH.x, 0, 0.03), 2.6, 14)
PUFFS.ring(S_CL + 0.3, (CLASH.x, 0), 12, 0.35, 3.2, 0.09, 13, rp)
for nm, s0, p in (('blk1', 603, LI.kin(603)['handR']), ('blk2', 609, LI.kin(609)['handR'])):
    hit(nm, s0, p, 0.14, 5, 2.5, (0.5, 0, 0.2), light=False, dur=4, color=(1.0, 0.9, 0.6))
hit('cross', 616, HIT_CROSS, 0.32, 12, 4.0, (0.6, 0, 0.3), dur=6)
hit('body', 645, HIT_BODY, 0.3, 10, 3.8, (-0.6, 0, 0.2), dur=6, color=(0.8, 1.0, 0.4))
hit('kick', 658, HIT_KICK, 0.34, 12, 4.0, (-0.6, 0, 0.3), dur=6, color=(0.8, 1.0, 0.4))
hit('upper', S_B3, HIT_UPPER, 0.5, 18, 5.5, (-0.4, 0, 0.8), dur=8, color=(0.7, 1.0, 0.35), life=(10, 18))
hit('fl1', 769, HIT_FL1, 0.25, 8, 3.5, (0.6, 0, 0.3), light=False, dur=5)
hit('fl2', 772, HIT_FL2, 0.28, 8, 3.5, (0.6, 0, 0.3), light=False, dur=5)
hit('hook', S_B5, HIT_HOOK, 0.32, 26, 6.0, (0.7, 0.2, 0.3), color=(0.45, 0.75, 1.0), dur=10, ring_axis=(1, 0.2, 0), life=(12, 24))
G.SHOCK.append(G.Shockwave('shock_hook', S_B5, HIT_HOOK, 0.75, 9, (0.6, 0.85, 1.0)))
hit('final', S_FIN, HIT_FIN, 0.85, 36, 7.5, (0.6, 0, 0.8), color=(0.45, 0.75, 1.0), dur=13, ring_axis=(0.6, 0, 0.8),
    life=(14, 30))
G.SHOCK.append(G.Shockwave('shock_fin', S_FIN, HIT_FIN, 2.2, 12, (0.5, 0.8, 1.0)))
GR.add(S_FIN, (HIT_FIN.x, 0, 0.03), 3.6, 16)
PUFFS.ring(S_FIN + 0.3, (HIT_FIN.x - 0.2, 0), 14, 0.3, 4.0, 0.16, 18, rp)
hit('land', 904, LI.kin(904)['hip'] - V(0, 0, 0.4), 0.3, 10, 3.0, (0.3, 0, 0.6), light=False, dur=6, color=(1.0, 0.85, 0.6))
for s0 in (904, 910):
    p = LI.kin(s0)['hip']
    for k in range(6):
        PUFFS.add(s0, (p.x + rp.uniform(-0.4, 0.4), p.y + rp.uniform(-0.3, 0.3), 0.08),
                  (rp.uniform(0.2, 1.4), rp.uniform(-0.6, 0.6), 0.35), rp.uniform(0.12, 0.22), 18)
# polvo de pasos fuertes / derrapes
for s0, ch, fp in ((553, AZ, 'footR'), (553, LI, 'footR'), (590, AZ, 'footR'), (590, LI, 'footR'), (664, AZ, 'footR'),
                   (730, AZ, 'footR'), (733, AZ, 'footL'), (738, AZ, 'footR'), (752, AZ, 'footR'), (831, LI, 'footR'),
                   (835, LI, 'footL'), (848, LI, 'footR'), (858, AZ, 'footR'), (S_FIN, AZ, 'footR'), (S_FIN, AZ, 'footL')):
    p = ch.kin(s0)[fp]
    PUFFS.add(s0, (p.x, p.y, 0.08), (rp.uniform(-0.6, 0.6), rp.uniform(-0.4, 0.4), 0.35), rp.uniform(0.1, 0.17), 14)

AURA_AZ = G.Aura('aura_az', AZ, AZ_aura, (0.05, 0.35, 1.0), (0.55, 0.85, 1.0), 30, 4)
AURA_LI = G.Aura('aura_li', LI, LI_aura, (0.15, 0.85, 0.05), (0.7, 1.0, 0.4), 26, 9)
BOLTS = G.Bolts('bolt', AZ, lambda s: AZ_aura(s) if s >= 850 else 0.0, (0.6, 0.85, 1.0), 6, 12)
BOLTS2 = G.Bolts('bolt2', LI, lambda s: 0.6 * LI_aura(s), (0.75, 1.0, 0.5), 4, 22)


def glint_pos(s):
    st = AZ.evaluate(s)
    return st['head_pos'] + st['head_rot'] @ Vector((G.HA + 0.02, -0.11, 0.09))


GLINT.add(229, 7, glint_pos, 0.07)

# =============================================================================
# CAMARA (por plano)
# =============================================================================
cam = G.make_camera()


def mid(s):
    return (AZ.kin(s)['hip'] + LI.kin(s)['hip']) / 2


def smooth_pt(fn, s, s0, n=5, step=1.5):
    acc = Vector((0, 0, 0))
    for k in range(n):
        acc += fn(max(s0, s - k * step))
    return acc / n


def head(ch, s):
    return ch.evaluate(s)['head_pos']


def camera_at(f):
    s, name, u = S[f], SHOT[f], U[f]
    roll = 0.0
    if name in ('hook', 'black'):
        c = HIT_FIN
        th = math.radians(lerp(-62, -38, u))
        r = lerp(1.9, 1.6, u)
        pos = c + V(r * math.cos(th), r * math.sin(th), -0.75)
        tgt = c + V(0.0, 0, -0.15)
        lens, fst = 26, 2.2
        roll = math.radians(-8)
    elif name == 'aerial':
        t = smooth(u)
        th = math.radians(lerp(-120, -78, t))
        r = lerp(17, 11, t)
        pos = ARENA + V(r * math.cos(th), r * math.sin(th), lerp(9.5, 4.2, t))
        tgt = ARENA + V(lerp(0, -1.5, t), 1.5, lerp(0.5, 0.8, t))
        lens, fst = 22, 8.0
    elif name == 'az_track':
        h = smooth_pt(lambda ss: AZ.kin(ss)['hip'], s, 75, 6, 2.0)
        pos = V(h.x + lerp(0.6, 0.2, u), -3.3, 1.05)
        tgt = V(h.x + 0.25, 0, 1.05)
        lens, fst = 32, 2.8
    elif name == 'az_low':
        p0 = V(-1.5 + 0.9, -0.55, 0.12)
        pos = p0 + V(lerp(0.15, 0.0, u), 0, 0)
        tgt = V(-1.5, 0.0, 1.25 + 0.05 * u)
        lens, fst = 18, 2.2
        roll = math.radians(6)
    elif name == 'az_face':
        hp = head(AZ, s)
        pos = hp + V(lerp(1.55, 1.3, smooth(u)), lerp(-0.95, -0.8, smooth(u)), -0.12)
        tgt = hp + V(0, 0, -0.12)
        lens, fst = 45, 2.2
    elif name == 'li_track':
        h = smooth_pt(lambda ss: LI.kin(ss)['hip'], s, 255, 6, 2.0)
        pos = V(h.x - lerp(0.6, 0.2, u), -3.3, 1.05)
        tgt = V(h.x - 0.25, 0, 1.05)
        lens, fst = 32, 2.8
    elif name == 'li_low':
        p0 = V(3.5 - 0.9, -0.55, 0.12)
        pos = p0 + V(lerp(-0.15, 0.0, u), 0, 0)
        tgt = V(3.5, 0.0, 1.25 + 0.05 * u)
        lens, fst = 18, 2.2
        roll = math.radians(-6)
    elif name == 'li_face':
        hp = head(LI, s)
        pos = hp + V(-lerp(1.55, 1.3, smooth(u)), lerp(-0.95, -0.8, smooth(u)), -0.12)
        tgt = hp + V(0, 0, -0.12)
        lens, fst = 45, 2.2
    elif name == 'fo_wide':
        pos = V(ARENA.x + lerp(-0.4, 0.2, u), lerp(-6.6, -5.9, u), 0.55)
        tgt = V(ARENA.x, 0, 1.0)
        lens, fst = 26, 5.0
    elif name in ('eyes_az', 'eyes_az2'):
        hp = head(AZ, s)
        pos = hp + V(lerp(1.2, 1.1, u), -0.06, 0.05)
        tgt = hp + V(0, -0.01, 0.05)
        lens, fst = 50 if name == 'eyes_az' else 58, 2.4
    elif name in ('eyes_li', 'eyes_li2'):
        hp = head(LI, s)
        pos = hp + V(-lerp(1.2, 1.1, u), -0.06, 0.05)
        tgt = hp + V(0, -0.01, 0.05)
        lens, fst = 50 if name == 'eyes_li' else 58, 2.4
    elif name == 'vs':
        pos = V(ARENA.x, lerp(-7.0, -6.5, u), 0.9)
        tgt = V(ARENA.x, 0, 1.05)
        lens, fst = 24, 5.0
    elif name == 'run':
        c = smooth_pt(mid, s, 555, 4, 1.0)
        pos = V(c.x, lerp(-6.6, -3.9, smooth(u)), 0.8)
        tgt = V(c.x, 0, 0.95)
        lens, fst = 24, 3.2
    elif name == 'clash':
        t = smooth(u)
        th = math.radians(lerp(-112, -70, t))
        r = lerp(1.9, 2.6, t)
        pos = CLASH + V(r * math.cos(th), r * math.sin(th), lerp(-0.3, 0.0, t))
        tgt = CLASH + V(0, 0, -0.1)
        lens, fst = 28, 2.8
    elif name in ('side_a', 'side_b', 'final_a'):
        c = smooth_pt(mid, s, s - 6, 5, 1.2)
        pos = V(c.x + lerp(-0.15, 0.15, u), -2.9, 1.15)
        tgt = V(c.x, 0, 1.08)
        lens, fst = 30, 2.8
    elif name == 'li_attack':
        a = AZ.kin(s)['hip']
        pos = V(a.x - 1.1, -2.1, 1.0)
        tgt = V(LI.kin(s)['hip'].x - 0.2, 0, 1.12)
        lens, fst = 30, 2.4
    elif name == 'windup':
        l = LI.kin(s)['hip']
        pos = V(LX3 - 0.9, -1.55, 0.42)
        tgt = V(LX3 - 0.1, 0, 0.95) if s < 712 else V(lerp(LX3 - 0.1, l.x - 0.2, smooth((s - 712) / 4)), 0, 1.0)
        lens, fst = 26, 2.2
        roll = math.radians(-5)
    elif name in ('side_wide', 'side_wide2'):
        c = smooth_pt(mid, s, s - 6, 5, 1.5)
        pos = V(c.x, -4.4, 1.25)
        tgt = V(c.x, 0, 1.1)
        lens, fst = 28, 3.2
    elif name == 'hook_close':
        a = AZ.kin(s)['hip']
        pos = V(a.x + 1.0, -1.35, 1.25)
        tgt = V(a.x + 0.1, 0, 1.2)
        lens, fst = 32, 2.2
    elif name == 'impact':
        t = smooth(u)
        th = math.radians(lerp(-100, -55, t))
        r = lerp(1.7, 2.1, t)
        c = HIT_HOOK
        pos = c + V(r * math.cos(th), r * math.sin(th), lerp(-0.05, 0.1, t))
        tgt = c + V(0.05, 0, -0.05)
        lens, fst = 30, 2.0
    elif name == 'final_windup':
        a = AZ.kin(s)['hip']
        pos = V(a.x - 0.75, -1.3, 0.3)
        tgt = V(a.x + 0.4, 0, 1.05)
        lens, fst = 22, 2.0
        roll = math.radians(7)
    elif name == 'extreme':
        hp = smooth_pt(lambda ss: head(AZ, ss), s, 872, 3, 0.6)
        pos = hp + V(lerp(0.85, 0.7, u), -0.75, -0.3)
        tgt = hp + V(0.1, 0, -0.1)
        lens, fst = 32, 2.0
    elif name == 'flight':
        l = smooth_pt(lambda ss: LI.kin(ss)['hip'], s, 878, 6, 1.5)
        c = Vector((lerp(HIT_FIN.x, l.x, 0.75), 0, lerp(1.0, l.z, 0.6)))
        pos = V(c.x - 0.8, -5.2, 1.0 + 0.3 * c.z)
        tgt = c + V(0, 0, 0.2)
        lens, fst = 24, 4.0
    elif name == 'loser':
        l = LI.kin(min(s, 960))['hip']
        pos = V(l.x - 0.2, -1.9, 1.25 + 0.1 * u)
        tgt = V(l.x + 0.45, 0, 0.15)
        lens, fst = 28, 2.6
    else:  # winner
        a = AZ.kin(s)['hip']
        t = smooth(u)
        pos = V(a.x + lerp(1.0, 0.75, t), lerp(-1.7, -1.4, t), 0.25)
        tgt = V(a.x + 0.05, 0, 1.45)
        lens, fst = 22, 2.4
    return pos, tgt, lens, fst, roll


SHAKES = []


def add_shake(f0, amp, dur):
    SHAKES.append((f0, amp, dur))


for s0, amp, dur in ((S_CL, 0.06, 18), (603, 0.006, 4), (609, 0.006, 4), (616, 0.02, 7), (645, 0.02, 7), (658, 0.025, 8),
                     (S_B3, 0.05, 14), (730, 0.02, 8), (769, 0.012, 5), (772, 0.014, 5), (S_B5, 0.05, 24),
                     (831, 0.015, 6), (S_FIN, 0.1, 30), (904, 0.03, 8), (910, 0.025, 8)):
    add_shake(F(s0), amp, dur)
add_shake(FH(S_FIN), 0.06, 16)


def shake_at(f, s):
    a = 0.0
    for f0, amp, dur in SHAKES:
        if f >= f0:
            t = (f - f0) / dur
            if t < 1:
                a += amp * (1 - t) ** 2
    a += 0.006 * AZ_aura(s) + 0.005 * LI_aura(s)
    return a


# =============================================================================
# CONSTRUIR CUADROS
# =============================================================================
POST = {'frames': [], 'fx': [], 'audio': {}, 'sections': SECTIONS}
CAMV = []
prev_shot = None
for f in range(NF):
    s = S[f]
    pos, tgt, lens, fst, roll = camera_at(f)
    name = SHOT[f]
    q = G.look_quat(pos, tgt, roll)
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
    E.atmosphere_frame(f, s)
    dust_frame(f, s)
    pts = {'AZ_head': G.project(pos, q, lens, sta['head_pos']), 'LI_head': G.project(pos, q, lens, stl['head_pos']),
           'AZ_hand': G.project(pos, q, lens, sta['handR']), 'LI_hand': G.project(pos, q, lens, stl['handR']),
           'AZ_hip': G.project(pos, q, lens, sta['hip']), 'LI_hip': G.project(pos, q, lens, stl['hip'])}
    for k, v in POST_HITS.items():
        pts[k] = G.project(pos, q, lens, v)
    POST['frames'].append(dict(f=f, s=round(s, 3), shot=name, cut=cut, pts=pts))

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
# POST (2D) y AUDIO
# =============================================================================
fx = POST['fx']
hk = FH(S_FIN)
fx.append(dict(type='flash', f=hk, vals=[1.0, 0.85, 0.6, 0.45, 0.35, 0.3, 0.3, 0.35, 0.5, 0.75, 0.9]))
fx.append(dict(type='chroma', f=hk, k=0.02, dur=10))
fx.append(dict(type='black', f0=SHOT_F0['black'], f1=MAIN0 + 8, a0=1.0, a1=0.0, fade_from=MAIN0))
fx.append(dict(type='letterbox', f0=MAIN0, f1=F(555), h=0.075, fade=8))
fx.append(dict(type='title', f0=MAIN0 + 10, f1=SHOT_F0['az_track'] - 2, txt='EL DUELO', size=230, y=0.3, rot=-3,
               cols=[[255, 245, 200], [255, 120, 40]], pop=1.25))
fx.append(dict(type='title', f0=MAIN0 + 16, f1=SHOT_F0['az_track'] - 2, txt='EN LA CIMA', size=120, y=0.4, rot=-3,
               cols=[[255, 255, 255], [200, 210, 255]], pop=1.15))
fx.append(dict(type='namecard', f0=F(226), f1=SHOT_F0['li_track'] - 1, txt='AZUL', sub='EL DE LA BUFANDA ROJA',
               col=[30, 90, 255], side='left', y=0.74))
fx.append(dict(type='namecard', f0=F(426), f1=SHOT_F0['fo_wide'] - 1, txt='LIMA', sub='EL NINJA VERDE',
               col=[60, 200, 20], side='right', y=0.74))
fx.append(dict(type='vs', f0=SHOT_F0['vs'] + 6, f1=SHOT_F0['run'], left='AZUL', right='LIMA', colL=[30, 90, 255],
               colR=[60, 200, 20]))
for f0, vals in ((F(S_CL), [0.75, 0.45, 0.25, 0.1]), (F(616), [0.25, 0.1]), (F(645), [0.2, 0.08]), (F(658), [0.2, 0.08]),
                 (F(S_B3), [0.55, 0.3, 0.15]), (F(S_B5), [0.6, 0.35, 0.2, 0.1]), (F(S_FIN) + 1, [0.9, 0.6, 0.4, 0.25, 0.12]),
                 (F(904), [0.2, 0.08])):
    fx.append(dict(type='flash', f=f0, vals=vals))
for f0, k in ((F(S_CL), 0.016), (F(S_B3), 0.014), (F(S_B5), 0.018), (F(S_FIN), 0.024)):
    fx.append(dict(type='chroma', f=f0, k=k, dur=12))
fx.append(dict(type='invert', f=F(S_FIN), mode=1))           # un solo cuadro de impacto en blanco y negro
for a, b, pt, st, inner in ((555, 577, 'clash', 0.8, 0.3), (577, 583, 'clash', 1.0, 0.24), (712, 717, 'upper', 0.9, 0.26),
                            (756, 773, 'AZ_head', 0.5, 0.32), (S_B5 - 1, S_B5 + 5, 'hook', 1.0, 0.24),
                            (866, S_FIN, 'AZ_hand', 0.9, 0.26), (S_FIN, 890, 'final', 1.0, 0.24)):
    fx.append(dict(type='speed', f0=F(a), f1=F(b), pt=pt, strength=st, inner=inner, ramp=False))
fx.append(dict(type='afterimage', f0=F(712), f1=F(718)))
fx.append(dict(type='afterimage', f0=F(754), f1=F(774)))
fx.append(dict(type='afterimage', f0=F(876), f1=F(S_FIN)))
fx.append(dict(type='afterimage', f0=F(S_FIN) + 3, f1=F(886)))
fx.append(dict(type='bloom', f0=F(850), f1=F(900), amt=0.15))
# maximo 3 textos tipo comic, solo en los golpes mas fuertes
for s0, txt, pt, rot, size, c0, c1, dly in ((S_CL, 'BOOM!', 'clash', -8, 200, [255, 255, 200], [255, 120, 20], 2),
                                            (S_B5, 'POW!', 'hook', 9, 190, [220, 240, 255], [40, 110, 255], 6),
                                            (S_FIN, 'KA-POW!!', 'final', -7, 210, [255, 250, 140], [255, 60, 20], 4)):
    fx.append(dict(type='ono', f=F(s0) + dly, txt=txt, pt=pt, rot=rot, size=size, cols=[c0, c1]))
fx.append(dict(type='title', f0=SHOT_F0['winner'] + 8, f1=NF, txt='K.O.!', size=300, y=0.16, rot=-6,
               cols=[[255, 250, 110], [255, 40, 20]], pop=1.45))

cues = []


def cue(f, kind, **kw):
    d = dict(f=int(f), kind=kind)
    d.update(kw)
    cues.append(d)


# gancho
cue(0, 'whoosh', dur=1.0, f0=1500, f1=200, gain=0.4)
cue(hk, 'boom', gain=1.3, dur=2.5)
cue(hk, 'punch', gain=1.0, pitch=0.6, tail=0.6)
# toma aerea / viento
cue(MAIN0, 'wind', dur=(F(555) - MAIN0) / 30.0, gain=0.55)
cue(MAIN0 + 10, 'boom', gain=0.5, dur=1.5)
cue(MAIN0 + 10, 'gong', gain=0.35)
for s0, who, g in STEPS:
    if s0 < 553:
        cue(F(s0), 'step', gain=g * (1.0 if s0 > 553 else 0.75), pitch=1.0 if who == 'azul' else 1.15)
cue(F(229), 'twinkle', gain=0.5)
cue(F(400), 'crack', gain=0.7)
cue(F(407), 'crack', gain=0.7)
cue(F(419), 'crack', gain=0.5)
cue(F(427), 'crack', gain=0.5)
for nm in ('eyes_az', 'eyes_li', 'eyes_az2', 'eyes_li2', 'vs'):
    cue(SHOT_F0[nm], 'whoosh', dur=0.18, f0=900, f1=4000, gain=0.35)
cue(SHOT_F0['eyes_az'] - 30, 'riser', dur=(SHOT_F0['vs'] + 6 - (SHOT_F0['eyes_az'] - 30)) / 30.0, gain=0.6)
cue(SHOT_F0['vs'] + 6, 'boom', gain=0.9, dur=1.8)
cue(SHOT_F0['vs'] + 6, 'gong', gain=0.4)
# carrera + choque
for s0, who, g in STEPS:
    if 553 <= s0 < 580:
        cue(F(s0), 'step', gain=0.8, pitch=1.0 if who == 'azul' else 1.15)
cue(F(570), 'whoosh', dur=0.3, f0=600, f1=3500, gain=0.6)
cue(F(S_CL), 'boom', gain=1.1, dur=2.2)
cue(F(S_CL), 'punch', gain=0.9, pitch=0.85, tail=0.35)
cue(F(584), 'scrape', dur=0.35, gain=0.45)
# intercambio
for s0 in (603, 609):
    cue(F(s0 - 1), 'whoosh', dur=0.12, f0=800, f1=4000, gain=0.3)
    cue(F(s0), 'block', gain=0.55)
cue(F(614), 'whoosh', dur=0.15, f0=700, f1=3500, gain=0.4)
cue(F(616), 'punch', gain=0.85, pitch=1.05, tail=0.15)
cue(F(643), 'whoosh', dur=0.15, f0=600, f1=3000, gain=0.35)
cue(F(645), 'punch', gain=0.8, pitch=0.9, tail=0.12)
cue(F(655), 'whoosh', dur=0.25, f0=400, f1=2500, gain=0.45)
cue(F(658), 'block', gain=0.8)
cue(F(659), 'scrape', dur=0.3, gain=0.4)
cue(F(692), 'charge', dur=(F(712) - F(692)) / 30.0, gain=0.6)
cue(F(712), 'whoosh', dur=0.2, f0=800, f1=5000, gain=0.8)
cue(F(S_B3), 'punch', gain=1.0, pitch=0.85, tail=0.3)
cue(F(S_B3), 'boom', gain=0.5, dur=1.0)
cue(F(730), 'scrape', dur=0.4, gain=0.5)
cue(F(752), 'whoosh', dur=0.25, f0=500, f1=3500, gain=0.55)
for s0 in (760, 763, 766):
    cue(F(s0), 'block', gain=0.45)
for s0 in (769, 772):
    cue(F(s0), 'punch', gain=0.7, pitch=1.2, tail=0.05)
cue(F(796), 'charge', dur=(F(809) - F(796)) / 30.0, gain=0.4)
cue(F(809), 'whoosh', dur=0.3, f0=600, f1=3000, gain=0.6)
cue(F(S_B5), 'punch', gain=1.1, pitch=0.75, tail=0.5)
cue(F(S_B5), 'boom', gain=0.9, dur=1.8)
cue(F(831), 'scrape', dur=0.4, gain=0.45)
cue(F(836), 'charge', dur=(F(859) - F(836)) / 30.0, gain=0.5)
# golpe final
for s0, who, g in STEPS:
    if 845 <= s0 < 860:
        cue(F(s0), 'step', gain=0.8, pitch=1.15)
cue(F(855), 'whoosh', dur=0.3, f0=700, f1=3500, gain=0.6)
cue(F(859), 'charge', dur=(F(S_FIN) - F(859)) / 30.0, gain=0.9)
cue(F(859), 'heartbeat', dur=(F(S_FIN) - F(859)) / 30.0, gain=0.7)
cue(F(874), 'whoosh', dur=0.25, f0=800, f1=5000, gain=1.0)
cue(F(S_FIN), 'boom', gain=1.35, dur=3.0)
cue(F(S_FIN), 'punch', gain=1.2, pitch=0.6, tail=0.6)
cue(F(S_FIN) + 3, 'whoosh', dur=1.0, f0=1400, f1=250, gain=0.6)
cue(F(904), 'thud', gain=0.8)
cue(F(910), 'thud', gain=0.6)
cue(F(911), 'scrape', dur=0.5, gain=0.5)
cue(F(920), 'wind', dur=2.6, gain=0.4)
cue(SHOT_F0['winner'] + 8, 'gong', gain=0.45)
cue(SHOT_F0['winner'] + 8, 'boom', gain=0.5, dur=1.2)
POST['audio'] = dict(cues=cues, bpm=150, music_env=[
    [0, MAIN0, 0.0, 0.0], [MAIN0, SHOT_F0['az_track'], 0.0, 0.3], [SHOT_F0['az_track'], SHOT_F0['fo_wide'], 0.35, 0.4],
    [SHOT_F0['fo_wide'], SHOT_F0['vs'], 0.25, 0.15], [SHOT_F0['vs'], F(555), 0.6, 0.85], [F(555), F(577), 1.0, 1.0],
    [F(577), F(583), 0.3, 0.3], [F(583), F(700), 1.0, 1.0], [F(700), F(712), 0.3, 0.3], [F(712), F(810), 1.0, 1.0],
    [F(810), F(818), 0.25, 0.25], [F(818), F(859), 1.0, 1.0], [F(859), F(S_FIN), 0.25, 0.0], [F(S_FIN), F(920), 0.0, 0.0],
    [F(920), NF, 0.0, 0.7]], lowpass=[[MAIN0, SHOT_F0['fo_wide']], [F(577), F(583)], [F(700), F(712)], [F(810), F(818)],
                                       [F(859), F(S_FIN)]])

os.makedirs(args.out, exist_ok=True)
with open(os.path.join(args.out, 'post.json'), 'w') as fh:
    json.dump(POST, fh)
for name, a, b in SECTIONS:
    print('%-26s cuadros %4d-%4d' % (name, a, b - 1))
if args.save_blend:
    import bpy
    bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args.save_blend))
if args.no_render:
    sys.exit(0)
G.render_frames(args, S, CAMV, cam, per_frame, skip=BLACK)
