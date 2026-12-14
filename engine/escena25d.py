"""
Escenarios 2.5D por capas: profundidad real con parallax, profundidad de campo e iluminación volumétrica.

Modelo: la cámara mira un conjunto de capas planas a distintas profundidades z (z = 1 es el plano de los
personajes). Cada capa se dibuja en coordenadas 1080x1920 "como se ve en reposo". La cámara puede:
  - desplazarse lateral/verticalmente (x, y en px del plano z = 1),
  - avanzar (push-in) una distancia d (0..<1 respecto al plano z = 1),
  - girar levemente (rot, grados; las capas lejanas giran menos -> sensación de órbita).
Escala de una capa: k = z / (z - d); desplazamiento en pantalla = -x * k / z  (las cercanas se mueven más).
Profundidad de campo: cada capa puede llevar un desenfoque gaussiano (blur, px de pantalla).

  esc = Escena([Capa(8, cielo, blur=6), Capa(1, personajes), Capa(0.5, ramas, blur=10)],
               cam=lambda tl: dict(x=-80 + 60 * tl, d=0.15 * tl))
  s.draw(0, 3, esc.draw, space="world_back")
"""
import math

import skia

import illus as IL

W, H = 1080, 1920


class Capa:
    def __init__(self, z, fn, blur=0.0, alpha=1.0, blend=None, nombre=""):
        self.z, self.fn, self.blur, self.alpha, self.blend, self.nombre = z, fn, blur, alpha, blend, nombre


class Escena:
    def __init__(self, capas, cam=None, foco=1.0):
        self.capas = sorted(capas, key=lambda k: -k.z)
        self.cam = cam or (lambda tl: {})
        self.foco = foco

    def draw(self, c, tl, u=None):
        cam = self.cam(tl)
        x, y, d, rot = cam.get("x", 0.0), cam.get("y", 0.0), cam.get("d", 0.0), cam.get("rot", 0.0)
        for capa in self.capas:
            z = capa.z
            k = z / max(0.05, z - d)
            c.save()
            c.translate(W / 2, H / 2)
            if rot:
                c.rotate(rot / max(0.6, z) ** 0.5)
            c.scale(k, k)
            c.translate(-W / 2 - x / z, -H / 2 - y / z)
            b = capa.blur(tl) if callable(capa.blur) else capa.blur
            if b > 0.3 or capa.alpha < 1.0 or capa.blend is not None:
                p = skia.Paint()
                if b > 0.3:
                    p.setImageFilter(skia.ImageFilters.Blur(b / k, b / k))
                if capa.alpha < 1.0:
                    p.setAlphaf(capa.alpha)
                if capa.blend is not None:
                    p.setBlendMode(capa.blend)
                c.saveLayer(None, p)
                capa.fn(c, tl)
                c.restore()
            else:
                capa.fn(c, tl)
            c.restore()


def lerp(a, b, t):
    return a + (b - a) * t


def smooth(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def mover(dur, x=(0, 0), y=(0, 0), d=(0, 0), rot=(0, 0), ease=True):
    """Cámara lineal/suave entre dos estados a lo largo de dur segundos."""
    def cam(tl):
        u = max(0.0, min(1.0, tl / dur))
        if ease:
            u = 0.5 - 0.5 * math.cos(math.pi * u) * 0.65 + (u - 0.5) * 0.35   # casi lineal, sin frenazo
        return dict(x=lerp(*x, u), y=lerp(*y, u), d=lerp(*d, u), rot=lerp(*rot, u))
    return cam


# ------------------------------------------------------------------ luz volumétrica y atmósfera
def haz(c, x0, y0, x1, y1, w0, w1, col, a=0.35, blur_=26):
    """Haz de luz (faro, farola, linterna) como cono con caída de intensidad, mezclado en modo pantalla."""
    ang = math.atan2(y1 - y0, x1 - x0)
    nx, ny = -math.sin(ang), math.cos(ang)
    p = skia.Path()
    p.moveTo(x0 + nx * w0 / 2, y0 + ny * w0 / 2); p.lineTo(x1 + nx * w1 / 2, y1 + ny * w1 / 2)
    p.lineTo(x1 - nx * w1 / 2, y1 - ny * w1 / 2); p.lineTo(x0 - nx * w0 / 2, y0 - ny * w0 / 2); p.close()
    pt = IL.lin(x0, y0, x1, y1, [(int(255 * a) << 24) | (col & 0xFFFFFF), col & 0x00FFFFFF])
    pt.setBlendMode(skia.BlendMode.kScreen)
    pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, blur_))
    c.drawPath(p, pt)


