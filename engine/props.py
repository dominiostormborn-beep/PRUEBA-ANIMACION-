"""Sombreros y objetos 2D (estilo Gomitas: relleno plano + contorno grueso)."""
import math
import skia
from character import INK, WHITE, paint_fill, paint_stroke, shade, argb


def _shape(canvas, path, color, w=6):
    canvas.drawPath(path, paint_fill(color))
    canvas.drawPath(path, paint_stroke(INK, w))


def _rrect(canvas, x, y, w, h, r, color, sw=6):
    rr = skia.Rect.MakeXYWH(x, y, w, h)
    canvas.drawRoundRect(rr, r, r, paint_fill(color))
    canvas.drawRoundRect(rr, r, r, paint_stroke(INK, sw))


# ------------------------------------------------------------------ sombreros
def draw_hat(canvas, kind, t=0.0):
    """Coordenadas de cabeza: centro (0,0), coronilla y≈-94, ancho ±104."""
    kind, _, col = kind.partition(":")
    if kind == "copa":
        c = int(col, 16) | 0xFF000000 if col else 0xFF2A2638
        _rrect(canvas, -62, -230, 124, 140, 10, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-60, -128, 120, 22), paint_fill(0xFFE8384F))
        canvas.drawLine(-60, -128, 60, -128, paint_stroke(INK, 4))
        canvas.drawLine(-60, -106, 60, -106, paint_stroke(INK, 4))
        _rrect(canvas, -112, -104, 224, 24, 12, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-46, -220, 16, 80), paint_fill(argb(WHITE, 0.18)))
    elif kind == "gorra":
        c = int(col, 16) | 0xFF000000 if col else 0xFF2F6BFF
        p = skia.Path(); p.moveTo(-100, -62); p.cubicTo(-100, -150, 100, -150, 100, -62); p.close()
        _shape(canvas, p, c)
        p2 = skia.Path(); p2.moveTo(40, -70); p2.quadTo(130, -80, 160, -52); p2.quadTo(110, -44, 40, -56); p2.close()
        _shape(canvas, p2, shade(c, -0.25))
        canvas.drawCircle(0, -128, 10, paint_fill(c)); canvas.drawCircle(0, -128, 10, paint_stroke(INK, 4))
    elif kind == "casco":       # casco de minero con lámpara
        c = int(col, 16) | 0xFF000000 if col else 0xFFFFC23A
        p = skia.Path(); p.moveTo(-104, -60); p.cubicTo(-104, -170, 104, -170, 104, -60); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(0, -150, 0, -66, paint_stroke(shade(c, -0.3), 10))
        _rrect(canvas, -124, -72, 248, 22, 11, shade(c, -0.12))
        # lámpara
        glow = paint_fill(argb(0xFFFFF2A8, 0.35 + 0.1 * math.sin(t * 9)))
        glow.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
        canvas.drawCircle(34, -112, 40, glow)
        canvas.drawCircle(34, -112, 22, paint_fill(0xFFDDE3F0)); canvas.drawCircle(34, -112, 22, paint_stroke(INK, 5))
        canvas.drawCircle(34, -112, 12, paint_fill(0xFFFFF6C2))
    elif kind == "vaquero":
        c = int(col, 16) | 0xFF000000 if col else 0xFF9A5B2E
        p = skia.Path(); p.moveTo(-150, -86); p.quadTo(-140, -60, -90, -74); p.lineTo(90, -74); p.quadTo(140, -60, 150, -86)
        p.quadTo(120, -100, 70, -96); p.lineTo(-70, -96); p.quadTo(-120, -100, -150, -86); p.close()
        _shape(canvas, p, c)
        p2 = skia.Path(); p2.moveTo(-70, -96); p2.cubicTo(-80, -200, -10, -150, 0, -170); p2.cubicTo(10, -150, 80, -200, 70, -96); p2.close()
        _shape(canvas, p2, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-68, -118, 136, 16), paint_fill(shade(c, -0.45)))
    elif kind == "gorro":       # gorro de lana con pompón
        c = int(col, 16) | 0xFF000000 if col else 0xFFE8384F
        p = skia.Path(); p.moveTo(-100, -64); p.cubicTo(-100, -180, 100, -180, 100, -64); p.close()
        _shape(canvas, p, c)
        for k in range(-3, 4):
            canvas.drawLine(k * 26, -70, k * 22, -130 + abs(k) * 8, paint_stroke(shade(c, -0.2), 5))
        _rrect(canvas, -108, -80, 216, 30, 14, shade(c, 0.15))
        canvas.drawCircle(0, -160, 22, paint_fill(WHITE)); canvas.drawCircle(0, -160, 22, paint_stroke(INK, 5))
    elif kind == "plumas":      # tocado inca de plumas blancas con banda tejida
        c = int(col, 16) | 0xFF000000 if col else 0xFFF4F1E6
        for k in range(-4, 5):
            ang = math.radians(k * 13)
            canvas.save()
            canvas.translate(0, -78)
            canvas.rotate(math.degrees(ang) + math.sin(t * 2 + k) * 2)
            fp = skia.Path(); fp.moveTo(0, 0); fp.cubicTo(-22, -40, -18, -120, 0, -150); fp.cubicTo(18, -120, 22, -40, 0, 0)
            fp.close()
            _shape(canvas, fp, c if k % 2 else shade(c, -0.08), 4)
            canvas.drawLine(0, -8, 0, -138, paint_stroke(shade(c, -0.3), 3))
            canvas.restore()
        _rrect(canvas, -106, -92, 212, 30, 12, 0xFFB3241C)
        for k in range(-3, 4):
            canvas.drawRect(skia.Rect.MakeXYWH(k * 28 - 8, -84, 16, 14), paint_fill(0xFFE5A92C))
    elif kind == "tocado":      # banda con disco dorado y dos plumas pequeñas
        c = int(col, 16) | 0xFF000000 if col else 0xFFE5A92C
        for dx in (-26, 26):
            canvas.save(); canvas.translate(dx, -108); canvas.rotate(dx * 0.5)
            fp = skia.Path(); fp.moveTo(0, 0); fp.cubicTo(-14, -30, -10, -80, 0, -96); fp.cubicTo(10, -80, 14, -30, 0, 0)
            fp.close()
            _shape(canvas, fp, 0xFFF2EEE2, 4)
            canvas.restore()
        _rrect(canvas, -106, -104, 212, 24, 10, 0xFF6E1A3A)
        canvas.drawCircle(0, -100, 24, paint_fill(c)); canvas.drawCircle(0, -100, 24, paint_stroke(INK, 4))
        canvas.drawCircle(-6, -106, 7, paint_fill(argb(WHITE, 0.5)))
    elif kind == "cinta":       # cinta tejida en la frente
        c = int(col, 16) | 0xFF000000 if col else 0xFF2E5B4A
        _rrect(canvas, -108, -100, 216, 22, 10, c)
        for k in range(-3, 4):
            canvas.drawCircle(k * 28, -89, 5, paint_fill(0xFFE5A92C))
    elif kind == "corona":
        p = skia.Path(); p.moveTo(-80, -74); p.lineTo(-90, -160); p.lineTo(-45, -118); p.lineTo(0, -175)
        p.lineTo(45, -118); p.lineTo(90, -160); p.lineTo(80, -74); p.close()
        _shape(canvas, p, 0xFFFFC23A)
        for x in (-45, 0, 45):
            canvas.drawCircle(x, -92, 9, paint_fill(0xFFE8384F)); canvas.drawCircle(x, -92, 9, paint_stroke(INK, 3))
    elif kind == "fedora":
        c = int(col, 16) | 0xFF000000 if col else 0xFF5B4A3A
        p = skia.Path(); p.moveTo(-70, -84); p.cubicTo(-80, -190, 80, -190, 70, -84); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(-20, -160, 20, -160, paint_stroke(shade(c, -0.4), 8))
        canvas.drawRect(skia.Rect.MakeXYWH(-70, -112, 140, 20), paint_fill(INK))
        _rrect(canvas, -140, -94, 280, 22, 11, c)
    elif kind == "chef":
        p = skia.Path(); p.moveTo(-70, -84); p.lineTo(-70, -150)
        p.cubicTo(-130, -170, -100, -260, -40, -220); p.cubicTo(-20, -280, 40, -280, 50, -220)
        p.cubicTo(110, -250, 130, -170, 70, -150); p.lineTo(70, -84); p.close()
        _shape(canvas, p, WHITE)
    elif kind == "graduado":
        _rrect(canvas, -70, -120, 140, 46, 8, 0xFF222033)
        p = skia.Path(); p.moveTo(0, -170); p.lineTo(140, -130); p.lineTo(0, -95); p.lineTo(-140, -130); p.close()
        _shape(canvas, p, 0xFF2C2940)
        canvas.drawLine(0, -132, 110, -120, paint_stroke(0xFFFFC23A, 5))
        canvas.drawLine(110, -120, 112, -70 + 6 * math.sin(t * 4), paint_stroke(0xFFFFC23A, 5))
    elif kind == "panuelo":     # pañuelo de campesina: cubre el pelo, anudado en la nuca
        c = int(col, 16) | 0xFF000000 if col else 0xFFB89A6A
        p = skia.Path(); p.moveTo(-112, -10); p.cubicTo(-120, -150, 120, -150, 112, -10)
        p.quadTo(100, -40, 0, -60); p.quadTo(-100, -40, -112, -10); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(-80, -70, 70, -110, paint_stroke(shade(c, -0.2), 4))
        k = skia.Path(); k.moveTo(-110, -20); k.lineTo(-150, 40); k.lineTo(-118, 46); k.close()
        _shape(canvas, k, shade(c, -0.1), 5)
    elif kind == "cofia":       # cofia blanca de lino
        c = int(col, 16) | 0xFF000000 if col else 0xFFE8E2D0
        p = skia.Path(); p.moveTo(-118, -6); p.cubicTo(-130, -160, 130, -160, 118, -6)
        p.quadTo(108, -50, 0, -66); p.quadTo(-108, -50, -118, -6); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(-110, -40, 110, -40, paint_stroke(shade(c, -0.25), 4))
    elif kind == "caperuza":    # capucha/caperuza medieval con cola
        c = int(col, 16) | 0xFF000000 if col else 0xFF6A4A2E
        p = skia.Path(); p.moveTo(-120, 30); p.cubicTo(-140, -170, 110, -190, 120, 30)
        p.quadTo(110, -50, 0, -70); p.quadTo(-110, -50, -120, 30); p.close()
        _shape(canvas, p, c)
        t_ = skia.Path(); t_.moveTo(-30, -150); t_.quadTo(-120, -200, -170, -120); t_.lineTo(-150, -110)
        t_.quadTo(-110, -170, -40, -128); t_.close()
        _shape(canvas, t_, shade(c, -0.15), 5)
    elif kind == "gakuboshi":   # gorra de estudiante japonés (1918) con visera e insignia
        c = int(col, 16) | 0xFF000000 if col else 0xFF16141C
        p = skia.Path(); p.moveTo(-104, -70); p.lineTo(-112, -142); p.quadTo(0, -160, 112, -142); p.lineTo(104, -70); p.close()
        _shape(canvas, p, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-104, -96, 208, 18), paint_fill(shade(c, 0.25)))
        v = skia.Path(); v.moveTo(-96, -72); v.quadTo(0, -40, 96, -72); v.quadTo(0, -60, -96, -72); v.close()
        _shape(canvas, v, shade(c, -0.2))
        canvas.drawCircle(0, -118, 13, paint_fill(0xFFE5A92C)); canvas.drawCircle(0, -118, 13, paint_stroke(INK, 4))
    elif kind == "birrete":     # sombrero alto oscuro de médico/concejal (s. XVI)
        c = int(col, 16) | 0xFF000000 if col else 0xFF1E1A22
        _rrect(canvas, -120, -96, 240, 34, 14, shade(c, 0.15))
        p = skia.Path(); p.moveTo(-92, -86); p.lineTo(-104, -210); p.quadTo(0, -236, 104, -210); p.lineTo(92, -86); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(-96, -120, 96, -120, paint_stroke(shade(c, 0.3), 6))
    elif kind == "ushanka":     # gorro soviético de piel con orejeras
        c = int(col, 16) | 0xFF000000 if col else 0xFF4A3E34
        fur = shade(c, 0.25)
        for sx in (-1, 1):      # orejeras
            ear = skia.Rect.MakeXYWH(sx * 104 - 30, -70, 60, 110)
            canvas.drawRoundRect(ear, 26, 26, paint_fill(fur)); canvas.drawRoundRect(ear, 26, 26, paint_stroke(INK, 5))
        p = skia.Path(); p.moveTo(-104, -70); p.cubicTo(-104, -190, 104, -190, 104, -70); p.close()
        _shape(canvas, p, c)
        _rrect(canvas, -116, -96, 232, 40, 18, fur)
        for k in range(-4, 5):
            canvas.drawLine(k * 26, -92, k * 26 + 4, -62, paint_stroke(shade(fur, -0.2), 3))
    elif kind == "casco_sov":   # casco militar soviético
        c = int(col, 16) | 0xFF000000 if col else 0xFF3E4A3A
        p = skia.Path(); p.moveTo(-124, -50); p.cubicTo(-120, -200, 120, -200, 124, -50)
        p.quadTo(0, -70, -124, -50); p.close()
        _shape(canvas, p, c)
        canvas.drawLine(-80, -120, -20, -150, paint_stroke(shade(c, 0.3), 6))
    elif kind == "bobby":       # casco de policía victoriano (custodian) con placa
        c = int(col, 16) | 0xFF000000 if col else 0xFF1A2236
        p = skia.Path(); p.moveTo(-92, -70); p.cubicTo(-104, -150, -70, -228, 0, -236); p.cubicTo(70, -228, 104, -150, 92, -70); p.close()
        _shape(canvas, p, c)
        canvas.drawCircle(0, -244, 13, paint_fill(c)); canvas.drawCircle(0, -244, 13, paint_stroke(INK, 4))
        _rrect(canvas, -108, -86, 216, 20, 10, shade(c, -0.25))
        star = skia.Path()
        for i in range(16):
            r = 24 if i % 2 == 0 else 15
            a = -math.pi / 2 + i * math.pi / 8
            (star.moveTo if i == 0 else star.lineTo)(r * math.cos(a), -140 + r * math.sin(a))
        star.close(); _shape(canvas, star, 0xFFC8CCD2, 3)
        canvas.drawRect(skia.Rect.MakeXYWH(-40, -205, 14, 80), paint_fill(argb(WHITE, 0.12)))
    elif kind == "bombin":      # bombín victoriano
        c = int(col, 16) | 0xFF000000 if col else 0xFF1E1C1A
        p = skia.Path(); p.moveTo(-74, -84); p.cubicTo(-84, -200, 84, -200, 74, -84); p.close()
        _shape(canvas, p, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-74, -106, 148, 18), paint_fill(shade(c, -0.5)))
        _rrect(canvas, -120, -94, 240, 22, 11, c)
        canvas.drawRect(skia.Rect.MakeXYWH(-40, -170, 14, 56), paint_fill(argb(WHITE, 0.14)))
    elif kind == "policia":
        c = int(col, 16) | 0xFF000000 if col else 0xFF1F3C88
        p = skia.Path(); p.moveTo(-96, -78); p.lineTo(-120, -150); p.quadTo(0, -190, 120, -150); p.lineTo(96, -78); p.close()
        _shape(canvas, p, c)
        _rrect(canvas, -100, -92, 200, 24, 10, INK)
        star = skia.Path()
        for i in range(10):
            r = 18 if i % 2 == 0 else 8
            a = -math.pi / 2 + i * math.pi / 5
            (star.moveTo if i == 0 else star.lineTo)(r * math.cos(a), -128 + r * math.sin(a))
        star.close(); _shape(canvas, star, 0xFFFFC23A, 3)


