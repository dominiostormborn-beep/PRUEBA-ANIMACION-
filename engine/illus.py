"""
Ilustración 2D vectorial (skia) para fondos: cielos estrellados, cordilleras con nieve y parallax,
hielo, piedra, niebla. Todo se dibuja en coordenadas del lienzo (1080x1920 por defecto).

Paleta Andes: azules helados, blancos de nieve, ocres y dorados incas.
"""
import math

import numpy as np
import skia

W, H = 1080, 1920


def P(color, a=None):
    p = skia.Paint(AntiAlias=True)
    if a is not None:
        color = (int(255 * max(0.0, min(1.0, a))) << 24) | (color & 0xFFFFFF)
    p.setColor(color)
    return p


def S(color, w, a=None, cap=True):
    p = P(color, a)
    p.setStyle(skia.Paint.kStroke_Style)
    p.setStrokeWidth(w)
    if cap:
        p.setStrokeCap(skia.Paint.kRound_Cap)
        p.setStrokeJoin(skia.Paint.kRound_Join)
    return p


def lin(x0, y0, x1, y1, cols, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeLinear([(x0, y0), (x1, y1)], cols, pos))
    return p


def rad(x, y, r, cols, pos=None):
    p = skia.Paint(AntiAlias=True)
    p.setShader(skia.GradientShader.MakeRadial((x, y), r, cols, pos))
    return p


def blur(p, s):
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, s))
    return p


def mix(c1, c2, k):
    k = max(0.0, min(1.0, k))
    out = 0
    for sh in (24, 16, 8, 0):
        a, b = (c1 >> sh) & 255, (c2 >> sh) & 255
        out |= int(a + (b - a) * k) << sh
    return out


# ------------------------------------------------------------------ cielo
def sky(c, top, mid, bottom, y0=0, y1=H, x0=-400, x1=W + 400, mid_pos=0.6):
    c.drawRect(skia.Rect.MakeLTRB(x0, y0 - 600, x1, y1), lin(0, y0, 0, y1, [top, mid, bottom], [0.0, mid_pos, 1.0]))


_STAR = {}


def stars(c, t, n=700, seed=1, rect=(-300, -500, W + 600, 1400), milky=True, bright=1.0, twinkle=True):
    """Cielo andino muy estrellado + Vía Láctea en diagonal."""
    key = (n, seed, rect)
    if key not in _STAR:
        r = np.random.default_rng(seed)
        x0, y0, w, h = rect
        pts = np.column_stack([x0 + r.random(n) * w, y0 + r.random(n) * h, r.random(n) ** 3, r.random(n) * 6.28,
                               r.random(n)])
        # estrellas extra concentradas en la banda de la Vía Láctea
        m = n // 2
        u = r.random(m)
        off = r.normal(0, 70, m)
        bx = x0 + u * w
        by = y0 + h * 0.85 - u * h * 0.8 + off
        pts2 = np.column_stack([bx, by, r.random(m) ** 4 * 0.6, r.random(m) * 6.28, r.random(m)])
        _STAR[key] = (pts, pts2)
    pts, pts2 = _STAR[key]
    x0, y0, w, h = rect
    if milky:
        c.save()
        c.translate(x0 + w / 2, y0 + h * 0.45)
        c.rotate(-38)
        for k, (ww, a, col) in enumerate(((520, 0.10, 0xFF7C8DD8), (300, 0.12, 0xFFB7C2F0), (130, 0.10, 0xFFE8E0FF))):
            p = P(col, a * bright)
            blur(p, ww * 0.45)
            c.drawOval(skia.Rect.MakeXYWH(-w, -ww / 2, 2 * w, ww), p)
        # nubes oscuras de polvo dentro de la banda
        r = np.random.default_rng(seed + 9)
        for k in range(14):
            p = P(0xFF02030A, 0.35 * bright)
            blur(p, 30)
            c.drawOval(skia.Rect.MakeXYWH(r.uniform(-w * 0.8, w * 0.8), r.uniform(-60, 30), r.uniform(80, 260),
                                          r.uniform(20, 60)), p)
        c.restore()
    for arr, mult in ((pts, 1.0), (pts2, 0.8)):
        for x, y, s, ph, col in arr:
            tw = 0.75 + 0.25 * math.sin(t * (2 + 3 * col) + ph * 7) if twinkle else 1.0
            a = (0.35 + 0.65 * s) * tw * bright * mult
            rr = 0.9 + 2.6 * s
            cc = 0xFFFFFFFF if col < 0.7 else (0xFFBFD4FF if col < 0.88 else 0xFFFFE2B8)
            if s > 0.55:
                g = P(cc, a * 0.35)
                blur(g, rr * 2.5)
                c.drawCircle(x, y, rr * 3, g)
            c.drawCircle(x, y, rr, P(cc, a))