def halo(c, x, y, r, col, a=0.5):
    p = IL.rad(x, y, r, [(int(255 * a) << 24) | (col & 0xFFFFFF), col & 0x00FFFFFF])
    p.setBlendMode(skia.BlendMode.kScreen)
    c.drawCircle(x, y, r, p)


def niebla(c, tl, y0, y1, a=0.3, col=0xFFB8C4D8, vel=20, seed=0, n=6):
    """Bancos de niebla que derivan lentamente."""
    for i in range(n):
        f = (i + 0.5) / n
        yy = y0 + (y1 - y0) * f
        xx = ((tl * vel * (0.6 + 0.4 * ((i * 7 + seed) % 5) / 5) + i * 377 + seed * 91) % 2400) - 900
        p = IL.P(col, a * (0.55 + 0.45 * math.sin(i * 1.7 + seed)))
        IL.blur(p, 60)
        c.drawOval(skia.Rect.MakeXYWH(xx, yy - 70, 1300, 150), p)
        c.drawOval(skia.Rect.MakeXYWH(xx - 1500, yy - 50, 1100, 120), p)


def lluvia(c, tl, n=160, largo=60, ang=8, a=0.35, vel=1800, seed=1, grosor=2.0, area=(-200, -200, W + 200, H + 200),
           col=0xFFD8E4F4):
    x0, y0, x1, y1 = area
    dx = math.tan(math.radians(ang)) * largo
    for i in range(n):
        h = (i * 7919 + seed * 104729) % 100000 / 100000.0
        g = (i * 3571 + seed * 7) % 1000 / 1000.0
        x = x0 + (x1 - x0) * h
        y = y0 + ((g * (y1 - y0) + tl * vel * (0.8 + 0.4 * h)) % (y1 - y0))
        c.drawLine(x, y, x + dx, y + largo, IL.S(col, grosor, a * (0.5 + 0.5 * g)))


def reflejo(c, x, y, w, largo, col, a=0.35):
    """Reflejo alargado de una luz en el asfalto mojado (franja vertical difusa)."""
    p = IL.lin(x, y, x, y + largo, [(int(255 * a) << 24) | (col & 0xFFFFFF), col & 0x00FFFFFF])
    p.setBlendMode(skia.BlendMode.kScreen)
    p.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle, w * 0.35))
    c.drawRect(skia.Rect.MakeXYWH(x - w / 2, y, w, largo), p)


def bokeh(c, tl, n=18, seed=3, area=(0, 0, W, H), cols=(0xFFFFB050, 0xFF9AC0FF, 0xFFFFE0A0), r=(20, 60), a=0.35):
    x0, y0, x1, y1 = area
    for i in range(n):
        h = (i * 7919 + seed * 31) % 1000 / 1000.0
        g = (i * 3571 + seed * 17) % 1000 / 1000.0
        rr = r[0] + (r[1] - r[0]) * ((i * 13 + seed) % 7) / 6
        halo(c, x0 + (x1 - x0) * h, y0 + (y1 - y0) * g, rr, cols[i % len(cols)], a * (0.7 + 0.3 * math.sin(tl * 2 + i)))


def sombra_suelo(c, x, y, w, a=0.45, sx=0.0):
    """Sombra suave de un personaje proyectada en el suelo (elipse difusa, sx = desplazamiento por la luz)."""
    p = IL.P(0xFF000000, a)
    IL.blur(p, w * 0.12)
    c.drawOval(skia.Rect.MakeXYWH(x - w / 2 + sx, y - w * 0.07, w, w * 0.14), p)
