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

# ===================================================================
if __name__ == "__main__":
    if "--still" in sys.argv:
        t = float(sys.argv[sys.argv.index("--still") + 1])
        print(v.still(t, os.path.join(HERE, f"still_{t:.2f}.png")))
    elif "--hook" in sys.argv:
        print(v.render("hook_prueba.mp4", preview_sec=T_HOOK_END))
    elif "--shots" in sys.argv:
        v._finalize()
        for s in v.shots:
            print(f"{s.start:6.2f}-{s.end:6.2f} ({s.end - s.start:4.2f})")
    else:
        v.render("final.mp4")
        print(v.write_srt("final.srt"))