def moon(c, x, y, r, col=0xFFEFF3FF, glow=0xFF8FA8FF):
    g = P(glow, 0.22)
    blur(g, r * 1.6)
    c.drawCircle(x, y, r * 2.6, g)
    c.drawCircle(x, y, r, P(col))
    for dx, dy, rr in ((-0.3, -0.2, 0.22), (0.25, 0.15, 0.16), (0.05, 0.4, 0.12)):
        c.drawCircle(x + dx * r, y + dy * r, rr * r, P(0xFFC9D2EE, 0.55))


# ------------------------------------------------------------------ montañas
_RIDGE = {}


def ridge(seed, x0, x1, base, amp, n=9, rough=0.52, peaks=None):
    """Línea de crestas por desplazamiento de punto medio. peaks: [(x_rel, altura_rel)] para picos fijos."""
    key = (seed, x0, x1, base, amp, n, rough, tuple(peaks or ()))
    if key in _RIDGE:
        return _RIDGE[key]
    r = np.random.default_rng(seed)
    N = 2 ** n
    ys = np.zeros(N + 1)
    ys[0], ys[-1] = r.random() * 0.4, r.random() * 0.4
    step, sc = N, 1.0
    while step > 1:
        half = step // 2
        for i in range(half, N, step):
            ys[i] = (ys[i - half] + ys[i + half]) / 2 + (r.random() - 0.5) * sc
        sc *= rough
        step = half
    xs = np.linspace(x0, x1, N + 1)
    if peaks:
        for px, ph, pw in peaks:
            d = (xs - (x0 + px * (x1 - x0))) / (pw * (x1 - x0))
            ys += ph * np.maximum(0, 1 - np.abs(d)) ** 1.3
    ys = (ys - ys.min()) / max(1e-6, (ys.max() - ys.min()))
    pts = list(zip(xs, base - ys * amp))
    _RIDGE[key] = pts
    return pts