# ------------------------------------------------------------------ objetos en mano
def draw_held_prop(canvas, name, hand, ang, t=0.0):
    canvas.save()
    canvas.translate(*hand)
    draw_prop(canvas, name, t, held=True)
    canvas.restore()


def draw_prop(canvas, name, t=0.0, held=False, scale=1.0):
    """Dibuja el objeto centrado en (0,0) (en la mano si held=True)."""
    canvas.save()
    canvas.scale(scale, scale)
    if name == "bolsa_dinero":
        canvas.translate(0, 55)
        p = skia.Path(); p.moveTo(-18, -50); p.cubicTo(-80, -10, -80, 60, 0, 60); p.cubicTo(80, 60, 80, -10, 18, -50); p.close()
        _shape(canvas, p, 0xFFC9A26B)
        canvas.drawLine(-22, -46, 22, -46, paint_stroke(INK, 8))
        f = skia.Font(skia.Typeface("DejaVu Sans", skia.FontStyle.Bold()), 54)
        canvas.drawString("$", -16, 32, f, paint_fill(0xFF3E7B2E))
    elif name == "pico":
        canvas.rotate(-30)
        canvas.drawLine(0, 30, 0, -120, paint_stroke(INK, 18)); canvas.drawLine(0, 30, 0, -120, paint_stroke(0xFFB57A45, 10))
        p = skia.Path(); p.moveTo(-90, -100); p.quadTo(0, -150, 90, -100); p.quadTo(0, -125, -90, -100); p.close()
        _shape(canvas, p, 0xFF9AA3B5, 5)
    elif name == "periodico":
        canvas.rotate(-6)
        _rrect(canvas, -10, -110, 120, 150, 4, 0xFFF3EEDF)
        canvas.drawRect(skia.Rect.MakeXYWH(2, -100, 96, 18), paint_fill(INK))
        for k in range(6):
            canvas.drawLine(4, -70 + k * 16, 96 - (k % 2) * 30, -70 + k * 16, paint_stroke(0xFF8A8577, 5))
    elif name == "moneda":
        canvas.drawCircle(0, -10, 30, paint_fill(0xFFFFC23A)); canvas.drawCircle(0, -10, 30, paint_stroke(INK, 5))
        canvas.drawCircle(0, -10, 18, paint_stroke(0xFFD99A10, 4))
    elif name == "pepita":
        p = skia.Path(); p.moveTo(-30, 0); p.lineTo(-18, -34); p.lineTo(14, -40); p.lineTo(36, -12); p.lineTo(20, 14); p.lineTo(-14, 12); p.close()
        _shape(canvas, p, 0xFFFFC93C, 5)
        canvas.drawLine(-10, -26, 10, -30, paint_stroke(argb(WHITE, 0.8), 5))
        g = paint_fill(argb(0xFFFFF0A0, 0.4 + 0.3 * math.sin(t * 8))); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        canvas.drawCircle(0, -14, 40, g)
    elif name == "dinamita":
        canvas.rotate(-20)
        _rrect(canvas, -18, -110, 36, 110, 8, 0xFFE8384F)
        canvas.drawLine(0, -110, 10, -140, paint_stroke(INK, 4))
        sp = paint_fill(argb(0xFFFFD34A, 0.9)); sp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 4))
        canvas.drawCircle(10, -142, 9 + 4 * math.sin(t * 30), sp)
    elif name == "lupa":
        canvas.rotate(-35)
        canvas.drawLine(0, 0, 0, -60, paint_stroke(INK, 16)); canvas.drawLine(0, 0, 0, -60, paint_stroke(0xFF7A4B2A, 9))
        canvas.drawCircle(0, -100, 42, paint_fill(argb(0xFFBFE9FF, 0.55))); canvas.drawCircle(0, -100, 42, paint_stroke(INK, 9))
    elif name == "celular":
        _rrect(canvas, -26, -100, 52, 96, 10, 0xFF2A2638)
        canvas.drawRect(skia.Rect.MakeXYWH(-19, -90, 38, 72), paint_fill(0xFF6FD3FF))
    elif name == "maletin":
        canvas.translate(0, 30)
        canvas.drawRoundRect(skia.Rect.MakeXYWH(-22, -40, 44, 26), 8, 8, paint_stroke(INK, 8))
        _rrect(canvas, -60, -20, 120, 80, 10, 0xFF6B3E26)
        canvas.drawRect(skia.Rect.MakeXYWH(-8, 6, 16, 12), paint_fill(0xFFFFC23A))
    elif name == "billetes":
        for k in range(3):
            canvas.save(); canvas.rotate(-12 + k * 12)
            _rrect(canvas, -10, -70, 100, 50, 4, 0xFF7BC96F, 4)
            canvas.drawCircle(40, -45, 13, paint_stroke(0xFF3E7B2E, 4)); canvas.restore()
    elif name == "taza":
        _rrect(canvas, -22, -60, 44, 54, 8, WHITE)
        canvas.drawCircle(26, -36, 12, paint_stroke(INK, 6))
        for k in range(2):
            canvas.drawLine(-8 + k * 14, -70, -4 + k * 14, -90 - 4 * math.sin(t * 5 + k), paint_stroke(argb(0xFFFFFFFF, 0.7), 4))
    elif name == "linterna":
        # haz de luz hacia delante (+x)
        cone = skia.Path(); cone.moveTo(30, -12); cone.lineTo(520, -130); cone.lineTo(520, 110); cone.lineTo(30, 12); cone.close()
        lp = skia.Paint(AntiAlias=True)
        lp.setShader(skia.GradientShader.MakeLinear([(30, 0), (520, 0)], [0x88FFF3C4, 0x00FFF3C4]))
        lp.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 14))
        canvas.drawPath(cone, lp)
        _rrect(canvas, -28, -13, 60, 26, 6, 0xFF3A3D45, 5)
        _rrect(canvas, 26, -17, 14, 34, 4, 0xFF7C8290, 4)
        g = paint_fill(0xCCFFF6D0); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 8))
        canvas.drawCircle(42, 0, 16, g)
    elif name == "farol_mano":
        # linterna victoriana de ojo de buey (latón) con luz cálida de aceite
        g = paint_fill(0x77FFC060); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 26))
        canvas.drawCircle(4, 40, 70, g)
        canvas.drawLine(0, -20, 0, 6, paint_stroke(INK, 6))
        _rrect(canvas, -30, 6, 60, 74, 10, 0xFF8A6A34, 5)
        _rrect(canvas, -36, -4, 72, 14, 6, 0xFF5A4424, 4)
        canvas.drawCircle(0, 44, 20, paint_fill(0xFFFFE6A0)); canvas.drawCircle(0, 44, 20, paint_stroke(INK, 4))
    elif name in ("pertiga", "pertiga_off"):
        # pértiga del farolero: vara larga hacia arriba con la mecha encendida (o el apagador) en la punta
        canvas.drawLine(0, 120, 70, -420, paint_stroke(INK, 14))
        canvas.drawLine(0, 120, 70, -420, paint_stroke(0xFF6A4A2A, 7))
        _rrect(canvas, 60, -446, 22, 34, 4, 0xFF8A6A34, 4)
        if name == "pertiga_off":
            canvas.drawLine(80, -440, 110, -470, paint_stroke(INK, 8))
            canvas.restore()
            return
        fl = 1 + 0.15 * math.sin(t * 19)
        g = paint_fill(0x88FFB347); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 18))
        canvas.drawCircle(71, -462, 30 * fl, g)
        canvas.drawCircle(71, -458, 9 * fl, paint_fill(0xFFFFE08A))
    elif name == "vela":
        _rrect(canvas, -12, -70, 24, 64, 5, 0xFFEDE6CF, 4)
        fl = 1 + 0.15 * math.sin(t * 17) + 0.08 * math.sin(t * 31)
        g = paint_fill(0x66FFB347); g.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, 22))
        canvas.drawCircle(0, -92, 46 * fl, g)
        p = skia.Path(); p.moveTo(0, -112 * fl + 10); p.quadTo(14, -86, 0, -74); p.quadTo(-14, -86, 0, -112 * fl + 10)
        canvas.drawPath(p, paint_fill(0xFFFFC34D))
    elif name == "mapa":
        # mapa de papel desplegado con ruta roja punteada (sostenido delante del cuerpo)
        canvas.rotate(-8)
        pts = [(-40, -150), (60, -160), (150, -146), (150, -10), (60, -22), (-40, -8)]
        p = skia.Path(); p.moveTo(*pts[0])
        for q in pts[1:]:
            p.lineTo(*q)
        p.close()
        _shape(canvas, p, 0xFFE9E2CC, 5)
        canvas.drawLine(60, -160, 60, -22, paint_stroke(0xFFB8AF98, 3))
        for k in range(3):     # curvas de nivel
            cp = skia.Path(); cp.moveTo(-28, -120 + k * 30); cp.cubicTo(10, -140 + k * 30, 70, -90 + k * 26, 140, -120 + k * 30)
            canvas.drawPath(cp, paint_stroke(0xFF8FA6B8, 3))
        rp = skia.Path(); rp.moveTo(-26, -30); rp.cubicTo(20, -60, 40, -110, 120, -128)
        st = paint_stroke(0xFFD0352B, 5)
        st.setPathEffect(skia.DashPathEffect.Make([12, 8], 0))
        canvas.drawPath(rp, st)
        canvas.drawLine(112, -136, 128, -120, paint_stroke(0xFFD0352B, 5))
        canvas.drawLine(128, -136, 112, -120, paint_stroke(0xFFD0352B, 5))
    elif name == "tamboril":
        # tamboril medieval colgado, con baqueta
        canvas.translate(0, 40)
        _rrect(canvas, -70, -60, 140, 90, 20, 0xFF8A5A30)
        canvas.drawOval(skia.Rect.MakeXYWH(-70, -76, 140, 34), paint_fill(0xFFE8D8B0)); canvas.drawOval(skia.Rect.MakeXYWH(-70, -76, 140, 34), paint_stroke(INK, 5))
        for k in range(5):
            canvas.drawLine(-60 + k * 30, -52, -45 + k * 30, 22, paint_stroke(0xFFE8D8B0, 3))
        a = math.sin(t * 18) * 25
        canvas.save(); canvas.translate(40, -70); canvas.rotate(-40 + a)
        canvas.drawLine(0, 0, 0, -90, paint_stroke(INK, 10)); canvas.drawLine(0, 0, 0, -90, paint_stroke(0xFFC8A070, 5))
        canvas.drawCircle(0, -94, 10, paint_fill(0xFFE8D8B0)); canvas.drawCircle(0, -94, 10, paint_stroke(INK, 4))
        canvas.restore()
    elif name == "flauta":
        canvas.rotate(-55)
        canvas.drawLine(0, 20, 0, -200, paint_stroke(INK, 18)); canvas.drawLine(0, 20, 0, -200, paint_stroke(0xFFC8A070, 11))
        for k in range(5):
            canvas.drawCircle(0, -40 - k * 30, 4, paint_fill(INK))
    elif name == "gaita":
        bag = skia.Path(); bag.addOval(skia.Rect.MakeXYWH(-70, -90, 120, 90))
        _shape(canvas, bag, 0xFF6A4A2A)
        for k, (dx, L) in enumerate(((-30, 150), (0, 190), (25, 120))):
            canvas.drawLine(dx, -80, dx - 20 + k * 20, -80 - L, paint_stroke(INK, 12))
            canvas.drawLine(dx, -80, dx - 20 + k * 20, -80 - L, paint_stroke(0xFF3A2414, 7))
        canvas.drawLine(40, -40, 110, 20, paint_stroke(INK, 12)); canvas.drawLine(40, -40, 110, 20, paint_stroke(0xFF3A2414, 7))
    elif name == "martillo":
        canvas.rotate(-30 + math.sin(t * 14) * 35)
        canvas.drawLine(0, 20, 0, -110, paint_stroke(INK, 14)); canvas.drawLine(0, 20, 0, -110, paint_stroke(0xFF9A6A3A, 8))
        _rrect(canvas, -36, -136, 72, 32, 6, 0xFF6A6E78, 5)
    elif name == "cartel":
        canvas.drawLine(0, 20, 0, -160, paint_stroke(INK, 14)); canvas.drawLine(0, 20, 0, -160, paint_stroke(0xFFB57A45, 7))
        _rrect(canvas, -80, -260, 160, 100, 8, WHITE)
    canvas.restore()
