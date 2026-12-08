"""
"La Mujer de Isdal" (Noruega, 1970) — Horror2D. Thriller de espías: frío, misterioso, nada gráfico.
Audio: narracion_limpia.mp3 (silencios > 0.4 s recortados a 0.3 s) + 1 s de cola. SIN música (la agrega el usuario).

  python3 projects/isdal/storyboard.py --hook        -> hook_prueba.mp4 (el hook, ~11.7 s)
  python3 projects/isdal/storyboard.py               -> final.mp4 + final.srt + tomas.txt
  python3 projects/isdal/storyboard.py --still 3.0   -> cuadro de prueba

Reglas: la Mujer de Isdal nunca muestra el rostro (sombra / de espaldas / reflejo). Hombres de abrigo: siluetas sin
rostro. Persona sin vida: sólo silueta negra recostada, sin detalles, máx. 2 s, plano lejano. Personajes femeninos sin
vello facial. Paleta fría (azules, grises de niebla, negro); lo único cálido: fuego y luces de hotel.
Zonas seguras: nada importante en el 20% inferior ni en el 15% derecho.
"""
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "..", "engine"))
import numpy as np  # noqa: E402
import skia  # noqa: E402
from video import Video, Cam, FONT_ANTON, typeface  # noqa: E402
import illus as IL  # noqa: E402

W, H = 1080, 1920
ROJO = 0xFFE0302A
AMARILLO = 0xFFF2C230
BLANCO = 0xFFF2F4F8
NARANJA = 0xFFFF8A2A          # único cálido: fuego
LUZ_HOTEL = 0xFFFFC46A        # único cálido: luces de hotel
CX = 0.44                     # centro horizontal de textos (libre el 15% derecho)
BIG = skia.Rect.MakeLTRB(-700, -700, W + 700, H + 700)
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SERIF_I = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf"
SANS_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

v = Video(HERE, audio="narracion_limpia.mp3", lang="es", tail=1.0,
          sub_style=dict(font=FONT_ANTON, size=84, y=0.60, x=CX, maxw=0.72, upper=True, stroke=0.24,
                         color=BLANCO, max_words=3, max_chars=20,
                         keywords={"pasaportes": AMARILLO, "código": AMARILLO, "código.": AMARILLO,
                                   "suicidio": ROJO, "viva": ROJO, "olvidara": ROJO, "nadie": AMARILLO,
                                   "etiquetas": AMARILLO},
                         phrases=[("Valle de la Muerte", ROJO), ("sin etiquetas", AMARILLO)]))
# SFX en dB (relativos al master; la voz queda en ~-14 LUFS): -26..-30 normal, impactos máx. -18. Sin música.
v.mix_opts = dict(sfx_db=True, amb_db=-31.0, default_db=-28.0, max_db=-18.0)
v.default_fx = dict(grain=0.08, vignette=0.6, fog=0.0)

FRIO = dict(sat=0.82, contrast=1.12, warm=-0.06, bright=-0.02)
NOCHE = dict(sat=0.78, contrast=1.16, warm=-0.08, bright=-0.05)
INTERIOR = dict(sat=0.85, contrast=1.12, warm=0.0, bright=-0.02)


def fx(**kw):
    d = dict(v.default_fx)
    d.update(kw)
    return d


def titulo(s, t0, t1, txt, y, size=112, colors=None, anim="slam", sfx=None, col=BLANCO, fade_out=0.12):
    return s.text(t0, t1, txt, x=CX, y=y, size=size, color=col, stroke=0xFF000000, anim=anim, font=FONT_ANTON,
                  colors=colors, maxw=0.8, stroke_w=0.2, sfx=sfx, fade_in=0.0, fade_out=fade_out, space="top")


def font(path, size):
    return skia.Font(typeface(path), size)


def fondo(c, cols, pos=None, y0=0, y1=H):
    c.drawRect(BIG, IL.lin(0, y0, 0, y1, cols, pos))


def glow(c, x, y, r, col, a=0.6, b=None):
    p = IL.P(col, a)
    IL.blur(p, b or r * 0.5)
    c.drawCircle(x, y, r, p)


# =================================================================== paisajes noruegos
def cielo_nublado(c, tl, top=0xFF070B12, mid=0xFF1C2838, bot=0xFF4A5A6E, y1=1250):
    IL.sky(c, top, mid, bot, y1=y1, mid_pos=0.55)
    r = np.random.default_rng(12)
    for k in range(14):        # nubes bajas que se deslizan
        p = IL.P(0xFF2E3C50 if k % 2 else 0xFF3A4A60, 0.55)
        IL.blur(p, 40)
        x = (r.uniform(-400, 1400) + tl * (12 + 8 * (k % 3))) % 1900 - 400
        c.drawOval(skia.Rect.MakeXYWH(x, r.uniform(80, 760), r.uniform(380, 720), r.uniform(90, 200)), p)


def pino(c, x, y, h, col=0xFF0E151E, a=1.0):
    w = h * 0.34
    pth = skia.Path()
    pth.moveTo(x, y - h)
    for k in range(4):
        yy = y - h + h * (k + 1) * 0.24
        ww = w * (0.35 + 0.22 * (k + 1))
        pth.lineTo(x + ww, yy); pth.lineTo(x + ww * 0.45, yy)
    pth.lineTo(x + w * 0.12, y); pth.lineTo(x - w * 0.12, y)
    for k in range(3, -1, -1):
        yy = y - h + h * (k + 1) * 0.24
        ww = w * (0.35 + 0.22 * (k + 1))
        pth.lineTo(x - ww * 0.45, yy); pth.lineTo(x - ww, yy)
    pth.close()
    c.drawPath(pth, IL.P(col, a))


def montes(c, tl, par=0.0, base=1150, seed=1, snow=True, near_col=0xFF151D28):
    """Montañas de Bergen: tres capas grises azuladas con parallax y bancos de niebla."""
    capas = ((seed, base - 160, 300, 0xFF56667C, 0xFF3E4C60, 0.15),
             (seed + 1, base - 40, 260, 0xFF34425A, 0xFF222C3C, 0.45),
             (seed + 2, base + 120, 200, near_col, 0xFF0A0E14, 1.0))
    for i, (sd, b, amp, ct, cb, f) in enumerate(capas):
        c.save(); c.translate(-par * f, 0)
        p = IL.ridge(sd, -700, 1900, b, amp, n=10, rough=0.5, peaks=[(0.3, 1.1, 0.14), (0.7, 1.25, 0.12)])
        IL.mountain(c, p, b + 1400, ct, cb, snow=(b - amp * 0.55) if (snow and i < 2) else None,
                    snow_col=0xFFC9D3DE, snow_shade=0xFF8A9AAE, shade=0.35, seed=sd)
        c.restore()
        IL.fog(c, b + 30, 90, 0xFF8494A8, 0.28 if i < 2 else 0.18)


def rocas(c, seed, y, n=10, x0=-200, x1=1300, s=1.0, col=0xFF3A424C):
    r = np.random.default_rng(seed)
    for k in range(n):
        IL.stone(c, r.uniform(x0, x1), y + r.uniform(-30, 40), r.uniform(60, 150) * s, r.uniform(40, 90) * s,
                 seed=seed * 10 + k, col=col, dark=0xFF141A20, hi=0xFF66717E, outline=0xFF07090C)


def suelo_valle(c, y=1350, col=0xFF1E262E):
    c.drawRect(skia.Rect.MakeLTRB(-700, y, W + 700, H + 700), IL.lin(0, y, 0, y + 600, [col, 0xFF080B0F]))
    r = np.random.default_rng(4)
    for k in range(160):        # matas de brezo y hierba seca (gris frío)
        x, yy = r.uniform(-300, 1400), r.uniform(y + 10, y + 700)
        c.drawLine(x, yy, x + r.uniform(-8, 8), yy - r.uniform(10, 30), IL.S(0xFF4A5560, 2, 0.6))


# =================================================================== 1. HOOK
T_PAS = 0.0
t_pel = v.at("pelucas")
t_cod = v.at("notas en código")
t_mur = v.at("murió")
t_valle = v.at("Valle de la Muerte")
t_mas = v.at("Más de cincuenta")
t_nadie = v.at("nadie sabe")
T_NORUEGA = v.at("Noruega")

ALIAS = ["CLAUDIA TIELT", "GENEVIÈVE LANCIER", "CLAUDIA NIELSEN", "ALEXIA ZARNE-MERCHEZ", "VERA SCHLOSSENECK",
         "ELISABETH LEENHOUWFR", "FINELLA LORCK", "VERA JARLE"]
PAIS = ["BELGIQUE", "FRANCE", "DANMARK", "ÖSTERREICH", "DEUTSCHLAND", "NEDERLAND", "SVERIGE", "NORGE"]
TAPAS = [0xFF1E3A5A, 0xFF4A2030, 0xFF20402E, 0xFF2A2A44, 0xFF3A2E22, 0xFF1A3036, 0xFF283850, 0xFF3A1E1E]


def mesa(c, col=0xFF161B22):
    fondo(c, [0xFF1C232C, col, 0xFF07090C])
    for k in range(18):       # vetas de madera oscura
        y = -200 + k * 130
        c.drawLine(-600, y, W + 600, y + 40, IL.S(0xFF0B0E12, 6, 0.6))