def mountain(c, pts, bottom, top_col, bot_col, snow=None, snow_col=0xFFEAF1FF, snow_shade=0xFFA9BCE0,
             rim=None, outline=None, shade=0.35, seed=0, light=-1):
    """Cordillera rellena con degradado, casquetes de nieve, sombras de facetas y borde iluminado.
    snow: y de la línea de nieve (todo lo que está por encima lleva nieve). light: -1 luz desde la izquierda."""
    path = skia.Path()
    path.moveTo(pts[0][0], bottom)
    for x, y in pts:
        path.lineTo(x, y)
    path.lineTo(pts[-1][0], bottom)
    path.close()
    top = min(y for _, y in pts)
    c.drawPath(path, lin(0, top, 0, bottom, [top_col, bot_col]))
    c.save()
    c.clipPath(path, doAntiAlias=True)
    # facetas: desde cada pico local, una sombra triangular hacia el lado contrario a la luz
    ys = [y for _, y in pts]
    r = np.random.default_rng(seed)
    step = max(1, len(pts) // 60)
    for i in range(step, len(pts) - step, step):
        if ys[i] <= min(ys[max(0, i - step * 3):i + step * 3 + 1]):
            x, y = pts[i]
            w = (bottom - y) * r.uniform(0.5, 1.1)
            sh = skia.Path()
            sh.moveTo(x, y)
            sh.lineTo(x - light * w * 0.9, bottom)
            sh.lineTo(x - light * w * 0.08, bottom)
            sh.close()
            c.drawPath(sh, lin(0, y, 0, bottom, [(int(255 * shade) << 24), 0x00000000]))
    if snow is not None:
        sp = skia.Path()
        sp.moveTo(pts[0][0], pts[0][1])
        for x, y in pts:
            sp.lineTo(x, y)
        for i in range(len(pts) - 1, -1, -1):
            x, y = pts[i]
            depth = max(0.0, snow - y)
            jag = (math.sin(x * 0.11 + seed) * 0.5 + math.sin(x * 0.037 + seed * 2) * 0.5)
            yy = y + depth * (0.55 + 0.35 * jag) if depth > 0 else y
            sp.lineTo(x, yy)
        sp.close()
        c.drawPath(sp, lin(0, top, 0, snow, [snow_col, mix(snow_col, snow_shade, 0.6)]))
        # surcos de nieve (líneas diagonales que bajan de las crestas)
        for i in range(step, len(pts) - step, step * 2):
            x, y = pts[i]
            if y < snow - 20:
                L = (snow - y) * r.uniform(0.3, 0.8)
                c.drawLine(x, y + 6, x - light * L * 0.35, y + L, S(snow_shade, 3, 0.55))
    c.restore()
    if rim:
        rp = skia.Path()
        rp.moveTo(*pts[0])
        for q in pts[1:]:
            rp.lineTo(*q)
        c.drawPath(rp, S(rim, 3, 0.8))
    if outline:
        c.drawPath(path, S(outline, 4))
    return path


def fog(c, y, h, col, a=0.35, x0=-400, x1=W + 400):
    c.drawRect(skia.Rect.MakeLTRB(x0, y - h, x1, y + h), lin(0, y - h, 0, y + h, [col & 0x00FFFFFF, (int(255 * a) << 24) | (col & 0xFFFFFF), col & 0x00FFFFFF]))


# ------------------------------------------------------------------ hielo, piedra, textil
def ice_wall(c, t, seed=4, rect=(-200, -200, W + 400, H + 400)):
    """Pared de hielo azul profundo con capas, burbujas y grietas."""
    x0, y0, w, h = rect
    c.drawRect(skia.Rect.MakeXYWH(x0, y0, w, h), lin(0, y0, 0, y0 + h, [0xFF3A7DB4, 0xFF1D4E80, 0xFF0C2442]))
    r = np.random.default_rng(seed)
    # capas (estratos) de hielo
    for k in range(16):
        yy = y0 + h * (k + r.random() * 0.5) / 16
        pth = skia.Path()
        pth.moveTo(x0, yy)
        for i in range(1, 13):
            pth.lineTo(x0 + w * i / 12, yy + math.sin(i * 1.3 + k) * 40 + r.uniform(-15, 15))
        c.drawPath(pth, S(0xFF4F86B8 if k % 3 else 0xFF8DBDE6, r.uniform(2, 7), 0.18 + 0.15 * r.random()))
    # bloques translúcidos
    for k in range(22):
        cx, cy = x0 + r.random() * w, y0 + r.random() * h
        pth = skia.Path()
        m = r.integers(5, 8)
        for i in range(m):
            a = i / m * 6.283 + r.uniform(-0.3, 0.3)
            rr = r.uniform(60, 190)
            (pth.moveTo if i == 0 else pth.lineTo)(cx + math.cos(a) * rr, cy + math.sin(a) * rr * 0.7)
        pth.close()
        c.drawPath(pth, lin(cx - 150, cy - 150, cx + 150, cy + 150, [0x70A8D8F8, 0x1A0E2A4A]))
        c.drawPath(pth, S(0xFFD2ECFF, 2.5, 0.45))
    # burbujas
    for k in range(120):
        c.drawCircle(x0 + r.random() * w, y0 + r.random() * h, r.uniform(1.5, 6), S(0xFFCFE8FF, 1.4, 0.35))
    # grietas
    for k in range(7):
        x, y = x0 + r.random() * w, y0 + r.random() * h
        a = r.uniform(0, 6.28)
        pth = skia.Path()
        pth.moveTo(x, y)
        for i in range(14):
            a += r.uniform(-0.6, 0.6)
            x, y = x + math.cos(a) * 45, y + math.sin(a) * 45
            pth.lineTo(x, y)
        c.drawPath(pth, S(0xFFE6F4FF, 2.5, 0.55))
        c.drawPath(pth, S(0xFF9CCBF2, 8, 0.12))


def frost(c, rect, t, n=260, seed=7, a=0.8):
    """Escarcha: puntos y cristales con destellos."""
    x0, y0, w, h = rect
    r = np.random.default_rng(seed)
    P_ = r.random((n, 5))
    for px, py, s, ph, k in P_:
        x, y = x0 + px * w, y0 + py * h
        if k < 0.82:
            c.drawCircle(x, y, 0.8 + 2.4 * s, P(0xFFEAF5FF, a * (0.25 + 0.5 * s)))
        else:
            L = 4 + 12 * s
            tw = 0.5 + 0.5 * math.sin(t * 3 + ph * 9)
            p = S(0xFFFFFFFF, 1.6, a * (0.4 + 0.6 * tw))
            for ang in (0, 60, 120):
                ra = math.radians(ang + ph * 50)
                c.drawLine(x - math.cos(ra) * L, y - math.sin(ra) * L, x + math.cos(ra) * L, y + math.sin(ra) * L, p)


def stone(c, cx, cy, rw, rh, seed, col=0xFF4A4038, dark=0xFF1E1914, hi=0xFF7A6A5A, outline=0xFF0E0B09):
    """Piedra ilustrada: polígono redondeado con luz arriba-izquierda."""
    r = np.random.default_rng(seed)
    m = 9
    pth = skia.Path()
    pts = []
    for i in range(m):
        a = i / m * 6.283
        rr = 1 + r.uniform(-0.18, 0.12)
        pts.append((cx + math.cos(a) * rw * rr, cy + math.sin(a) * rh * rr))
    pth.moveTo((pts[-1][0] + pts[0][0]) / 2, (pts[-1][1] + pts[0][1]) / 2)
    for i in range(m):
        q = pts[i]
        nx = pts[(i + 1) % m]
        pth.quadTo(q[0], q[1], (q[0] + nx[0]) / 2, (q[1] + nx[1]) / 2)
    pth.close()
    c.drawPath(pth, lin(cx - rw, cy - rh, cx + rw * 0.6, cy + rh, [hi, col, dark], [0.0, 0.45, 1.0]))
    c.drawPath(pth, S(outline, 3, 0.9))
    return pth


def textile(c, x, y, w, h, t, rot=0.0, folds=3, seed=2):
    """Textil inca (tocapus) con bordes, pliegues suaves."""
    ROJO, OSC, ORO, CREMA, VERDE = 0xFF9E1C16, 0xFF1A0F0C, 0xFFD39A2A, 0xFFE9D9B5, 0xFF2E5B4A
    c.save()
    c.translate(x, y)
    c.rotate(rot)
    rect = skia.Rect.MakeXYWH(-w / 2, -h / 2, w, h)
    c.drawRect(rect, P(ROJO))
    # franjas del borde
    for k, col in enumerate((OSC, ORO, OSC)):
        b = 10 + k * 14
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, -h / 2 + b, w, 10), P(col))
        c.drawRect(skia.Rect.MakeXYWH(-w / 2, h / 2 - b - 10, w, 10), P(col))
    # tocapus: cuadrícula de diseños geométricos
    cols, rows = 6, 3
    cw, ch = (w - 60) / cols, (h - 150) / rows
    r = np.random.default_rng(seed)
    for j in range(rows):
        for i in range(cols):
            bx, by = -w / 2 + 30 + i * cw, -h / 2 + 75 + j * ch
            base = (OSC, CREMA, ORO, VERDE)[(i + j) % 4]
            fg = (ORO, ROJO, OSC, CREMA)[(i + 2 * j) % 4]
            c.drawRect(skia.Rect.MakeXYWH(bx + 4, by + 4, cw - 8, ch - 8), P(base))
            kind = (i * 3 + j) % 4
            cx_, cy_ = bx + cw / 2, by + ch / 2
            s = min(cw, ch) * 0.32
            if kind == 0:      # rombo escalonado
                for k in range(3, 0, -1):
                    d = s * k / 3
                    pth = skia.Path()
                    pth.moveTo(cx_, cy_ - d); pth.lineTo(cx_ + d, cy_); pth.lineTo(cx_, cy_ + d); pth.lineTo(cx_ - d, cy_)
                    pth.close()
                    c.drawPath(pth, P(fg if k % 2 else base))
            elif kind == 1:    # ajedrez
                q = s * 0.7
                for a in range(3):
                    for b in range(3):
                        if (a + b) % 2 == 0:
                            c.drawRect(skia.Rect.MakeXYWH(cx_ - 1.5 * q + a * q, cy_ - 1.5 * q + b * q, q, q), P(fg))
            elif kind == 2:    # cruz escalonada (chakana)
                q = s * 0.55
                for dx, dy in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
                    c.drawRect(skia.Rect.MakeXYWH(cx_ - q / 2 + dx * q, cy_ - q / 2 + dy * q, q, q), P(fg))
            else:              # escalones
                q = s * 0.5
                for k in range(4):
                    c.drawRect(skia.Rect.MakeXYWH(cx_ - 2 * q + k * q, cy_ + q - k * q * 0.8, q, q * (1 + k * 0.8)), P(fg))
    # pliegues: bandas de sombra/luz
    for k in range(folds):
        fx_ = -w / 2 + w * (k + 0.7) / (folds + 0.4)
        c.drawRect(skia.Rect.MakeXYWH(fx_ - 40, -h / 2, 80, h), lin(fx_ - 40, 0, fx_ + 40, 0,
                   [0x00000000, 0x66000000, 0x22FFFFFF, 0x00000000], [0.0, 0.45, 0.6, 1.0]))
    # trama del tejido
    for yy in range(int(-h / 2), int(h / 2), 6):
        c.drawLine(-w / 2, yy, w / 2, yy, S(0xFF000000, 1, 0.08, cap=False))
    c.drawRect(rect, S(0xFF0A0605, 4))
    c.restore()