def pasaporte(c, x, y, rot, i, sc=1.0):
    """Pasaporte abierto: nombre distinto y la foto tapada con un rectángulo negro."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(sc, sc)
    sh = IL.P(0xFF000000, 0.55); IL.blur(sh, 18)
    c.drawRect(skia.Rect.MakeXYWH(-215, -135, 440, 290), sh)
    c.drawRect(skia.Rect.MakeXYWH(-220, -150, 440, 290), IL.P(TAPAS[i]))
    c.drawRect(skia.Rect.MakeXYWH(-206, -140, 412, 270), IL.lin(0, -140, 0, 130, [0xFFE4E2DA, 0xFFC9CCCC]))
    c.drawLine(0, -140, 0, 130, IL.S(0xFF8A8E94, 3))
    # página izquierda: escudo y país
    c.drawCircle(-103, -40, 44, IL.S(0xFF6A7480, 4))
    c.drawString(PAIS[i], -190, 70, font(SANS_B, 26), IL.P(0xFF3A4452))
    c.drawString("PASSEPORT", -175, 104, font(MONO, 22), IL.P(0xFF6A7480))
    # página derecha: foto tapada + nombre
    c.drawRect(skia.Rect.MakeXYWH(22, -120, 110, 140), IL.P(0xFF06080B))
    c.drawString("?", 62, -30, font(SANS_B, 60), IL.P(0xFF3A4048))
    name = ALIAS[i]
    f = font(MONO, 17 if len(name) > 16 else 20)
    c.drawString(name.split(" ")[0], 22, 50, f, IL.P(0xFF14181E))
    c.drawString(" ".join(name.split(" ")[1:]), 22, 74, f, IL.P(0xFF14181E))
    for k in range(3):
        c.drawLine(140, -110 + k * 26, 196, -110 + k * 26, IL.S(0xFF9AA0A8, 3))
    c.drawString("<<<<<<<<<<<<<<<", 22, 112, font(MONO, 14), IL.P(0xFF6A7480))
    c.restore()


def caida_pasaportes(c, tl, u=None):
    mesa(c)
    glow(c, 540, 820, 700, 0xFF5A7090, 0.25, 160)
    pos = [(300, 560, -14), (720, 520, 9), (420, 860, 6), (820, 880, -8), (260, 1160, 12), (640, 1180, -5),
           (380, 1440, -10), (760, 1450, 7)]
    for i, (x, y, rot) in enumerate(pos):
        t_land = -0.4 + i * 0.22            # los primeros ya están sobre la mesa en el cuadro 0
        k = (tl - t_land) / 0.28
        if k < 0:
            continue
        k = min(1.0, k)
        sc = 0.78 * (1 + 0.9 * (1 - k) ** 2)      # cae desde la cámara
        bounce = math.sin(min(1, max(0, (tl - t_land - 0.28) / 0.18)) * math.pi) * 0.03
        pasaporte(c, x, y - (1 - k) * 160, rot + (1 - k) * 25, i, sc + bounce)


def soporte_peluca(c, x, y, s, seed, lit):
    """Cabeza de maniquí lisa (sin rasgos) con peluca oscura."""
    c.save(); c.translate(x, y); c.scale(s, s)
    c.drawRect(skia.Rect.MakeXYWH(-10, 60, 20, 220), IL.P(0xFF2A2F36))
    c.drawOval(skia.Rect.MakeXYWH(-70, 270, 140, 26), IL.P(0xFF1A1E24))
    head = skia.Path(); head.addOval(skia.Rect.MakeXYWH(-62, -90, 124, 160))
    c.drawPath(head, IL.lin(-60, -90, 60, 70, [IL.mix(0xFFB8C0CA, 0xFF000000, 1 - lit), 0xFF39404A]))
    col = [0xFF16121A, 0xFF241A16, 0xFF101418][seed % 3]
    hair = skia.Path()
    hair.moveTo(-74, 40); hair.cubicTo(-100, -40, -70, -128, 0, -122); hair.cubicTo(70, -128, 100, -40, 74, 40)
    hair.cubicTo(80, 90, 60, 120, 50, 128); hair.lineTo(36, 20); hair.cubicTo(30, -40, -30, -40, -36, 20)
    hair.lineTo(-50, 128); hair.cubicTo(-60, 120, -80, 90, -74, 40); hair.close()
    c.drawPath(hair, IL.P(col))
    c.drawPath(hair, IL.S(0xFF000000, 4))
    hl = skia.Path(); hl.moveTo(-40, -100); hl.quadTo(0, -118, 34, -96)
    c.drawPath(hl, IL.S(0xFF8A94A4, 6, 0.35 * lit))
    c.restore()


def pelucas(c, tl, u=None):
    # una sola bombilla que parpadea: la intensidad sale de una secuencia irregular
    fl = 0.25 + 0.75 * (0.5 + 0.5 * math.sin(tl * 31)) * (1 if (tl * 7.3) % 1 > 0.18 else 0.15)
    fondo(c, [0xFF050608, 0xFF0B0E13, 0xFF050608])
    glow(c, 540, 300, 900, 0xFF8FA6C4, 0.35 * fl, 220)
    c.drawLine(540, -100, 540, 250, IL.S(0xFF0A0A0C, 4))
    glow(c, 540, 290, 70, 0xFFE6EEFF, 0.8 * fl, 30)
    c.drawCircle(540, 290, 26, IL.P(IL.mix(0xFF3A4048, 0xFFF4F8FF, fl)))
    c.drawRect(skia.Rect.MakeLTRB(-600, 1260, W + 600, H + 600), IL.lin(0, 1260, 0, 1700, [0xFF15191F, 0xFF050608]))
    for i, (x, sc) in enumerate(((190, 1.0), (500, 1.25), (810, 1.0))):
        soporte_peluca(c, x, 900 - 60 * sc, sc * 1.55, i, 0.5 + 0.5 * fl * (1.0 if i == 1 else 0.8))


CODIGO = ["O 22/10 Ø 25/10 P", "D 23/10  M 30/10", "O 29/10 Ø 30/10 P", "L  5/11  2/11  4/11",
          "Ø 3-6/11  P  O 28/11", "M 31/10 = 4/11 ++", "N 25/10  27/10  L"]


def libreta(c, tl, glitch=0.0, k_glow=1.0):
    fondo(c, [0xFF0C1016, 0xFF06080B])
    c.save(); c.translate(540, 900); c.rotate(-4)
    sh = IL.P(0xFF000000, 0.6); IL.blur(sh, 30)
    c.drawRect(skia.Rect.MakeXYWH(-360, -500, 740, 1020), sh)
    c.drawRect(skia.Rect.MakeXYWH(-380, -520, 740, 1020), IL.lin(0, -520, 0, 500, [0xFFD6D8D4, 0xFFB4B8B6]))
    for k in range(20):
        c.drawLine(-360, -440 + k * 48, 340, -440 + k * 48, IL.S(0xFF8FA6C0, 2, 0.5))
    c.drawLine(-300, -520, -300, 500, IL.S(0xFFB04848, 2, 0.5))
    for k in range(12):
        c.drawCircle(-380, -480 + k * 84, 12, IL.P(0xFF06080B))
    f = font(MONO, 40)
    r = np.random.default_rng(int(tl * 14))
    for i, line in enumerate(CODIGO):
        y = -380 + i * 120
        txt = line
        if glitch > 0 and r.random() < glitch:
            txt = "".join(ch if r.random() > 0.35 else "ØOPMLDN0123456789/"[r.integers(0, 18)] for ch in line)
        dx = r.normal(0, 14) * glitch
        g = IL.P(0xFF9FD0FF, 0.6 * k_glow * (0.7 + 0.3 * math.sin(tl * 5 + i)))
        IL.blur(g, 10)
        c.drawString(txt, -270 + dx, y, f, g)
        c.drawString(txt, -270 + dx, y, f, IL.P(0xFF101A2A))
        if glitch > 0.2 and r.random() < 0.4:
            c.drawString(txt, -262 + dx, y + 3, f, IL.P(0xAAE0302A))
    c.restore()


def valle_isdal(c, tl, par=0.0, cruz=False, cruz_k=1.0):
    """Isdalen ('el valle del hielo'): laderas oscuras, pinos, rocas y niebla baja."""
    cielo_nublado(c, tl, top=0xFF05080D, mid=0xFF141E2A, bot=0xFF34445A, y1=1100)
    montes(c, tl, par, base=1000, seed=21)
    c.save(); c.translate(-par * 1.3, 0)
    for k in range(26):
        x = -300 + k * 72 + (k * 37) % 50
        pino(c, x, 1250 + (k % 3) * 22, 170 + (k * 53) % 90)
    suelo_valle(c, 1260)
    rocas(c, 7, 1400, n=9, s=1.2)
    if cruz:
        cx, cy = 430, 1120
        a = cruz_k
        glow(c, cx, cy - 210, 260, 0xFF9AB0CC, 0.25 * a, 90)
        cr = skia.Path()
        cr.addRect(skia.Rect.MakeXYWH(cx - 40, cy - 520, 80, 520))
        cr.addRect(skia.Rect.MakeXYWH(cx - 170, cy - 420, 340, 70))
        c.drawPath(cr, IL.lin(cx - 120, cy - 360, cx + 120, cy, [0xFF6E7884, 0xFF323A44, 0xFF161B20]))
        c.drawPath(cr, IL.S(0xFF07090C, 6))
        for k in range(7):          # musgo / grietas
            c.drawLine(cx - 20 + k * 6, cy - 340 + k * 44, cx - 8 + k * 6, cy - 310 + k * 44, IL.S(0xFF1A2026, 3))
        IL.stone(c, cx, cy + 10, 170, 60, seed=3, col=0xFF2E363F, dark=0xFF101418, hi=0xFF5A6570)
    c.restore()


def contador(c, tl, u=None):
    valle_isdal(c, tl + 3, par=40 + tl * 30)
    yr = int(1970 + min(1.0, max(0.0, (tl - 0.1) / 1.0)) ** 0.7 * (2026 - 1970))
    f = font(FONT_ANTON, 260)
    txt = str(yr)
    w = f.measureText(txt)
    g = IL.P(0xFFAFC6E4, 0.35); IL.blur(g, 22)
    c.drawString(txt, 470 - w / 2, 760, f, g)
    c.drawString(txt, 470 - w / 2, 760, f, IL.S(0xFF000000, 14))
    c.drawString(txt, 470 - w / 2, 760, f, IL.P(0xFFE8EEF6))


# --- reparto (mismo estilo de personajes del canal: cabeza grande, trazo negro, cuerpo de línea)
v.cast("isdal", color=0xFFE6CDB6, hair="largo:#17121A", glasses="redondas", body_color=0xFF1C202B,
       garment="abrigo:2B303C", legs_color=0xFF1C202B, face_shadow=1.0, seed=1)        # rostro siempre en sombra
v.cast("isdal_esp", color=0xFFE6CDB6, hair="largo:#17121A", body_color=0xFF1C202B, garment="abrigo:2B303C",
       legs_color=0xFF1C202B, espalda=True, seed=1)                                      # de espaldas
v.cast("padre", color=0xFFEBCDB0, hat="gorro:3E5C7A", body_color=0xFF2B2F3A, garment="parka:4E6E8E",
       legs_color=0xFF2B2F3A, seed=3)
v.cast("nina1", color=0xFFF0D2B8, hat="gorro:8FB0D0", hair="largo:#C9A36A", body_color=0xFF2B2F3A,
       garment="parka:7FA6C9", legs_color=0xFF3A4458, height=0.55, seed=5)               # sin vello facial
v.cast("nina2", color=0xFFF0D2B8, hat="gorro:B9C4D2", hair="largo:#5A3E28", body_color=0xFF2B2F3A,
       garment="parka:A9B8C8", legs_color=0xFF3A4458, height=0.5, seed=7)                # sin vello facial
v.cast("policia", color=0xFFE9CBB0, hat="policia:1E2A44", body_color=0xFF1E2A44, garment="abrigo:22304E",
       legs_color=0xFF1A2236, seed=9)
v.cast("policia2", color=0xFFE2C2A4, hat="policia:1E2A44", body_color=0xFF1E2A44, garment="abrigo:22304E",
       legs_color=0xFF1A2236, mustache=True, seed=11)
v.cast("testigo", color=0xFFEBCDB0, body_color=0xFF2B2F3A, garment="parka:5A6E7E", legs_color=0xFF2B2F3A, seed=13)
v.cast("recep", color=0xFFE9CBB0, body_color=0xFF2A2E38, neckwear="moño:negro", legs_color=0xFF2A2E38, seed=15)
v.cast("hombre", silhouette=True, eyes="ninguno", hat="fedora:0D0C14", garment="abrigo:0D0C14", height=1.25,
       rim=0x55B8C4DA, seed=17)                                                          # sin rostro

# --- tomas del hook
s = v.shot(T_PAS, 0xFF0B0E12, Cam(zoom=(1.12, 1.0), center=((0.47, 0.47), (0.5, 0.5)), ease="out", rot=(-2, 0)),
           grade=INTERIOR, fx=fx(vignette=0.7))
s.draw(0, 3, caida_pasaportes, space="world_back")
titulo(s, 0.0, 1.92, "8 PASAPORTES FALSOS", 0.11, size=104, colors={"8": AMARILLO, "PASAPORTES": AMARILLO},
       anim="none")
for i in range(8):
    if -0.4 + i * 0.22 >= 0:
        s.sfx(-0.4 + i * 0.22 + 0.28, "papel", -29)
s.sfx(0.0, "golpe_grave", -24)

s = v.shot(t_pel, 0xFF050608, Cam(zoom=(1.0, 1.12), center=((0.5, 0.5), (0.5, 0.47)), ease="linear"),
           grade=INTERIOR, fx=fx(vignette=0.75))
s.draw(0, 3, pelucas, space="world_back")
s.sfx(0.0, "neon", -29)

s = v.shot(t_cod, 0xFF06080B, Cam(zoom=(1.0, 1.35), center=((0.5, 0.5), (0.45, 0.4)), ease="in"),
           grade=INTERIOR, fx=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: libreta(c, tl, glitch=max(0, (tl - 0.9) * 0.8)), space="world_back")
s.sfx(0.0, "maquina_escribir", -29)
s.sfx(1.1, "glitch", -28)

s = v.shot(t_mur, 0xFF05080D, Cam(zoom=(1.0, 1.08), center=((0.5, 0.5), (0.5, 0.48)), ease="linear"),
           grade=NOCHE, ambient="wind", fx=fx(fog=0.35, fog_speed=1.4, vignette=0.65))
s.draw(0, 3, lambda c, tl, u: valle_isdal(c, tl, par=tl * 60), space="world_back")

s = v.shot(t_valle, 0xFF05080D, Cam(zoom=(1.18, 1.05), center=((0.52, 0.56), (0.52, 0.53)), ease="out",
           shake=[(0.0, 0.4, 10)]), grade=NOCHE, ambient="wind", fx=fx(fog=0.3, fog_speed=1.2, vignette=0.7))
s.draw(0, 3, lambda c, tl, u: valle_isdal(c, tl + 2, par=90 + tl * 30, cruz=True), space="world_back")
titulo(s, 0.0, 1.42, "EL VALLE", 0.11, size=130)
titulo(s, 0.06, 1.42, "DE LA MUERTE", 0.19, size=130, col=ROJO)
s.sfx(0.0, "golpe_grave", -18)

s = v.shot(t_mas, 0xFF05080D, Cam(zoom=(1.05, 1.15), center=((0.5, 0.45), (0.5, 0.42)), ease="linear"),
           grade=NOCHE, ambient="wind", fx=fx(fog=0.4, vignette=0.65))
s.draw(0, 3, contador, space="world_back")
s.sfx(0.0, "tick", -28)
s.sfx(0.5, "tick", -29)
s.sfx(1.0, "tick", -29)


def niebla_tapa(c, tl, u):
    """La niebla se espesa delante de la mujer hasta tragarla (se dibuja delante de los personajes)."""
    k = min(1.0, max(0.0, (tl - 0.9) / 1.2))
    c.drawRect(BIG, IL.P(0xFF8C9AAC, 0.92 * k ** 1.4))
    IL.fog(c, 1150, 260, 0xFFAAB6C4, 0.6 * k)


s = v.shot(t_nadie, 0xFF05080D, Cam(zoom=(1.0, 1.12), center=((0.5, 0.52), (0.48, 0.5)), ease="linear"),
           grade=NOCHE, ambient="wind", fx=fx(fog=0.45, fog_speed=1.8, vignette=0.6))
s.draw(0, 3, lambda c, tl, u: (cielo_nublado(c, tl, 0xFF0A0F16, 0xFF2A3646, 0xFF6A7A8E, y1=1300),
                               montes(c, tl, 20 + tl * 20, base=1100, seed=31), suelo_valle(c, 1350, 0xFF2A333C)),
       space="world_back")
m = s.actor("isdal_esp", x=0.4, y=0.66, facing=0, size=0.78)
m.do(0, 3, "scale_to", to=0.66)
s.draw(0, 3, niebla_tapa, space="world")
titulo(s, 0.15, 3, "¿QUIÉN ERA?", 0.13, size=150, sfx=None)
s.sfx(0.15, "whoosh_rev", -28)

T_HOOK_END = T_NORUEGA

# =================================================================== lista de tomas (se exporta a tomas.txt)
TOMAS = {T_PAS: "Hook · 8 pasaportes falsos caen sobre la mesa (nombres distintos, foto tapada)",
         t_pel: "Hook · pelucas en soportes bajo una bombilla que parpadea",
         t_cod: "Hook · libreta con notas en código que brillan (glitch)",
         t_mur: "Hook · valle noruego oscuro con niebla",
         t_valle: "Hook · cruz de piedra en el valle — texto EL VALLE DE LA MUERTE + golpe grave",
         t_mas: "Hook · contador 1970 → 2026 sobre el valle",
         t_nadie: "Hook · mujer de espaldas que se desvanece en la niebla — ¿QUIÉN ERA?"}


def toma(t0, desc, bg=0xFF05080D, cam=None, transition="cut", grade=None, ambient=None, fx_=None):
    TOMAS[t0] = desc
    return v.shot(t0, bg, cam or Cam(), transition=transition, grade=grade or NOCHE, ambient=ambient,
                  fx=fx_ if fx_ is not None else fx())


def humo(c, tl, x, y, n=14, col=0xFF7E8894, a=0.35, spread=60, rise=520, seed=3):
    """Humo gris suave que sube (sin fuego, sin detalles)."""
    r = np.random.default_rng(seed)
    for k in range(n):
        ph = r.random()
        u = (tl * 0.22 + ph) % 1.0
        px = x + r.normal(0, spread * 0.4) + math.sin(u * 5 + k) * spread * u
        py = y - rise * u
        rr = 40 + 160 * u
        p = IL.P(col, a * math.sin(math.pi * u))
        IL.blur(p, rr * 0.5)
        c.drawCircle(px, py, rr, p)


def mano_guante(c, x, y, s=1.0, rot=0.0, col=0xFF1A1E26):
    """Mano con guante de cuero (estilo cartoon, trazo negro)."""
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    c.drawRoundRect(skia.Rect.MakeXYWH(-60, 40, 120, 200), 30, 30, IL.P(0xFF2A303A))      # manga del abrigo
    c.drawRoundRect(skia.Rect.MakeXYWH(-60, 40, 120, 200), 30, 30, IL.S(0xFF000000, 6))
    palm = skia.Path(); palm.addRoundRect(skia.Rect.MakeXYWH(-56, -40, 112, 100), 40, 40)
    for k in range(4):
        palm.addRoundRect(skia.Rect.MakeXYWH(-52 + k * 27, -120 + abs(k - 1.5) * 10, 25, 100), 12, 12)
    palm.addRoundRect(skia.Rect.MakeXYWH(40, -30, 70, 28), 14, 14)
    c.drawPath(palm, IL.lin(-60, -120, 60, 60, [IL.mix(col, 0xFFFFFFFF, 0.18), col]))
    c.drawPath(palm, IL.S(0xFF000000, 6))
    c.drawLine(-40, -60, -36, -20, IL.S(0xFF8A96A8, 4, 0.35))
    c.restore()


# =================================================================== 2. BERGEN, 29 NOV 1970
t_nov = v.at("Noviembre")
t_hombre = v.at("un hombre y sus")
t_porvalle = v.at("por un valle")
t_cuando = v.at("Cuando encontraron")
t_cuerpo = v.at("un cuerpo quemado")
t_eramujer = v.at("era una mujer")
t_shock = round((t_cuerpo + t_eramujer) / 2 + 0.25, 2)
t_mujer = v.at("mujer", after=t_eramujer + 0.1)


def bergen(c, tl, par=0.0):
    cielo_nublado(c, tl, 0xFF060A10, 0xFF1A2534, 0xFF56667A, y1=1150)
    montes(c, tl, par, base=980, seed=41)
    # fiordo con reflejos fríos y luces blancas lejanas del puerto
    c.drawRect(skia.Rect.MakeLTRB(-700, 1180, W + 700, H + 700), IL.lin(0, 1180, 0, 1700, [0xFF2A384A, 0xFF070A0E]))
    r = np.random.default_rng(8)
    for k in range(40):
        x, y = r.uniform(-200, 1300), r.uniform(1190, 1500)
        c.drawLine(x - par * 0.8, y, x + r.uniform(40, 140) - par * 0.8, y, IL.S(0xFF8FA2BA, 2, 0.25))
    for k in range(22):
        x = 120 + k * 38 + r.uniform(-8, 8) - par * 0.8
        glow(c, x, 1178, 10, 0xFFDCE6F2, 0.5, 6)
        c.drawLine(x, 1186, x, 1186 + r.uniform(30, 90), IL.S(0xFFDCE6F2, 2, 0.18))


s = toma(T_NORUEGA, "Bergen: montañas con niebla y fiordo — texto BERGEN, NORUEGA · 29 NOV 1970",
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.5), (0.46, 0.48)), ease="linear"), grade=FRIO, ambient="wind",
         fx_=fx(fog=0.3))
s.draw(0, 3, lambda c, tl, u: bergen(c, tl, tl * 40), space="world_back")
titulo(s, 0.0, 3.7, "BERGEN, NORUEGA", 0.11, size=112)
titulo(s, 0.15, 3.7, "29 NOV 1970", 0.185, size=96, col=AMARILLO, sfx=None)
s.sfx(0.0, "golpe_grave", -24)
s.sfx(0.4, "maquina_escribir", -29)


def ladera(c, tl, par=0.0, base=1180, abedules=True):
    cielo_nublado(c, tl, 0xFF0A0F16, 0xFF26323F, 0xFF64748A, y1=1150)
    montes(c, tl, par * 0.6, base=base - 180, seed=51)
    c.save(); c.translate(-par, 0)
    c.drawRect(skia.Rect.MakeLTRB(-700, base, W + 900, H + 700), IL.lin(0, base, 0, base + 700, [0xFF333D48, 0xFF0D1116]))
    if abedules:
        r = np.random.default_rng(5)
        for k in range(9):          # abedules pelados de noviembre
            x = -200 + k * 190 + r.uniform(-40, 40)
            hh = r.uniform(300, 460)
            c.drawLine(x, base + 20, x + 8, base + 20 - hh, IL.S(0xFFC7CCD2, 10))
            for j in range(6):
                yy = base + 20 - hh * (0.4 + j * 0.1)
                c.drawLine(x + 4, yy, x + 4 + (40 + j * 8) * (1 if j % 2 else -1), yy - 50, IL.S(0xFF8A929C, 3))
            for j in range(5):
                c.drawLine(x - 3, base - j * 70, x + 6, base - j * 70, IL.S(0xFF1A1E22, 4))
    rocas(c, 13, base + 120, n=8, s=1.1)
    rocas(c, 14, base + 380, n=6, s=1.6)
    c.restore()


s = toma(t_nov + 0.68, "Valle rocoso con abedules pelados cerca de Bergen (paneo)",
         cam=Cam(zoom=(1.05, 1.05), center=((0.42, 0.5), (0.58, 0.5)), ease="linear"), grade=FRIO,
         ambient="wind", fx_=fx(fog=0.35))
s.draw(0, 3, lambda c, tl, u: ladera(c, tl, tl * 50), space="world_back")
titulo(s, 0.0, 3, "BERGEN, NORUEGA", 0.11, size=112, anim="none")
titulo(s, 0.0, 3, "29 NOV 1970", 0.185, size=96, col=AMARILLO, anim="none")

s = toma(t_hombre, "Padre y sus dos hijas caminan entre las rocas", cam=Cam(zoom=(1.0, 1.06),
         center=((0.5, 0.52), (0.46, 0.52)), ease="linear"), grade=FRIO, ambient="wind", fx_=fx(fog=0.3))
s.draw(0, 3, lambda c, tl, u: ladera(c, tl + 2, 120 + tl * 30), space="world_back")
p_ = s.actor("padre", x=0.78, y=0.83, facing=-1, size=0.62)
p_.do(0, 2.2, "walk", to=0.48 * W, y=0.83 * H)
n1 = s.actor("nina1", x=0.92, y=0.86, facing=-1, size=0.62)
n1.do(0, 2.2, "walk", to=0.64 * W, y=0.86 * H)
n2 = s.actor("nina2", x=1.04, y=0.85, facing=-1, size=0.62)
n2.do(0, 2.2, "walk", to=0.78 * W, y=0.85 * H)
s.draw(0, 3, lambda c, tl, u: rocas(c, 21, 1760, n=6, s=2.2, col=0xFF262D35), space="world")
s.sfx(0.1, "grava", -28)

s = toma(t_porvalle, "Los tres avanzan hacia la cámara entre la niebla", cam=Cam(zoom=(1.08, 1.0),
         center=((0.5, 0.5), (0.5, 0.52)), ease="linear"), grade=FRIO, ambient="wind", fx_=fx(fog=0.5))
s.draw(0, 3, lambda c, tl, u: ladera(c, tl + 4, -80 + tl * 10, abedules=False), space="world_back")
for nm, x, sz in (("nina2", 0.28, 0.5), ("padre", 0.47, 0.6), ("nina1", 0.64, 0.5)):
    a_ = s.actor(nm, x=x, y=0.74, facing=0, size=sz)
    a_.do(0, 2.2, "walk", to=x * W, y=0.8 * H)
    a_.do(0, 2.2, "scale_to", to=sz * 1.3)
s.sfx(0.0, "grava", -29)


def rocas_cerca(c, tl, par):
    ladera(c, tl + 6, 200 + par, abedules=True)


s = toma(t_cuando, "Una niña se detiene y señala algo entre las rocas", cam=Cam(zoom=(1.05, 1.15),
         center=((0.5, 0.55), (0.56, 0.52)), ease="out"), grade=FRIO, ambient="wind", fx_=fx(fog=0.3))
s.draw(0, 3, lambda c, tl, u: rocas_cerca(c, tl, tl * 15), space="world_back")
p_ = s.actor("padre", x=0.22, y=0.84, facing=1, size=0.66)
p_.do(0, 2, "pose", name="neutral", extra=dict(look_x=0.8))
n1 = s.actor("nina1", x=0.46, y=0.86, facing=1, size=0.66)
n1.do(0, 0.3, "walk", to=0.5 * W, y=0.86 * H)
n1.do(0.3, 2, "pose", name="point", extra=dict(mouth="o", mouth_open=0.4, brow=0.8, fear=0.4))
n2 = s.actor("nina2", x=0.33, y=0.87, facing=1, size=0.62)
n2.do(0, 2, "pose", name="scared", extra=dict(fear=0.5))
s.sfx(0.0, "grava_corta", -29)


def hallazgo(c, tl, u=None):
    """Plano lejano desde detrás de las rocas: silueta negra recostada, sin detalles, entre humo gris."""
    cielo_nublado(c, tl, 0xFF080C12, 0xFF222D3A, 0xFF5A6A7E, y1=1050)
    montes(c, tl, 10, base=880, seed=61)
    c.drawRect(skia.Rect.MakeLTRB(-700, 1020, W + 700, H + 700), IL.lin(0, 1020, 0, 1500, [0xFF2E3742, 0xFF0D1116]))
    rocas(c, 31, 1080, n=7, s=0.6)
    # silueta lejana (completamente negra, sin rasgos)
    sil = skia.Path()
    sil.addOval(skia.Rect.MakeXYWH(468, 1112, 34, 28))
    sil.addRoundRect(skia.Rect.MakeXYWH(496, 1116, 120, 26), 13, 13)
    sil.addRoundRect(skia.Rect.MakeXYWH(606, 1122, 70, 18), 9, 9)
    c.drawPath(sil, IL.P(0xFF020304))
    humo(c, tl, 570, 1120, n=16, a=0.32, spread=70, rise=620)
    # rocas grandes en primer plano (encuadre parcial, desde atrás)
    IL.stone(c, 120, 1500, 520, 330, seed=91, col=0xFF1E242B, dark=0xFF080A0D, hi=0xFF3E4752)
    IL.stone(c, 980, 1560, 560, 380, seed=92, col=0xFF1A2026, dark=0xFF07090B, hi=0xFF38414B)
    IL.stone(c, 560, 1820, 700, 300, seed=93, col=0xFF14191E, dark=0xFF050608, hi=0xFF2E353E)


s = toma(t_cuerpo, "Plano lejano desde detrás de las rocas: silueta negra recostada entre humo gris (1.5 s)",
         cam=Cam(zoom=(1.0, 1.06), center=((0.5, 0.58), (0.52, 0.57)), ease="linear"), grade=NOCHE,
         ambient="wind", fx_=fx(fog=0.35, vignette=0.75))
s.draw(0, 3, hallazgo, space="world_back")
s.sfx(0.0, "golpe_grave", -20)
s.sfx(0.1, "fuego", -30)

s = toma(t_shock, "Corte rápido: caras de shock del padre y las niñas", bg=0xFF26323F,
         cam=Cam(zoom=(1.0, 1.08), center=((0.5, 0.42), (0.5, 0.42)), ease="out", shake=[(0, 0.3, 8)]),
         grade=FRIO, ambient="wind", fx_=fx(fog=0.2))
s.draw(0, 3, lambda c, tl, u: (cielo_nublado(c, tl, 0xFF0E141C, 0xFF2E3A4A, 0xFF6A7A8E, y1=1500),
                               montes(c, tl, tl * 20, base=1300, seed=71)), space="world_back")
for nm, x, y, sz, pose in (("padre", 0.47, 0.72, 1.1, "paralizado"), ("nina1", 0.19, 0.62, 1.15, "terror"),
                           ("nina2", 0.73, 0.61, 1.15, "scared")):
    a_ = s.actor(nm, x=x, y=y, facing=0, size=sz)
    a_.do(0, 3, "pose", name=pose, extra=dict(fear=0.9))
s.sfx(0.0, "whoosh", -29)

# =================================================================== 3. LOS OBJETOS SIN ETIQUETAS
t_alred = v.at("A su alrededor")
t_parag = v.at("un paraguas")
t_botel = v.at("botellas")
t_reloj = v.at("un reloj")
t_todas = v.at("pero a todas")
t_quit = v.at("habían quitado")
t_nada = v.at("Nada decía")


def suelo_rocoso(c, tl, frost=0.5, seed=1):
    fondo(c, [0xFF2A323C, 0xFF151A20])
    r = np.random.default_rng(seed)
    for k in range(260):
        x, y = r.uniform(-300, 1400), r.uniform(-300, 2200)
        c.drawCircle(x, y, r.uniform(3, 12), IL.P(IL.mix(0xFF4A5460, 0xFF0E1216, r.random()), 0.8))
    for k in range(14):
        IL.stone(c, r.uniform(-100, 1180), r.uniform(-100, 2000), r.uniform(80, 200), r.uniform(60, 140),
                 seed=seed * 50 + k, col=0xFF3A424C, dark=0xFF12161A, hi=0xFF6A7480)
    for k in range(70):         # hierba seca escarchada
        x, y = r.uniform(-200, 1300), r.uniform(-200, 2100)
        c.drawLine(x, y, x + r.uniform(-14, 14), y - r.uniform(20, 50), IL.S(0xFF8A94A0, 2, 0.5))
    IL.frost(c, (-200, -200, 1480, 2320), tl, n=300, seed=seed + 4, a=frost)


def paraguas(c, x, y, s=1.0, rot=0.0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(s, s)
    sh = IL.P(0xFF000000, 0.5); IL.blur(sh, 16)
    c.drawOval(skia.Rect.MakeXYWH(-260, 20, 560, 60), sh)
    tela = skia.Path()
    tela.moveTo(-230, 0); tela.cubicTo(-120, -60, 120, -66, 220, -20); tela.lineTo(230, 20)
    tela.cubicTo(120, 40, -120, 50, -230, 26); tela.close()
    c.drawPath(tela, IL.lin(0, -60, 0, 50, [0xFF2C3440, 0xFF10141A]))
    for k in range(4):
        c.drawLine(-180 + k * 110, -40 + abs(k - 1.5) * 8, -170 + k * 110, 34, IL.S(0xFF07090C, 3))
    c.drawPath(tela, IL.S(0xFF000000, 6))
    c.drawLine(230, 0, 300, 6, IL.S(0xFF6E7884, 8))
    hk = skia.Path(); hk.moveTo(-230, 12); hk.lineTo(-300, 14); hk.cubicTo(-350, 16, -350, 70, -310, 70)
    c.drawPath(hk, IL.S(0xFF111418, 14))
    c.restore()


def botella(c, x, y, h, rot, col, label=False):
    c.save(); c.translate(x, y); c.rotate(rot)
    b = skia.Path()
    w = h * 0.3
    b.addRoundRect(skia.Rect.MakeXYWH(-w / 2, -h * 0.62, w, h * 0.62), 18, 18)
    b.addRoundRect(skia.Rect.MakeXYWH(-w * 0.18, -h, w * 0.36, h * 0.44), 8, 8)
    c.drawPath(b, IL.P(col, 0.85))
    c.drawPath(b, IL.S(0xFF000000, 5))
    c.drawLine(-w * 0.28, -h * 0.55, -w * 0.28, -h * 0.1, IL.S(0xFFFFFFFF, 6, 0.35))
    c.drawRect(skia.Rect.MakeXYWH(-w * 0.2, -h * 1.04, w * 0.4, h * 0.06), IL.P(0xFF5A6470))
    if label:      # marca raspada: sólo restos de papel
        c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 6, -h * 0.42, w - 12, h * 0.16), IL.P(0xFFC8CCD0, 0.25))
    c.restore()


def reloj(c, x, y, s, tl):
    c.save(); c.translate(x, y); c.scale(s, s)
    for sg in (-1, 1):
        c.drawRoundRect(skia.Rect.MakeXYWH(-70, sg * 150 - (60 if sg < 0 else -10) - 60, 140, 170), 20, 20,
                        IL.P(0xFF1C2026))
    c.drawCircle(0, 0, 170, IL.lin(-170, -170, 170, 170, [0xFFB8C0CA, 0xFF4E5662]))
    c.drawCircle(0, 0, 150, IL.P(0xFFE2E6EA))
    c.drawCircle(0, 0, 150, IL.S(0xFF000000, 6))
    for k in range(12):
        a = k / 12 * 6.2832
        c.drawLine(math.sin(a) * 120, -math.cos(a) * 120, math.sin(a) * 138, -math.cos(a) * 138, IL.S(0xFF1A1E24, 6))
    # agujas detenidas (no avanzan)
    for ang, L, w in ((-40, 80, 10), (62, 118, 7)):
        a = math.radians(ang)
        c.drawLine(0, 0, math.sin(a) * L, -math.cos(a) * L, IL.S(0xFF0E1014, w))
    sec = math.radians(200 + (2 if (tl * 1.1) % 1 < 0.08 else 0))      # el segundero tiembla, pero no avanza
    c.drawLine(0, 0, math.sin(sec) * 130, -math.cos(sec) * 130, IL.S(0xFFB02A24, 3))
    c.drawCircle(0, 0, 10, IL.P(0xFF0E1014))
    cr = skia.Path(); cr.moveTo(-90, -100); cr.lineTo(-30, -40); cr.lineTo(-50, 10); cr.lineTo(20, 60)
    c.drawPath(cr, IL.S(0xFFFFFFFF, 3, 0.7))
    c.drawCircle(0, 0, 150, IL.P(0xFFAFC6E4, 0.12))
    c.restore()


def objetos(c, tl, u=None):
    suelo_rocoso(c, tl, 0.5, seed=3)
    paraguas(c, 360, 640, 0.7, -18)
    botella(c, 760, 900, 260, 70, 0xFF3E5A50, True)
    botella(c, 300, 1120, 220, -60, 0xFF6E8AA0, True)
    reloj(c, 700, 1300, 0.45, tl)
    IL.stone(c, 900, 520, 160, 110, seed=5, col=0xFF3A424C, dark=0xFF12161A, hi=0xFF6A7480)


s = toma(t_mujer, "Vista desde arriba: objetos dispersos entre las rocas", cam=Cam(zoom=(1.25, 1.05),
         center=((0.5, 0.5), (0.5, 0.48)), ease="out", rot=(4, 0)), grade=FRIO, ambient="wind",
         fx_=fx(fog=0.15, vignette=0.7))
s.draw(0, 3, objetos, space="world_back")
s.sfx(0.2, "grava_corta", -30)

s = toma(t_parag, "Primer plano: paraguas sobre las rocas escarchadas", cam=Cam(zoom=(1.0, 1.12),
         center=((0.45, 0.45), (0.5, 0.45)), ease="linear"), grade=FRIO, ambient="wind", fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (suelo_rocoso(c, tl, 0.7, seed=5), paraguas(c, 520, 860, 1.5, -12)), space="world_back")
s.sfx(0.0, "whoosh", -30)

s = toma(t_botel, "Primer plano: botellas sin marca", cam=Cam(zoom=(1.12, 1.0), center=((0.5, 0.45), (0.46, 0.45)),
         ease="linear"), grade=FRIO, ambient="wind", fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (suelo_rocoso(c, tl, 0.6, seed=7), botella(c, 360, 1060, 620, -8, 0xFF3E5A50, True),
                               botella(c, 700, 1120, 520, 12, 0xFF6E8AA0, True)), space="world_back")
s.sfx(0.1, "drop", -30)

s = toma(t_reloj, "Primer plano: reloj detenido", cam=Cam(zoom=(1.0, 1.15), center=((0.5, 0.46), (0.47, 0.44)),
         ease="in"), grade=FRIO, ambient="wind", fx_=fx(vignette=0.72))
s.draw(0, 3, lambda c, tl, u: (suelo_rocoso(c, tl, 0.5, seed=9), reloj(c, 480, 860, 1.6, tl)), space="world_back")
s.sfx(0.0, "tick", -27)
s.sfx(0.5, "tick", -29)


def prenda(c, tl, hole=False, k=1.0):
    """Interior de un abrigo: forro, costura del cuello y el hueco donde estuvo la etiqueta."""
    fondo(c, [0xFF0E1218, 0xFF05070A])
    c.save(); c.translate(540, 900)
    coat = skia.Path()
    coat.moveTo(-420, -520); coat.cubicTo(-200, -600, 200, -600, 420, -520); coat.lineTo(460, 700)
    coat.lineTo(-460, 700); coat.close()
    c.drawPath(coat, IL.lin(0, -600, 0, 700, [0xFF39404C, 0xFF1A1F27]))
    c.drawPath(coat, IL.S(0xFF000000, 8))
    lin_ = skia.Path(); lin_.addRoundRect(skia.Rect.MakeXYWH(-330, -440, 660, 1060), 40, 40)
    c.drawPath(lin_, IL.lin(-330, -440, 330, 600, [0xFF5A6474, 0xFF2E3542]))
    for i in range(-6, 7):
        c.drawLine(i * 50, -440, i * 50 + 20, 620, IL.S(0xFF4A5462, 3, 0.6))
    c.drawPath(lin_, IL.S(0xFF000000, 6))
    # costura del cuello
    sew = skia.Path(); sew.moveTo(-300, -380); sew.quadTo(0, -430, 300, -380)
    eff = skia.DashPathEffect.Make([18, 12], 0)
    st = IL.S(0xFFD0D6DE, 4, 0.8); st.setPathEffect(eff)
    c.drawPath(sew, st)
    # hueco rectangular donde estaba la etiqueta + hilos cortados
    r = skia.Rect.MakeXYWH(-120, -360, 240, 110)
    if hole:
        c.drawRect(r, IL.P(0xFF262C36))
        st2 = IL.S(0xFFE6EAF0, 3, 0.9); st2.setPathEffect(skia.DashPathEffect.Make([10, 10], 0))
        c.drawRect(r, st2)
        rr = np.random.default_rng(4)
        for k2 in range(12):
            x0 = -120 + rr.random() * 240
            y0 = -360 if k2 % 2 else -250
            c.drawLine(x0, y0, x0 + rr.normal(0, 10), y0 + (14 if k2 % 2 else -14) + rr.normal(0, 5),
                       IL.S(0xFFE6EAF0, 2.5))
    else:
        c.drawRect(r, IL.S(0xFFE6EAF0, 3, 0.4 * k))
    c.restore()


s = toma(t_todas, "Mano con guante muestra la prenda: le arrancaron la etiqueta", bg=0xFF05070A,
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.48), (0.5, 0.45)), ease="linear"), grade=INTERIOR,
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: prenda(c, tl, hole=True), space="world_back")
s.draw(0, 3, lambda c, tl, u: mano_guante(c, 860 - 30 * min(1, tl), 640 + 20 * math.sin(tl * 2), 1.3, -35),
       space="world")
s.sfx(0.0, "papel", -28)

s = toma(t_quit, "Primer plano del hueco de costura donde estuvo la etiqueta — texto SIN ETIQUETAS", bg=0xFF05070A,
         cam=Cam(zoom=(2.2, 2.6), center=((0.5, 0.33), (0.5, 0.32)), ease="linear"), grade=INTERIOR,
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: prenda(c, tl, hole=True), space="world_back")
titulo(s, 0.85, 3, "SIN ETIQUETAS", 0.13, size=140, col=AMARILLO, sfx=None)
s.sfx(0.85, "sello", -22)


def ficha(c, tl, u=None):
    fondo(c, [0xFF10151C, 0xFF05070A])
    c.save(); c.translate(500, 860); c.rotate(-3)
    sh = IL.P(0xFF000000, 0.6); IL.blur(sh, 24)
    c.drawRect(skia.Rect.MakeXYWH(-360, -400, 740, 820), sh)
    c.drawRect(skia.Rect.MakeXYWH(-380, -420, 740, 820), IL.lin(0, -420, 0, 400, [0xFFD8DAD4, 0xFFB8BCB8]))
    f = font(MONO, 38)
    lines = [("BERGEN POLITIKAMMER", 0), ("SAK: 1970/ISDAL", 1), ("", 2), ("NAVN:   ????", 3), ("ALDER:  ~40", 4),
             ("NASJON: UKJENT", 5), ("ID:     INGEN", 6)]
    n_typed = int(len("".join(x for x, _ in lines)) * min(1, tl / 1.2))
    cnt = 0
    for txt, i in lines:
        show = txt[: max(0, n_typed - cnt)]
        cnt += len(txt)
        c.drawString(show, -330, -320 + i * 80, f, IL.P(0xFF14181E))
    # foto vacía
    c.drawRect(skia.Rect.MakeXYWH(140, -120, 180, 230), IL.P(0xFF20262E))
    c.drawString("?", 200, 30, font(SANS_B, 110), IL.P(0xFF5A6470))
    c.restore()


s = toma(t_nada, "Ficha policial que se escribe sola: NAVN ???? · ID INGEN", bg=0xFF05070A,
         cam=Cam(zoom=(1.0, 1.1), center=((0.48, 0.45), (0.46, 0.44)), ease="linear"), grade=INTERIOR,
         fx_=fx(vignette=0.7))
s.draw(0, 3, ficha, space="world_back")
s.sfx(0.0, "maquina_escribir", -28)

# =================================================================== 4. LAS MALETAS DE LA ESTACIÓN
t_tres = v.at("Tres días")
t_enc = v.at("encontró sus maletas")
t_est = v.at("la estación")
t_adentro = v.at("Adentro")
t_lentes = v.at("lentes")
t_dinero = v.at("dinero")
t_libreta = v.at("una libreta")
t_notas2 = v.at("notas en código", after=42.0)


def estacion(c, tl, par=0.0, tren=True):
    fondo(c, [0xFF04060A, 0xFF0C121C, 0xFF04060A])
    c.save(); c.translate(-par, 0)
    # techo con tubos de neón fríos
    for k in range(7):
        x = -200 + k * 260
        fl = 1.0 if (k != 4 or (tl * 9) % 1 > 0.2) else 0.3
        glow(c, x + 90, 330, 160, 0xFFB8E0FF, 0.32 * fl, 60)
        c.drawRoundRect(skia.Rect.MakeXYWH(x, 320, 180, 18), 9, 9, IL.P(IL.mix(0xFF2A3440, 0xFFEAF6FF, fl)))
    c.drawRect(skia.Rect.MakeLTRB(-600, 260, 2200, 300), IL.P(0xFF0A0E14))
    # letrero
    c.drawRect(skia.Rect.MakeXYWH(140, 430, 560, 110), IL.P(0xFF16324E))
    c.drawRect(skia.Rect.MakeXYWH(140, 430, 560, 110), IL.S(0xFFEAF2FA, 4))
    c.drawString("BERGEN STASJON", 175, 505, font(SANS_B, 52), IL.P(0xFFEAF2FA))
    # reloj de andén
    c.drawCircle(900, 490, 70, IL.P(0xFFE6EAEE)); c.drawCircle(900, 490, 70, IL.S(0xFF000000, 6))
    c.drawLine(900, 490, 900, 440, IL.S(0xFF000000, 6)); c.drawLine(900, 490, 935, 505, IL.S(0xFF000000, 5))
    c.restore()
    # tren que pasa (ventanas blancas frías)
    if tren:
        tx = -1600 + (tl * 1300) % 3600
        c.drawRoundRect(skia.Rect.MakeXYWH(tx, 700, 2600, 520), 30, 30, IL.lin(0, 700, 0, 1220, [0xFF3A4A5E, 0xFF161E28]))
        for k in range(14):
            wx = tx + 60 + k * 180
            c.drawRect(skia.Rect.MakeXYWH(wx, 780, 120, 150), IL.P(0xFFCFE4F6, 0.85))
            c.drawRect(skia.Rect.MakeXYWH(wx, 780, 120, 150), IL.S(0xFF0A0E14, 5))
        c.drawRect(skia.Rect.MakeXYWH(tx, 1000, 2600, 26), IL.P(0xFFB02A24, 0.8))
    c.drawRect(skia.Rect.MakeLTRB(-600, 1220, W + 600, H + 600), IL.lin(0, 1220, 0, 1800, [0xFF3A424C, 0xFF0A0D12]))
    c.drawRect(skia.Rect.MakeLTRB(-600, 1220, W + 600, 1250), IL.P(0xFFD9DEE4, 0.7))


s = toma(t_tres, "Estación de tren de los 70 con neón frío; pasa un tren", bg=0xFF04060A,
         cam=Cam(zoom=(1.0, 1.06), center=((0.5, 0.45), (0.53, 0.45)), ease="linear"), grade=INTERIOR,
         ambient="room", fx_=fx(fog=0.12, vignette=0.65))
s.draw(0, 3, lambda c, tl, u: estacion(c, tl, tl * 20), space="world_back")
s.sfx(0.0, "tren_lejano", -27)


def maleta(c, x, y, w, h, open_k, col=0xFF2E3A48, contenido=None, tl=0.0):
    """Maleta de los 70 vista de frente-arriba; open_k abre la tapa."""
    c.save(); c.translate(x, y)
    sh = IL.P(0xFF000000, 0.5); IL.blur(sh, 20)
    c.drawRect(skia.Rect.MakeXYWH(-w / 2 + 14, -h / 2 + 20, w, h), sh)
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 22, 22, IL.P(0xFF14191F))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36), 14, 14,
                    IL.lin(0, -h / 2, 0, h / 2, [0xFF4A5462, 0xFF2A313C]))
    if contenido:
        c.save(); c.clipRect(skia.Rect.MakeXYWH(-w / 2 + 18, -h / 2 + 18, w - 36, h - 36))
        contenido(c, tl, w, h)
        c.restore()
    # tapa que se levanta (se encoge hacia arriba)
    lid_h = h * (1 - open_k)
    if lid_h > 2:
        c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, lid_h), 22, 22, IL.lin(0, -h / 2, 0, h / 2,
                        [IL.mix(col, 0xFFFFFFFF, 0.15), col]))
        c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, lid_h), 22, 22, IL.S(0xFF000000, 7))
        for sx in (-w * 0.3, w * 0.3):
            c.drawRect(skia.Rect.MakeXYWH(sx - 22, -h / 2 + lid_h - 30, 44, 30), IL.P(0xFFB8C0CA))
    else:
        lid = skia.Rect.MakeXYWH(-w / 2, -h / 2 - h * 0.35, w, h * 0.35)
        c.drawRoundRect(lid, 22, 22, IL.lin(0, -h, 0, -h / 2, [IL.mix(col, 0xFF000000, 0.4), col]))
        c.drawRoundRect(lid, 22, 22, IL.S(0xFF000000, 7))
    c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h), 22, 22, IL.S(0xFF000000, 7))
    c.restore()


def cont_ropa(c, tl, w, h):
    for k in range(5):
        c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 + 40 + k * 20, -h / 2 + 50 + k * 70, w - 120, 90), 20, 20,
                        IL.P([0xFF5A6678, 0xFF3A4454, 0xFF6E7A8A, 0xFF2E3644, 0xFF4E5A6A][k]))


def consigna(c, tl, u=None):
    fondo(c, [0xFF0A0E14, 0xFF161D26, 0xFF080A0E])
    for k in range(8):     # casilleros de consigna
        x = -100 + k * 170
        c.drawRect(skia.Rect.MakeXYWH(x, 300, 160, 700), IL.P(0xFF2A3440))
        c.drawRect(skia.Rect.MakeXYWH(x, 300, 160, 700), IL.S(0xFF0A0E14, 6))
        c.drawString(f"{31 + k}", x + 50, 380, font(SANS_B, 40), IL.P(0xFFAFC0D2))
    glow(c, 540, 200, 500, 0xFFB8E0FF, 0.25, 140)
    c.drawRect(skia.Rect.MakeLTRB(-600, 1180, W + 600, H + 600), IL.lin(0, 1180, 0, 1700, [0xFF3A424C, 0xFF0A0D12]))


s = toma(t_enc, "Un policía abre la primera maleta", bg=0xFF0A0E14, cam=Cam(zoom=(1.0, 1.08),
         center=((0.5, 0.55), (0.52, 0.55)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.65))
s.draw(0, 3, consigna, space="world_back")
po = s.actor("policia", x=0.3, y=0.86, facing=1, size=0.8)
po.do(0, 2, "pose", name="hold", extra=dict(look_x=0.7, look_y=0.6, brow=0.4))
s.draw(0, 3, lambda c, tl, u: maleta(c, 680, 1420, 460, 300, min(1, max(0, (tl - 0.3) / 0.6)), contenido=cont_ropa,
                                     tl=tl), space="world")
s.sfx(0.25, "cierre_maleta", -27)

s = toma(t_est, "Vista desde arriba: se abre la segunda maleta", bg=0xFF0A0E14, cam=Cam(zoom=(1.15, 1.25),
         center=((0.5, 0.5), (0.5, 0.48)), ease="linear", rot=(-3, 0)), grade=INTERIOR, ambient="room",
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (mesa(c, 0xFF1A2028),
                               maleta(c, 540, 980, 820, 560, min(1, max(0, (tl - 0.2) / 0.5)), col=0xFF3A2E2A,
                                      contenido=cont_ropa, tl=tl)), space="world_back")
s.sfx(0.15, "cierre_maleta", -28)


def cont_pelucas(c, tl, w, h):
    """Dos pelucas oscuras (melena corta) dobladas dentro de la maleta."""
    for i, (x, y, rot) in enumerate(((-160, -30, -12), (150, 50, 15))):
        c.save(); c.translate(x, y); c.rotate(rot); c.scale(1.45, 1.45)
        col = [0xFF1E161C, 0xFF2A1E18][i]
        hair = skia.Path()
        hair.moveTo(-74, 40); hair.cubicTo(-100, -40, -70, -128, 0, -122); hair.cubicTo(70, -128, 100, -40, 74, 40)
        hair.cubicTo(80, 90, 60, 120, 50, 128); hair.lineTo(36, 20); hair.cubicTo(30, -40, -30, -40, -36, 20)
        hair.lineTo(-50, 128); hair.cubicTo(-60, 120, -80, 90, -74, 40); hair.close()
        c.drawPath(hair, IL.lin(-80, -120, 80, 120, [IL.mix(col, 0xFFFFFFFF, 0.12), col]))
        for k in range(7):
            c.drawLine(-50 + k * 16, -100, -60 + k * 20, 110, IL.S(IL.mix(col, 0xFFFFFFFF, 0.25), 3, 0.6))
        c.drawPath(hair, IL.S(0xFF000000, 4))
        hl = skia.Path(); hl.moveTo(-40, -100); hl.quadTo(0, -118, 34, -96)
        c.drawPath(hl, IL.S(0xFF9AA6B8, 6, 0.5))
        c.restore()


s = toma(t_adentro, "Dentro de la maleta: pelucas", bg=0xFF0A0E14, cam=Cam(zoom=(1.4, 1.6),
         center=((0.5, 0.52), (0.48, 0.52)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: (mesa(c, 0xFF1A2028), maleta(c, 540, 1000, 820, 560, 1.0, col=0xFF2E3A48,
                                                           contenido=cont_pelucas, tl=tl)), space="world_back")
s.sfx(0.0, "whoosh", -30)


def lentes_obj(c, tl, u=None):
    mesa(c, 0xFF141A22)
    glow(c, 540, 900, 520, 0xFF9AB4D4, 0.2, 120)
    c.save(); c.translate(540, 900); c.rotate(-8)
    for sx in (-170, 170):
        c.drawCircle(sx, 0, 140, IL.P(0xFF9FB8D4, 0.22))
        c.drawCircle(sx, 0, 140, IL.S(0xFF0A0C10, 16))
        a = skia.Path(); a.addArc(skia.Rect.MakeXYWH(sx - 100, -100, 200, 200), 200, 50)
        c.drawPath(a, IL.S(0xFFFFFFFF, 8, 0.6))
    br = skia.Path(); br.moveTo(-30, -20); br.quadTo(0, -50, 30, -20)
    c.drawPath(br, IL.S(0xFF0A0C10, 14))
    c.drawLine(-310, -20, -420, 60, IL.S(0xFF0A0C10, 12)); c.drawLine(310, -20, 420, 60, IL.S(0xFF0A0C10, 12))
    c.restore()


s = toma(t_lentes, "Lentes sin graduación", bg=0xFF141A22, cam=Cam(zoom=(1.0, 1.12), center=((0.5, 0.47), (0.5, 0.46)),
         ease="out"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
s.draw(0, 3, lentes_obj, space="world_back")
s.sfx(0.0, "click", -28)


def billetes(c, tl, u=None):
    """Forro de la maleta abierto con billetes escondidos."""
    fondo(c, [0xFF2A313C, 0xFF151A20])
    k = min(1.0, tl / 0.3)
    for i in range(6):
        c.save(); c.translate(300 + i * 90, 820 + i * 40); c.rotate(-12 + i * 5)
        c.drawRect(skia.Rect.MakeXYWH(-180, -80, 360, 160), IL.lin(-180, 0, 180, 0, [0xFF7E9488, 0xFF5A6E64]))
        c.drawRect(skia.Rect.MakeXYWH(-180, -80, 360, 160), IL.S(0xFF1A221E, 4))
        c.drawCircle(-90, 0, 46, IL.S(0xFF2E3A34, 4))
        c.drawString("100", 30, 20, font(SANS_B, 50), IL.P(0xFF2E3A34))
        c.restore()
    # el forro levantado (se retira)
    c.save(); c.translate(0, -1000 * k)
    c.drawRect(skia.Rect.MakeLTRB(-200, 500, 1300, 1500), IL.lin(0, 500, 0, 1500, [0xFF4A5462, 0xFF2E3542]))
    for i in range(-6, 30):
        c.drawLine(i * 50, 500, i * 50 + 20, 1500, IL.S(0xFF3E4756, 3, 0.6))
    c.drawLine(-200, 1500, 1300, 1500, IL.S(0xFF000000, 8))
    c.restore()


s = toma(t_dinero, "Billetes escondidos en el forro", bg=0xFF151A20, cam=Cam(zoom=(1.1, 1.0),
         center=((0.5, 0.48), (0.5, 0.5)), ease="out"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
s.draw(0, 3, billetes, space="world_back")
s.sfx(0.0, "papel", -28)

s = toma(t_libreta, "La libreta aparece entre la ropa", bg=0xFF06080B, cam=Cam(zoom=(0.9, 1.0),
         center=((0.5, 0.5), (0.5, 0.48)), ease="out", rot=(6, 0)), grade=INTERIOR, ambient="room",
         fx_=fx(vignette=0.72))
s.draw(0, 3, lambda c, tl, u: libreta(c, tl, glitch=0.0, k_glow=0.2 + 0.4 * min(1, tl)), space="world_back")
s.sfx(0.0, "papel", -29)

s = toma(t_notas2, "Zoom a la libreta: las letras del código se mueven como glitch", bg=0xFF06080B,
         cam=Cam(zoom=(1.5, 2.3), center=((0.42, 0.36), (0.4, 0.34)), ease="in"), grade=INTERIOR,
         fx_=fx(vignette=0.75))
s.draw(0, 3, lambda c, tl, u: libreta(c, tl + 5, glitch=0.5 + tl * 0.4, k_glow=1.2), space="world_back")
s.sfx(0.1, "glitch", -27)
s.sfx(0.6, "static", -30)

# =================================================================== 5. HOTELES
t_hot = v.at("En los hoteles")
t_pag = v.at("pagaba")
t_camb = v.at("cambiaba")
t_casi = v.at("y casi nunca")
t_salia = v.at("salía")

FIRMAS = [("Claudia Tielt", 0), ("Geneviève Lancier", 1), ("Vera Jarle", 2), ("Finella Lorck", 3),
          ("Alexia Zarne-Merchez", 4), ("Elisabeth Leenhouwfr", 5)]


def registro(c, tl, u=None):
    fondo(c, [0xFF2A1E18, 0xFF120C0A])            # mostrador de madera bajo luz de hotel (cálida)
    glow(c, 540, 700, 700, LUZ_HOTEL, 0.22, 180)
    c.save(); c.translate(540, 920); c.rotate(-2)
    c.drawRect(skia.Rect.MakeXYWH(-460, -620, 920, 1240), IL.P(0xFF0E0A08, 0.6))
    c.drawRect(skia.Rect.MakeXYWH(-450, -640, 900, 1240), IL.lin(0, -640, 0, 600, [0xFFE6E2D6, 0xFFC8C2B2]))
    c.drawLine(0, -640, 0, 600, IL.S(0xFF8A8478, 4))
    c.drawString("HOTEL — GJESTEBOK", -420, -570, font(SANS_B, 34), IL.P(0xFF3A3428))
    for k in range(13):
        c.drawLine(-430, -500 + k * 80, 430, -500 + k * 80, IL.S(0xFF9AA6B4, 2, 0.6))
    n = int(min(len(FIRMAS), 1 + tl / 0.34))
    for i in range(n):
        name, st = FIRMAS[i]
        c.save(); c.translate(-400 + (i % 2) * 20, -440 + i * 160)
        c.skew(-0.25 + st * 0.08, 0)
        c.scale(1 + (st % 3) * 0.12, 1 - (st % 2) * 0.1)
        c.drawString(name, 0, 0, font(SERIF_I if st % 2 == 0 else MONO, 46 - st * 2), IL.P(0xFF14203A))
        c.restore()
        c.drawString(f"{(i * 7 + 3) % 30 + 1:02d}.{10 + i % 2}.70", 220, -440 + i * 160, font(MONO, 30),
                     IL.P(0xFF4A4438))
    c.restore()


s = toma(t_hot, "Libro de registro del hotel con firmas distintas", bg=0xFF120C0A, cam=Cam(zoom=(1.2, 1.05),
         center=((0.48, 0.42), (0.5, 0.48)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.65))
s.draw(0, 3, registro, space="world_back")
s.sfx(0.0, "campana_hotel", -28)
for i in range(6):
    s.sfx(0.05 + i * 0.34, "scratch", -30)


def pago(c, tl, u=None):
    fondo(c, [0xFF2A1E18, 0xFF0E0A08])
    glow(c, 700, 500, 600, LUZ_HOTEL, 0.28, 160)
    c.drawRect(skia.Rect.MakeLTRB(-600, 1000, W + 600, H + 600), IL.lin(0, 1000, 0, 1600, [0xFF3A2A20, 0xFF120C0A]))
    c.drawLine(-600, 1000, W + 600, 1000, IL.S(0xFF000000, 8))
    # timbre de mostrador
    c.drawOval(skia.Rect.MakeXYWH(700, 960, 220, 60), IL.P(0xFF1A1A1E))
    bell = skia.Path(); bell.addArc(skia.Rect.MakeXYWH(720, 860, 180, 200), 180, 180)
    c.drawPath(bell, IL.lin(720, 860, 900, 960, [0xFFF0E2C0, 0xFF8A7A5A]))
    c.drawPath(bell, IL.S(0xFF000000, 5))
    # billetes que se dejan sobre el mostrador
    k = min(1.0, tl / 0.6)
    for i in range(3):
        c.save(); c.translate(380 + i * 30, 1040 - 260 * (1 - k) + i * 8); c.rotate(-8 + i * 6)
        c.drawRect(skia.Rect.MakeXYWH(-170, -60, 340, 120), IL.lin(-170, 0, 170, 0, [0xFF8A9A8E, 0xFF5E6E64]))
        c.drawRect(skia.Rect.MakeXYWH(-170, -60, 340, 120), IL.S(0xFF1A221E, 4))
        c.drawString("KRONER", -60, 15, font(SANS_B, 34), IL.P(0xFF2E3A34))
        c.restore()
    mano_guante(c, 420, 900 - 260 * (1 - k) + 40 * k, 1.25, 160)


s = toma(t_pag, "Una mano con guante paga en efectivo en el mostrador", bg=0xFF0E0A08, cam=Cam(zoom=(1.0, 1.1),
         center=((0.48, 0.5), (0.46, 0.52)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.65))
s.draw(0, 3, pago, space="world_back")
s.sfx(0.3, "papel", -28)
s.sfx(0.9, "campana_hotel", -27)


def pasillo(c, tl, u=None):
    """Pasillo de hotel con puertas numeradas en perspectiva; apliques de luz cálida."""
    fondo(c, [0xFF0E0A08, 0xFF1E1610, 0xFF0A0706])
    vx, vy = 540, 820
    c.drawRect(skia.Rect.MakeLTRB(-600, vy, W + 600, H + 600), IL.lin(0, vy, 0, 1800, [0xFF241A14, 0xFF3A2620]))
    for k in range(12):          # alfombra con rayas en perspectiva
        c.drawLine(vx, vy, -600 + k * 210, H + 300, IL.S(0xFF1A120E, 6, 0.6))
    for side in (-1, 1):
        for k in range(5):
            d = 1 / (1 + k * 0.75)
            x0 = vx + side * 620 * d
            x1 = vx + side * 620 / (1 + (k + 0.55) * 0.75)
            yt, yb = vy - 560 * d, vy + 900 * d
            yt1, yb1 = vy - 560 / (1 + (k + 0.55) * 0.75), vy + 900 / (1 + (k + 0.55) * 0.75)
            door = skia.Path(); door.moveTo(x0, yt); door.lineTo(x1, yt1); door.lineTo(x1, yb1); door.lineTo(x0, yb)
            door.close()
            c.drawPath(door, IL.P(0xFF3A2418))
            c.drawPath(door, IL.S(0xFF000000, max(2, 6 * d)))
            num = str(400 + k * 2 + (1 if side > 0 else 0))
            c.drawString(num, (x0 + x1) / 2 - 24 * d, yt + 140 * d, font(SANS_B, 60 * d), IL.P(0xFFE8D2A8))
            lx = vx + side * 640 / (1 + (k + 0.8) * 0.75)
            glow(c, lx, vy - 300 / (1 + (k + 0.8) * 0.75), 60 * d + 20, LUZ_HOTEL, 0.6, 20)
    glow(c, vx, vy, 120, LUZ_HOTEL, 0.25, 50)


s = toma(t_camb, "Pasillo de hotel con puertas numeradas", bg=0xFF0E0A08, cam=Cam(zoom=(1.0, 1.25),
         center=((0.5, 0.45), (0.5, 0.43)), ease="in"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
s.draw(0, 3, pasillo, space="world_back")
s.sfx(0.0, "footsteps", -29)


def puerta_luz(c, tl, u=None):
    fondo(c, [0xFF0A0706, 0xFF140E0C])
    c.drawRect(skia.Rect.MakeXYWH(220, 0, 640, 1240), IL.lin(0, 0, 0, 1240, [0xFF2A1A12, 0xFF1A100C]))
    c.drawRect(skia.Rect.MakeXYWH(220, 0, 640, 1240), IL.S(0xFF000000, 10))
    c.drawString("413", 470, 300, font(SANS_B, 90), IL.P(0xFFC8B088))
    c.drawCircle(780, 700, 22, IL.P(0xFFB8A070))
    c.drawRect(skia.Rect.MakeLTRB(-600, 1250, W + 600, H + 600), IL.lin(0, 1250, 0, 1700, [0xFF2A1C16, 0xFF0A0706]))
    # luz bajo la puerta + sombra de pasos que cruzan por dentro
    glow(c, 540, 1250, 300, LUZ_HOTEL, 0.5, 60)
    c.drawRect(skia.Rect.MakeXYWH(230, 1236, 620, 16), IL.P(LUZ_HOTEL))
    for k in range(2):
        sx = 260 + ((tl * 260 + k * 90) % 760)
        if 230 < sx < 820:
            c.drawRect(skia.Rect.MakeXYWH(sx, 1236, 50, 16), IL.P(0xFF0A0706, 0.9))


s = toma(t_casi, "Luz bajo una puerta: alguien camina adentro", bg=0xFF0A0706, cam=Cam(zoom=(1.1, 1.3),
         center=((0.5, 0.6), (0.5, 0.64)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.72))
s.draw(0, 3, puerta_luz, space="world_back")
s.sfx(0.1, "step", -29)
s.sfx(0.5, "step", -30)


def cortina(c, tl, u=None):
    """Ventana de la habitación de noche: la cortina se mueve; afuera la calle fría y lluviosa."""
    fondo(c, [0xFF0E0A08, 0xFF1A120E])
    c.drawRect(skia.Rect.MakeXYWH(200, 300, 680, 1000), IL.lin(0, 300, 0, 1300, [0xFF0A1220, 0xFF1E2A3A]))
    for k in range(7):
        c.drawRect(skia.Rect.MakeXYWH(240 + k * 90, 900 - (k * 37) % 200, 70, 400), IL.P(0xFF101826))
        c.drawRect(skia.Rect.MakeXYWH(255 + k * 90, 950 - (k * 37) % 200, 18, 24), IL.P(0xFFD8E4F0, 0.5))
    c.drawLine(540, 300, 540, 1300, IL.S(0xFF0A0706, 14)); c.drawLine(200, 800, 880, 800, IL.S(0xFF0A0706, 14))
    c.drawRect(skia.Rect.MakeXYWH(200, 300, 680, 1000), IL.S(0xFF000000, 16))
    for side in (-1, 1):
        sway = math.sin(tl * 2.2 + side) * 40 + (60 if side < 0 else 0) * math.sin(tl * 1.3) ** 2
        p = skia.Path()
        x0 = 140 if side < 0 else 940
        x1 = x0 + side * -260 + side * -sway
        p.moveTo(x0, 240); p.lineTo(x1, 240)
        p.cubicTo(x1 - side * 30, 700, x1 + side * 40 * math.sin(tl * 3), 1100, x1 - side * 20, 1400)
        p.lineTo(x0, 1400); p.close()
        c.drawPath(p, IL.lin(x0, 0, x1, 0, [0xFF5A3A2A, 0xFF8A5E40]))
        for k in range(4):
            xx = x0 + (x1 - x0) * (k + 1) / 5
            c.drawLine(xx, 260, xx + side * 10 * math.sin(tl * 2 + k), 1380, IL.S(0xFF3A2418, 5, 0.6))
        c.drawPath(p, IL.S(0xFF000000, 6))
    glow(c, 960, 200, 260, LUZ_HOTEL, 0.3, 80)


s = toma(t_salia, "Una cortina se mueve en la ventana del hotel", bg=0xFF0E0A08, cam=Cam(zoom=(1.0, 1.1),
         center=((0.5, 0.45), (0.52, 0.45)), ease="linear"), grade=INTERIOR, ambient="rain", fx_=fx(vignette=0.7))
s.draw(0, 3, cortina, space="world_back")
s.sfx(0.0, "whoosh_rev", -30)

# =================================================================== 6. ¿SUICIDIO?
t_dijo = v.at("La policía dijo")
t_pero = v.at("pero en su cuerpo")
t_decenas = v.at("decenas")
t_humo = v.at("y humo")
t_viva = v.at("Seguía viva")
t_cuando2 = v.at("cuando empezó")
t_hombre2 = v.at("y un hombre aseguró")


def expediente(c, tl, sello_k=0.0, cerrado=False, conf=False, slam=0.0):
    fondo(c, [0xFF10151C, 0xFF05070A])
    glow(c, 540, 820, 600, 0xFF8FA6C4, 0.18, 160)
    c.save(); c.translate(520, 900); c.rotate(-3)
    sh = IL.P(0xFF000000, 0.6); IL.blur(sh, 26)
    c.drawRect(skia.Rect.MakeXYWH(-380, -520, 780, 1060), sh)
    c.drawRect(skia.Rect.MakeXYWH(-400, -540, 780, 1060), IL.lin(0, -540, 0, 520, [0xFF9A8E70, 0xFF7A6E54]))
    c.drawRect(skia.Rect.MakeXYWH(-400, -540, 780, 1060), IL.S(0xFF2A2418, 5))
    c.drawRect(skia.Rect.MakeXYWH(-140, -600, 260, 70), IL.P(0xFF9A8E70))
    f = font(MONO, 40)
    c.drawString("POLITIET · BERGEN", -350, -440, f, IL.P(0xFF2A2418))
    c.drawString("SAK 1970 / ISDAL", -350, -380, f, IL.P(0xFF2A2418))
    if conf:
        c.drawString("STRENGT HEMMELIG", -350, -300, font(MONO, 34), IL.P(0xFF2A2418))
    if not cerrado:
        for k in range(9):
            c.drawLine(-350, 40 + k * 60, 300 - (k * 53) % 200, -240 + k * 60, IL.S(0xFF4A4232, 6, 0.6))
    if sello_k > 0:
        txt = "CONFIDENCIAL" if conf else "SUICIDIO"
        sc = 1 + 1.2 * (1 - sello_k) ** 2
        c.save(); c.translate(-10, -120); c.rotate(-14); c.scale(sc, sc)
        ff = font(FONT_ANTON, 150 if not conf else 120)
        w = ff.measureText(txt)
        a = min(1.0, sello_k * 2)
        c.drawRoundRect(skia.Rect.MakeXYWH(-w / 2 - 30, -150, w + 60, 190), 14, 14, IL.S(ROJO, 12, 0.9 * a))
        c.drawString(txt, -w / 2, 0, ff, IL.P(ROJO, 0.9 * a))
        c.restore()
    c.restore()


s = toma(t_dijo, "Sello rojo sobre el expediente: SUICIDIO", bg=0xFF05070A, cam=Cam(zoom=(1.0, 1.1),
         center=((0.48, 0.5), (0.48, 0.52)), ease="linear", shake=[(0.5, 0.75, 10)]), grade=INTERIOR,
         fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: expediente(c, tl, sello_k=min(1, max(0, (tl - 0.35) / 0.15))), space="world_back")
s.sfx(0.48, "sello", -20)


def informe(c, tl, u=None):
    fondo(c, [0xFF0C1016, 0xFF05070A])
    c.drawRect(skia.Rect.MakeXYWH(140, 200, 800, 1300), IL.lin(0, 200, 0, 1500, [0xFFE4E6E2, 0xFFC4C8C6]))
    c.drawString("RETTSMEDISINSK RAPPORT", 190, 300, font(SANS_B, 44), IL.P(0xFF14181E))
    lines = ["Fenemal / Phenobarbital:", "   50 - 70 tabletter", "", "Sot i luftveiene:", "   JA",
             "", "Dødsårsak:", "   forbrenning + CO"]
    n = int(sum(len(x) for x in lines) * min(1, tl / 1.1))
    cnt = 0
    for i, ln in enumerate(lines):
        c.drawString(ln[: max(0, n - cnt)], 190, 420 + i * 80, font(MONO, 40), IL.P(0xFF14181E))
        cnt += len(ln)


s = toma(t_pero, "Informe forense escrito a máquina", bg=0xFF05070A, cam=Cam(zoom=(1.1, 1.25),
         center=((0.48, 0.35), (0.46, 0.4)), ease="linear"), grade=INTERIOR, fx_=fx(vignette=0.7))
s.draw(0, 3, informe, space="world_back")
s.sfx(0.0, "maquina_escribir", -27)


def pastillas_mesa(c, tl, u=None):
    mesa(c, 0xFF161C24)
    glow(c, 540, 900, 500, 0xFFCFE0F2, 0.18, 120)
    r = np.random.default_rng(6)
    for k in range(46):
        t_land = r.uniform(0, 1.2)
        x, y = r.uniform(180, 900), r.uniform(600, 1300)
        if tl < t_land:
            yy = y - 900 * (1 - tl / t_land) ** 2 if t_land > 0 else y
            if yy < -100:
                continue
        else:
            yy = y
        c.save(); c.translate(x, yy); c.rotate(r.uniform(0, 180))
        sh = IL.P(0xFF000000, 0.4); IL.blur(sh, 4)
        c.drawOval(skia.Rect.MakeXYWH(-22, -12, 48, 30), sh)
        c.drawOval(skia.Rect.MakeXYWH(-24, -16, 48, 30), IL.lin(0, -16, 0, 14, [0xFFF4F6F8, 0xFFB8C0CA]))
        c.drawLine(-14, -1, 14, -1, IL.S(0xFF9AA4B0, 2))
        c.restore()


s = toma(t_decenas, "Decenas de pastillas cayendo sobre la mesa", bg=0xFF161C24, cam=Cam(zoom=(1.0, 1.15),
         center=((0.5, 0.5), (0.5, 0.5)), ease="linear", rot=(0, 4)), grade=INTERIOR, fx_=fx(vignette=0.7))
s.draw(0, 3, pastillas_mesa, space="world_back")
s.sfx(0.05, "pastillas", -27)
s.sfx(0.5, "pastillas", -29)


def radiografia(c, tl, u=None):
    fondo(c, [0xFF02040A, 0xFF060A14])
    c.drawRect(skia.Rect.MakeXYWH(120, 220, 840, 1240), IL.lin(0, 220, 0, 1460, [0xFF0E1A2A, 0xFF08101C]))
    c.drawRect(skia.Rect.MakeXYWH(120, 220, 840, 1240), IL.S(0xFF5A7090, 4))
    # costillas y columna estilizadas
    c.drawLine(540, 300, 540, 1380, IL.S(0xFFAFC6E4, 22, 0.5))
    for k in range(9):
        y = 400 + k * 95
        for sg in (-1, 1):
            p = skia.Path(); p.moveTo(540, y); p.cubicTo(540 + sg * 200, y - 40, 540 + sg * 320, y + 30, 540 + sg * 330,
                                                         y + 110)
            c.drawPath(p, IL.S(0xFFAFC6E4, 14, 0.35))
    # pulmones con humo gris adentro
    for sg in (-1, 1):
        lung = skia.Path()
        lung.moveTo(540 + sg * 40, 420)
        lung.cubicTo(540 + sg * 290, 360, 540 + sg * 330, 1000, 540 + sg * 260, 1180)
        lung.cubicTo(540 + sg * 160, 1260, 540 + sg * 60, 1160, 540 + sg * 50, 1000)
        lung.close()
        c.drawPath(lung, IL.P(0xFF9FC0E6, 0.18))
        c.drawPath(lung, IL.S(0xFFCFE4FF, 4, 0.6))
        c.save(); c.clipPath(lung, doAntiAlias=True)
        humo(c, tl, 540 + sg * 180, 1200, n=14, col=0xFF6A7480, a=0.7, spread=120, rise=800, seed=10 + sg)
        c.restore()
    c.drawString("RTG", 160, 300, font(MONO, 40), IL.P(0xFFAFC6E4, 0.7))


s = toma(t_humo, "Radiografía estilizada: humo gris en los pulmones", bg=0xFF02040A, cam=Cam(zoom=(1.0, 1.12),
         center=((0.5, 0.45), (0.5, 0.42)), ease="linear"), grade=INTERIOR, fx_=fx(vignette=0.7))
s.draw(0, 3, radiografia, space="world_back")
s.sfx(0.0, "hum", -30)

s = toma(t_viva, "Oscuridad con humo tenue que sube", bg=0xFF000000, cam=Cam(zoom=(1.0, 1.08),
         center=((0.5, 0.5), (0.5, 0.48)), ease="linear"), grade=INTERIOR, fx_=fx(vignette=0.8))
s.draw(0, 3, lambda c, tl, u: (c.drawRect(BIG, IL.P(0xFF020304)), humo(c, tl, 540, 1500, n=18, col=0xFF4A5460,
                                                                        a=0.4, spread=160, rise=1200)),
       space="world_back")
s.sfx(0.0, "heartbeat", -29)


def fosforo_img(c, tl, u=None):
    c.drawRect(BIG, IL.P(0xFF000000))
    strike = 0.5                       # se enciende en "empezó"
    k = max(0.0, tl - strike)
    c.save(); c.translate(560, 1000); c.rotate(-20)
    c.drawRoundRect(skia.Rect.MakeXYWH(-10, 0, 20, 420), 8, 8, IL.P(0xFF6E5A42 if k > 0 else 0xFF1A1612))
    c.drawOval(skia.Rect.MakeXYWH(-17, -30, 34, 44), IL.P(0xFF3A1A14 if k > 0 else 0xFF14100E))
    if k > 0:
        fl = 1 + 0.12 * math.sin(tl * 29) + 0.08 * math.sin(tl * 47)
        size = min(1.0, k / 0.12) * (1.6 if k < 0.2 else 1.0)
        glow(c, 0, -60, 420 * size, NARANJA, 0.35, 140)
        glow(c, 0, -60, 120 * size, 0xFFFFB050, 0.7, 40)
        fp = skia.Path()
        fp.moveTo(0, -10); fp.cubicTo(-46 * size, -40, -20 * size, -130 * size * fl, 0, -170 * size * fl)
        fp.cubicTo(20 * size, -130 * size * fl, 46 * size, -40, 0, -10); fp.close()
        c.drawPath(fp, IL.lin(0, -170, 0, -10, [0xFFFFE6A0, NARANJA, 0xFFB03A10]))
        c.drawOval(skia.Rect.MakeXYWH(-12, -70, 24, 44), IL.P(0xFF7FB0FF, 0.7))
    c.restore()


s = toma(t_cuando2, "Un fósforo se enciende en la oscuridad (luego silencio total 0.5 s)", bg=0xFF000000,
         cam=Cam(zoom=(1.1, 1.2), center=((0.5, 0.48), (0.5, 0.46)), ease="linear"), grade=INTERIOR,
         fx_=fx(vignette=0.6, grain=0.06))
s.draw(0, 3, fosforo_img, space="world_back")
s.sfx(0.5, "fosforo", -24)

# =================================================================== 7. LOS DOS HOMBRES DE ABRIGO
t_dias = v.at("días antes")
t_seguida = v.at("seguida por")
t_dos = t_seguida
t_pol2 = v.at("La policía le")
t_olv = round(v.at("olvidara") - 0.24, 2)


def sendero(c, tl, par=0.0, base=1250):
    cielo_nublado(c, tl, 0xFF0A0F16, 0xFF24303E, 0xFF5E6E82, y1=1100)
    montes(c, tl, par * 0.5, base=base - 260, seed=81)
    c.save(); c.translate(-par, 0)
    c.drawRect(skia.Rect.MakeLTRB(-700, base - 100, W + 900, H + 700),
               IL.lin(0, base - 100, 0, base + 600, [0xFF2E3742, 0xFF0D1116]))
    pth = skia.Path(); pth.moveTo(380, base - 100); pth.lineTo(700, base - 100); pth.lineTo(1200, H + 200)
    pth.lineTo(-200, H + 200); pth.close()
    c.drawPath(pth, IL.lin(0, base - 100, 0, H, [0xFF4A5460, 0xFF262D36]))
    for k in range(22):
        x = -400 + k * 110
        if 300 < x < 780:
            continue
        pino(c, x, base - 60 + (k % 3) * 30, 220 + (k * 41) % 120)
    rocas(c, 41, base + 300, n=5, x0=-300, x1=300, s=1.3)
    rocas(c, 42, base + 300, n=5, x0=900, x1=1400, s=1.3)
    c.restore()


s = toma(t_hombre2, "Sendero de montaña: la mujer camina de espaldas", cam=Cam(zoom=(1.0, 1.08),
         center=((0.5, 0.55), (0.5, 0.52)), ease="linear"), grade=FRIO, fx_=fx(fog=0.35))
s.draw(0, 3, lambda c, tl, u: sendero(c, tl, tl * 8), space="world_back")
m = s.actor("isdal_esp", x=0.5, y=0.82, facing=0, size=1.3)
m.do(0, 3, "walk", to=0.52 * W, y=0.74 * H)
m.do(0, 3, "scale_to", to=0.9)
s.sfx(0.6, "grava", -29)

s = toma(t_dias, "Plano amplio: ella adelante y, a distancia, dos siluetas con abrigos", cam=Cam(zoom=(1.0, 1.06),
         center=((0.5, 0.5), (0.5, 0.48)), ease="linear"), grade=FRIO, ambient="wind", fx_=fx(fog=0.45))
s.draw(0, 3, lambda c, tl, u: sendero(c, tl + 3, 40 + tl * 8, base=1000), space="world_back")
m = s.actor("isdal_esp", x=0.53, y=0.52, facing=0, size=0.3)
m.do(0, 3, "walk", to=0.54 * W, y=0.5 * H)
m.do(0, 3, "scale_to", to=0.26)
for x in (0.26, 0.72):
    h_ = s.actor("hombre", x=x, y=0.88, facing=0, size=0.62)
    h_.do(0, 3, "walk", to=(x + (0.5 - x) * 0.2) * W, y=0.86 * H)
s.sfx(0.0, "grava", -30)
s.sfx(0.4, "tension_fria", -30)

s = toma(t_dos, "Los dos hombres de abrigo, sin rostro, caminan entre la niebla", bg=0xFF26323F,
         cam=Cam(zoom=(1.1, 1.2), center=((0.5, 0.45), (0.5, 0.42)), ease="linear"), grade=NOCHE, ambient="wind",
         fx_=fx(fog=0.55))
s.draw(0, 3, lambda c, tl, u: sendero(c, tl + 6, 80 + tl * 10, base=1300), space="world_back")
for x, sd in ((0.3, 0.0), (0.6, 0.4)):
    h_ = s.actor("hombre", x=x, y=0.98, facing=0, size=1.15)
    h_.do(0, 3, "walk", to=x * W, y=0.98 * H)
s.sfx(0.0, "footsteps", -28)


def comisaria(c, tl, u=None):
    fondo(c, [0xFF1A222C, 0xFF2A3440, 0xFF10151A])
    for k in range(6):
        c.drawRect(skia.Rect.MakeXYWH(-100 + k * 220, 200, 180, 600), IL.P(0xFF202A36))
    c.drawRect(skia.Rect.MakeXYWH(640, 260, 300, 380), IL.P(0xFFC9D2DC, 0.9))
    c.drawRect(skia.Rect.MakeXYWH(640, 260, 300, 380), IL.S(0xFF0A0E14, 8))
    c.drawString("POLITI", 690, 340, font(SANS_B, 52), IL.P(0xFF1E2A44))
    c.drawRect(skia.Rect.MakeXYWH(670, 380, 240, 220), IL.P(0xFF7A8696, 0.6))
    glow(c, 540, 120, 500, 0xFFDCE8F4, 0.25, 140)
    c.drawLine(540, -100, 540, 100, IL.S(0xFF0A0A0C, 4))
    c.drawOval(skia.Rect.MakeXYWH(470, 90, 140, 50), IL.P(0xFFDCE8F4))


def escritorio(c, tl, u=None):
    c.drawRect(skia.Rect.MakeLTRB(-600, 1260, W + 600, H + 600), IL.lin(0, 1260, 0, 1700, [0xFF3A3028, 0xFF12100C]))
    c.drawLine(-600, 1260, W + 600, 1260, IL.S(0xFF000000, 8))
    # máquina de escribir
    c.drawRoundRect(skia.Rect.MakeXYWH(600, 1170, 300, 130), 20, 20, IL.P(0xFF2A2F36))
    c.drawRect(skia.Rect.MakeXYWH(640, 1090, 220, 90), IL.P(0xFFE4E6E2))
    for k in range(9):
        c.drawCircle(630 + k * 30, 1260, 9, IL.P(0xFFB8C0CA))


s = toma(t_pol2 - 1.12, "Un joven le cuenta lo que vio a un policía en la comisaría", bg=0xFF1A222C,
         cam=Cam(zoom=(1.0, 1.06), center=((0.5, 0.55), (0.48, 0.55)), ease="linear"), grade=INTERIOR, ambient="room",
         fx_=fx(vignette=0.6))
s.draw(0, 3, comisaria, space="world_back")
tg = s.actor("testigo", x=0.24, y=0.69, facing=1, size=1.0)
tg.do(0, 3, "talk")
tg.do(0, 3, "pose", name="point", extra=dict(mouth="o", brow=0.7, brow_tilt=0.6, fear=0.4))
po = s.actor("policia2", x=0.64, y=0.69, facing=-1, size=1.0)
po.do(0, 3, "pose", name="neutral", extra=dict(look_x=-0.8, mouth="flat", lid=0.3))
s.draw(0, 3, escritorio, space="world")

s = toma(t_pol2, "El policía escucha sin expresión y teclea", bg=0xFF1A222C, cam=Cam(zoom=(1.0, 1.1),
         center=((0.5, 0.45), (0.52, 0.44)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.65))
s.draw(0, 3, comisaria, space="world_back")
po = s.actor("policia2", x=0.44, y=0.76, facing=0, size=1.4)
po.do(0, 3, "pose", name="neutral", extra=dict(lid=0.45, mouth="flat", brow=-0.2, brow_tilt=-0.5))
s.draw(0, 3, escritorio, space="world")
s.sfx(0.0, "typing", -29)

s = toma(t_olv, "El policía niega con la cabeza — texto OLVÍDALO", bg=0xFF1A222C, cam=Cam(zoom=(1.1, 1.25),
         center=((0.46, 0.42), (0.46, 0.4)), ease="linear"), grade=INTERIOR, ambient="room", fx_=fx(vignette=0.7))
s.draw(0, 3, comisaria, space="world_back")
po = s.actor("policia2", x=0.44, y=0.76, facing=0, size=1.4)
for i in range(5):
    po.do(i * 0.18, i * 0.18 + 0.2, "pose", name="neutral", fade=0.06,
          extra=dict(look_x=0.9 if i % 2 else -0.9, head_tilt=7 if i % 2 else -7, mouth="flat", brow=-0.5,
                     brow_tilt=-0.8))
titulo(s, 0.1, 3, "OLVÍDALO", 0.12, size=170, col=ROJO, sfx=None)
s.sfx(0.1, "sello", -22)

# =================================================================== 8. ¿ESPÍA?
t_espia = v.at("¿Era una espía")
t_huia = v.at("¿Huía")
t_osabia = v.at("¿O sabía")
t_nodebia = round(t_osabia + 1.2, 2)

# costa muy estilizada (coordenadas aproximadas en px) — Europa de los 70 como mapa de archivo
NORUEGA_SUECIA = [(380, 120), (470, 90), (560, 160), (600, 300), (560, 420), (520, 560), (470, 640), (410, 620),
                  (360, 560), (300, 520), (250, 460), (230, 380), (270, 300), (320, 230)]
CONTINENTE = [(80, 820), (240, 760), (420, 720), (560, 700), (760, 660), (980, 620), (1100, 700), (1100, 1500),
              (900, 1520), (700, 1440), (560, 1520), (420, 1380), (300, 1420), (180, 1300), (120, 1160), (60, 1000)]
UK = [(120, 600), (190, 560), (230, 660), (210, 760), (140, 760), (110, 680)]
CIUDADES = {"OSLO": (440, 520), "BERGEN": (280, 470), "STAVANGER": (290, 560), "TRONDHEIM": (390, 340),
            "PARÍS": (330, 1070), "BRUSELAS": (400, 960), "BASILEA": (480, 1170), "ZÚRICH": (540, 1190),
            "HAMBURGO": (560, 820)}
RUTA = ["PARÍS", "BRUSELAS", "HAMBURGO", "OSLO", "STAVANGER", "BERGEN", "TRONDHEIM", "BERGEN", "BASILEA",
        "ZÚRICH", "STAVANGER"]


def mapa(c, tl, u=None):
    fondo(c, [0xFF0C1622, 0xFF070C14])
    for k in range(0, 1300, 90):
        c.drawLine(k - 100, -200, k - 100, 2200, IL.S(0xFF1C2C40, 2))
        c.drawLine(-200, k * 1.6 - 100, 1400, k * 1.6 - 100, IL.S(0xFF1C2C40, 2))
    c.save(); c.translate(0, 120)
    for poly in (NORUEGA_SUECIA, CONTINENTE, UK):
        p = skia.Path(); p.moveTo(*poly[0])
        for q in poly[1:]:
            p.lineTo(*q)
        p.close()
        c.drawPath(p, IL.P(0xFF2A3E56))
        c.drawPath(p, IL.S(0xFF8FA6C4, 3))
    k = min(1.0, tl / 1.1) * (len(RUTA) - 1)
    for i in range(int(k) + 1):
        if i + 1 >= len(RUTA):
            break
        a, b = CIUDADES[RUTA[i]], CIUDADES[RUTA[i + 1]]
        f = min(1.0, k - i)
        if f <= 0:
            break
        x, y = a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f
        g = IL.S(ROJO, 10, 0.4); IL.blur(g, 6)
        c.drawLine(a[0], a[1], x, y, g)
        c.drawLine(a[0], a[1], x, y, IL.S(ROJO, 4))
    for name, (x, y) in CIUDADES.items():
        c.drawCircle(x, y, 9, IL.P(0xFFF2F4F8))
        c.drawString(name, x + 14, y + 10, font(MONO, 24), IL.P(0xFFDCE4EE, 0.85))
    c.restore()
    c.drawString("1970", 80, 1650, font(MONO, 40), IL.P(0xFF8FA6C4))


s = toma(t_espia, "Mapa de Europa de los 70 con líneas rojas entre ciudades", bg=0xFF070C14,
         cam=Cam(zoom=(1.0, 1.15), center=((0.45, 0.5), (0.42, 0.42)), ease="linear"), grade=INTERIOR,
         fx_=fx(vignette=0.6))
s.draw(0, 3, mapa, space="world_back")
s.sfx(0.0, "maquina_escribir", -29)


def calle_hotel(c, tl, u=None):
    """Desde la calle: ella en la ventana iluminada del hotel (contraluz, sin rostro); una sombra la observa."""
    fondo(c, [0xFF04060A, 0xFF0C121A])
    c.drawRect(skia.Rect.MakeXYWH(-100, 0, 1280, 1350), IL.P(0xFF161C24))
    for row in range(3):
        for col in range(3):
            x, y = 120 + col * 300, 180 + row * 380
            lit = (row, col) == (1, 1)
            c.drawRect(skia.Rect.MakeXYWH(x, y, 200, 280), IL.P(LUZ_HOTEL if lit else 0xFF0A0E14, 1.0 if lit else 0.9))
            c.drawRect(skia.Rect.MakeXYWH(x, y, 200, 280), IL.S(0xFF05070A, 10))
            if lit:
                glow(c, x + 100, y + 140, 260, LUZ_HOTEL, 0.35, 80)
                # silueta de la mujer a contraluz (todo negro: no se ve el rostro)
                c.drawCircle(x + 100, y + 120, 44, IL.P(0xFF050608))
                hair = skia.Path(); hair.addRoundRect(skia.Rect.MakeXYWH(x + 50, y + 90, 100, 110), 40, 40)
                c.drawPath(hair, IL.P(0xFF050608))
                c.drawRect(skia.Rect.MakeXYWH(x + 40, y + 190, 120, 100), IL.P(0xFF050608))
                c.drawLine(x + 100, y, x + 100, y + 280, IL.S(0xFF05070A, 8))
    c.drawString("HOTEL", 380, 120, font(SANS_B, 70), IL.P(LUZ_HOTEL, 0.8 + 0.2 * math.sin(tl * 11)))
    # calle mojada
    c.drawRect(skia.Rect.MakeLTRB(-600, 1350, W + 600, H + 600), IL.lin(0, 1350, 0, 1900, [0xFF1E2630, 0xFF06080B]))
    c.drawRect(skia.Rect.MakeXYWH(390, 1380, 240, 300), IL.lin(0, 1380, 0, 1680, [0x55FFC46A, 0x00FFC46A]))
    # farol frío
    c.drawLine(940, 1500, 940, 1000, IL.S(0xFF05070A, 12))
    glow(c, 940, 990, 120, 0xFFCFE0F2, 0.4, 40)


s = toma(t_huia, "Ella en la ventana del hotel; en la calle una sombra la observa", bg=0xFF04060A,
         cam=Cam(zoom=(1.0, 1.1), center=((0.5, 0.45), (0.5, 0.42)), ease="linear"), grade=NOCHE, ambient="rain",
         fx_=fx(rain=0.5, vignette=0.7))
s.draw(0, 3, calle_hotel, space="world_back")
h_ = s.actor("hombre", x=0.2, y=1.0, facing=1, size=1.1)
h_.do(0, 3, "pose", name="neutral", extra=dict(head_tilt=-10))
s.sfx(0.0, "step", -30)

s = toma(t_osabia, "Expediente CONFIDENCIAL abierto", bg=0xFF05070A, cam=Cam(zoom=(1.15, 1.05),
         center=((0.48, 0.45), (0.48, 0.48)), ease="linear"), grade=INTERIOR, fx_=fx(vignette=0.7))
s.draw(0, 3, lambda c, tl, u: expediente(c, tl, sello_k=1.0, conf=True), space="world_back")
s.sfx(0.0, "papel", -28)


def exp_cierra(c, tl, u=None):
    k = min(1.0, max(0.0, (tl - 0.25) / 0.14))
    expediente(c, tl, sello_k=1.0, cerrado=k >= 1, conf=True)
    if k < 1:
        c.save(); c.translate(520 - 860 * (1 - k), 900); c.scale(max(0.02, k), 1)
        c.drawRect(skia.Rect.MakeXYWH(-400, -540, 780, 1060), IL.lin(0, -540, 0, 520, [0xFF8A7E62, 0xFF6A5E46]))
        c.restore()


s = toma(t_nodebia, "El expediente CONFIDENCIAL se cierra de golpe", bg=0xFF05070A, cam=Cam(zoom=(1.0, 1.08),
         center=((0.48, 0.48), (0.48, 0.5)), ease="linear", shake=[(0.38, 0.6, 14)]), grade=INTERIOR,
         fx_=fx(vignette=0.72))
s.draw(0, 3, exp_cierra, space="world_back")
s.sfx(0.38, "golpe_grave", -20)

# =================================================================== 9. LA ENTERRARON SIN NOMBRE
t_ent = v.at("La enterraron")
t_ataud = v.at("en un ataúd")
t_porsi = v.at("por si algún")
t_alguien = v.at("a buscarla")


def cementerio(c, tl, par=0.0, base=1250):
    cielo_nublado(c, tl, 0xFF0C121A, 0xFF2E3A4A, 0xFF8A98AA, y1=1150)
    montes(c, tl, par * 0.4, base=base - 220, seed=91)
    c.save(); c.translate(-par, 0)
    c.drawRect(skia.Rect.MakeLTRB(-700, base, W + 900, H + 700), IL.lin(0, base, 0, base + 600, [0xFFD6DEE8, 0xFF8A98AA]))
    r = np.random.default_rng(9)
    for k in range(16):
        x = -300 + k * 130 + r.uniform(-30, 30)
        y = base + 40 + (k % 3) * 60
        s_ = 0.6 + (k % 3) * 0.25
        st = skia.Path(); st.addRoundRect(skia.Rect.MakeXYWH(x - 40 * s_, y - 130 * s_, 80 * s_, 130 * s_), 30 * s_, 30 * s_)
        c.drawPath(st, IL.P(0xFF4A5462))
        c.drawRect(skia.Rect.MakeXYWH(x - 40 * s_, y - 135 * s_, 80 * s_, 14 * s_), IL.P(0xFFEEF2F8))
        c.drawPath(st, IL.S(0xFF0A0E14, 4))
    for k in range(6):
        pino(c, -200 + k * 300, base + 10, 360, col=0xFF1A2430)
    c.restore()


s = toma(t_ent, "Cementerio con nieve", cam=Cam(zoom=(1.0, 1.06), center=((0.45, 0.5), (0.55, 0.5)), ease="linear"),
         grade=FRIO, ambient="wind", fx_=fx(snow=0.4, wind=0.6, fog=0.2))
s.draw(0, 3, lambda c, tl, u: cementerio(c, tl, tl * 25), space="world_back")


def fosa(c, tl, k):
    cementerio(c, tl + 3, 60, base=900)
    c.drawRect(skia.Rect.MakeLTRB(-700, 900, W + 700, H + 700), IL.lin(0, 900, 0, 1700, [0xFFDCE4EE, 0xFF9AA8BA]))
    hole = skia.Path(); hole.moveTo(250, 1120); hole.lineTo(830, 1120); hole.lineTo(900, 1480); hole.lineTo(180, 1480)
    hole.close()
    for sx in (120, 960):      # montones de tierra a los lados
        IL.stone(c, sx, 1300, 170, 120, seed=sx, col=0xFF3A2C22, dark=0xFF140E0A, hi=0xFF5A4636)
    c.drawPath(hole, IL.lin(0, 1120, 0, 1480, [0xFF140E0A, 0xFF2A2018]))
    # ataúd metálico gris que baja con cuerdas (visto desde arriba en ángulo)
    y = 1000 + 300 * k
    clip = skia.Path(hole); clip.addRect(skia.Rect.MakeLTRB(-700, -700, W + 700, 1122))
    c.save(); c.clipPath(clip, doAntiAlias=True)
    box = skia.Rect.MakeXYWH(330, y, 420, 300)
    c.drawRoundRect(box, 30, 30, IL.lin(0, y, 0, y + 300, [0xFFD0D8E2, 0xFF7A8490, 0xFF3A424C]))
    c.drawRoundRect(skia.Rect.MakeXYWH(360, y + 30, 360, 240), 22, 22, IL.S(0xFF4A5460, 4))
    c.drawRoundRect(box, 30, 30, IL.S(0xFF0A0E14, 6))
    c.restore()
    for xx in (380, 700):
        c.drawLine(xx - 60, 700, xx, y + 20, IL.S(0xFF8A7A5A, 7))
    c.drawPath(hole, IL.S(0xFF000000, 6))


s = toma(t_ataud, "Un ataúd metálico gris baja a la tierra", bg=0xFF8A98AA, cam=Cam(zoom=(1.0, 1.1),
         center=((0.5, 0.55), (0.5, 0.6)), ease="linear"), grade=FRIO, ambient="wind",
         fx_=fx(snow=0.45, wind=0.5, vignette=0.6))
s.draw(0, 3, lambda c, tl, u: fosa(c, tl, min(1, tl / 1.8)), space="world_back")
s.sfx(0.0, "creak", -29)

s = toma(t_porsi, "Policías de pie alrededor, con sombreros", bg=0xFF8A98AA, cam=Cam(zoom=(1.08, 1.0),
         center=((0.5, 0.5), (0.5, 0.52)), ease="linear"), grade=FRIO, ambient="wind",
         fx_=fx(snow=0.45, wind=0.5, fog=0.15))
s.draw(0, 3, lambda c, tl, u: cementerio(c, tl + 6, 120, base=1150), space="world_back")
for nm, x, sz in (("policia", 0.2, 0.75), ("policia2", 0.45, 0.8), ("policia", 0.7, 0.75)):
    a_ = s.actor(nm, x=x, y=0.86, facing=0, size=sz, seed=int(x * 100))
    a_.do(0, 3, "pose", name="sad", extra=dict(look_y=0.8, mouth="flat"))


def tumba_sin_nombre(c, tl, k=1.0, pala_k=None):
    cementerio(c, tl + 9, 200, base=950)
    c.drawRect(skia.Rect.MakeLTRB(-700, 950, W + 700, H + 700), IL.lin(0, 950, 0, 1700, [0xFFDCE4EE, 0xFF9AA8BA]))
    mound = skia.Path(); mound.addOval(skia.Rect.MakeXYWH(180, 1180, 720, 220))
    c.drawPath(mound, IL.lin(0, 1180, 0, 1400, [IL.mix(0xFF3A2C22, 0xFFDCE4EE, k * 0.6), 0xFF2A2018]))
    c.drawPath(mound, IL.S(0xFF0A0806, 5))
    st = skia.Path(); st.addRoundRect(skia.Rect.MakeXYWH(420, 860, 240, 340), 60, 60)
    c.drawPath(st, IL.lin(420, 860, 660, 1200, [0xFF8A96A6, 0xFF3E4856]))
    c.drawPath(st, IL.S(0xFF0A0E14, 6))
    c.drawRect(skia.Rect.MakeXYWH(420, 852, 240, 22), IL.P(0xFFEEF2F8))
    if pala_k is not None:      # pala que echa tierra
        a = math.sin(pala_k * math.pi)
        c.save(); c.translate(820 + 40 * a, 1060 - 80 * a); c.rotate(-30 - 20 * a)
        c.drawLine(0, -360, 0, 0, IL.S(0xFF5A4030, 14))
        blade = skia.Path(); blade.addRoundRect(skia.Rect.MakeXYWH(-50, 0, 100, 120), 30, 30)
        c.drawPath(blade, IL.lin(-50, 0, 50, 120, [0xFFB8C0CA, 0xFF5E6672]))
        c.drawPath(blade, IL.S(0xFF000000, 5))
        c.restore()


s = toma(t_alguien, "Tumba sin nombre; una pala echa tierra", bg=0xFF9AA8BA, cam=Cam(zoom=(1.0, 1.1),
         center=((0.5, 0.52), (0.5, 0.52)), ease="linear"), grade=FRIO, ambient="wind",
         fx_=fx(snow=0.5, wind=0.5, vignette=0.6))
s.draw(0, 3, lambda c, tl, u: tumba_sin_nombre(c, tl, 0.3, pala_k=(tl / 1.2) % 1.0), space="world_back")
s.sfx(0.1, "pala", -27)
s.sfx(1.3, "pala", -29)

# =================================================================== 10. CIERRE
t_hasta = v.at("Hasta hoy")
t_quien = v.at("¿Quién crees")
T_FIN = v.duration

s = toma(t_hasta, "La tumba sin nombre, sola, con nieve cayendo — zoom lento", bg=0xFF9AA8BA,
         cam=Cam(zoom=(1.0, 1.3), center=((0.5, 0.5), (0.5, 0.52)), ease="linear"), grade=FRIO, ambient="wind",
         fx_=fx(snow=0.7, wind=0.3, fog=0.25, vignette=0.7))
s.draw(0, 3, lambda c, tl, u: tumba_sin_nombre(c, tl + 4, 1.0), space="world_back")


def final_mujer(c, tl, u=None):
    cielo_nublado(c, tl, 0xFF04070C, 0xFF141E2A, 0xFF3A4A5E, y1=1500)
    montes(c, tl, tl * 10, base=1450, seed=101)


T_NEGRO = round(min(T_FIN - 1.0, t_quien + 2.1), 2)
s = toma(t_quien, "La mujer con peluca, de espaldas, gira un poco la cabeza… corte a negro antes de ver su cara",
         bg=0xFF04070C, cam=Cam(zoom=(1.0, 1.18), center=((0.48, 0.42), (0.46, 0.36)), ease="in"), grade=NOCHE,
         ambient="wind", fx_=fx(fog=0.35, snow=0.2, wind=0.3, vignette=0.75))
s.draw(0, 3, final_mujer, space="world_back")
m = s.actor("isdal_esp", x=0.46, y=0.96, facing=0, size=2.0)
m.do(0.9, 2.2, "pose", name="neutral", extra=dict(head_tilt=-9, lean=-3))
m.do(0.9, 2.2, "move", to=0.43 * W, y=0.96 * H)
titulo(s, 0.2, 3, "¿QUIÉN ERA?", 0.12, size=150, sfx=None)
s.sfx(0.2, "tension_fria", -29)

s = toma(T_NEGRO, "Negro — texto ¿QUIÉN ERA?", bg=0xFF000000, cam=Cam(), grade={},
         fx_=dict(grain=0.06, vignette=0.0))
titulo(s, 0.0, 3, "¿QUIÉN ERA?", 0.45, size=170, anim="none")
s.sfx(0.0, "golpe_grave", -18)


def escribir_tomas(path):
    v._finalize()
    rows = []
    for i, s in enumerate(v.shots):
        rows.append(f"{i + 1:02d}  {s.start:6.2f} - {s.end:6.2f} s  ({s.end - s.start:4.2f} s)  {TOMAS.get(s.start, '')}")
    with open(path, "w", encoding="utf-8") as f:
        f.write("LA MUJER DE ISDAL — Horror2D · lista de tomas\n")
        f.write(f"Duración: {v.duration:.2f} s · {len(v.shots)} tomas · 1080x1920 · 30 fps · sin música\n\n")
        f.write("\n".join(rows) + "\n")
    return path


# ===================================================================
if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_HOOK_END))
    elif "--shots" in sys.argv:
        print(open(escribir_tomas(os.path.join(HERE, "tomas.txt"))).read())
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
        print(escribir_tomas(os.path.join(HERE, "tomas.txt")))