# ------------------------------------------------------------------ figuras en sombra (niños: sin rasgos)
def curled(c, x, y, s, t, seed=0, col=0xFF05070D, rim=0xFF6F8FC4, rim_a=0.55, breathe=False):
    """Pequeña silueta sentada y acurrucada (rodillas al pecho, cabeza inclinada), vista en sombra.
    (x, y): base en el suelo; s: altura en px. Sin rasgos."""
    c.save()
    c.translate(x, y)
    k = 1 + (0.008 * math.sin(t * 1.5 + seed) if breathe else 0.0)
    c.scale(s / 100.0, s / 100.0 * k)
    body = skia.Path()
    # sentada abrazando las rodillas: espalda curva, hombros, rodillas al frente, pies
    body.moveTo(-42, 0)
    body.cubicTo(-52, -34, -40, -70, -14, -75)
    body.cubicTo(6, -79, 22, -71, 30, -60)
    body.cubicTo(43, -54, 47, -37, 41, -22)
    body.cubicTo(38, -12, 42, -4, 46, 0)
    body.close()
    head = skia.Path()
    head.addOval(skia.Rect.MakeXYWH(-12, -101, 32, 33))     # cabeza inclinada hacia las rodillas
    for pth in (body, head):
        c.drawPath(pth, P(col))
    # luz de borde (luna) sólo arriba-izquierda
    c.save()
    c.clipRect(skia.Rect.MakeLTRB(-60, -110, 10, -20))
    for pth in (body, head):
        c.drawPath(pth, S(rim, 2.6, rim_a))
    c.restore()
    c.restore()


def headlamp(c, x, y, ang, length, t, a=0.5, spread=16):
    """Haz de linterna frontal en la oscuridad."""
    c.save()
    c.translate(x, y)
    c.rotate(ang)
    pth = skia.Path()
    w = math.tan(math.radians(spread)) * length
    pth.moveTo(0, -3)
    pth.lineTo(length, -w)
    pth.lineTo(length, w)
    pth.lineTo(0, 3)
    pth.close()
    p = lin(0, 0, length, 0, [(int(255 * a) << 24) | 0xFFF1C8, 0x00FFF1C8])
    blur(p, 6)
    c.drawPath(pth, p)
    g = P(0xFFFFF4D8, 0.9)
    c.drawCircle(0, 0, 4, g)
    g2 = P(0xFFFFE9B0, 0.5)
    blur(g2, 10)
    c.drawCircle(0, 0, 14, g2)
    c.restore()
