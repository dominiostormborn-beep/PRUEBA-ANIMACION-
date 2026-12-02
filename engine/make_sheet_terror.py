"""Hoja de personajes en modo TERROR -> docs/hoja_terror.png"""
import os, sys, math, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from character import Character

def bg(c, W, H):
    p = skia.Paint()
    p.setShader(skia.GradientShader.MakeRadial((W/2, H/2), W*0.7, [0xFF2B2F3A, 0xFF0B0C12], [0.0, 1.0]))
    c.drawRect(skia.Rect.MakeWH(W, H), p)
    # pared y piso
    c.drawRect(skia.Rect.MakeXYWH(0, 680, W, 4), skia.Paint(Color=0x33FFFFFF))
    c.drawRect(skia.Rect.MakeXYWH(0, 1400, W, 4), skia.Paint(Color=0x33FFFFFF))

def label(c, txt, x, y):
    f = skia.Font(skia.Typeface.MakeFromFile(os.path.join(os.path.dirname(__file__), "assets/fonts/LilitaOne-Regular.ttf")), 34)
    w = f.measureText(txt)
    c.drawString(txt, x - w/2, y, f, skia.Paint(AntiAlias=True, Color=0xFFE8E2D0))

def main(out):
    W, H = 2400, 1480
    surf = skia.Surface(W, H); c = surf.getCanvas(); bg(c, W, H)
    t = 1.37
    row1 = [
        ("1. Protagonista", dict(color="coral", style="terror"), "neutral", {}, None),
        ("2. Pánico", dict(color="palido", style="terror"), "terror", {"emote": "sudor"}, None),
        ("3. Linterna (luz abajo)", dict(color="azul_frio", style="terror", light="abajo"), "linterna", {"prop": "linterna"}, None),
        ("4. Asomándose", dict(color="cera", style="terror"), "asomarse", {}, None),
        ("5. Paralizado + sombra", dict(color="musgo", style="terror", cast_shadow=dict(skew=0.45, sy=1.2, alpha=0.5, blur=7, dx=-40)), "paralizado", {}, None),
        ("6. Escuchando", dict(color="lila_palido", style="terror", hat="gorro:5B5F6B"), "escuchar", {}, None),
    ]
    for i, (lab, kw, pose, extra, _) in enumerate(row1):
        x = 210 + i * 395
        ch = Character("x", x=x, y=650, scale=0.88, facing=1, seed=i + 3, **kw)
        ch.do(0, 10, "pose", name=pose, fade=0, **extra)
        ch.draw(c, t)
        label(c, lab, x, 712)
    row2 = [
        ("7. Sombra (silueta)", dict(silhouette=True, height=1.35, head_size=0.9), "neutral", {}),
        ("8. Ente de cuencas vacías", dict(color="hueso", eyes="vacios", height=1.45, arms=1.45, head_size=0.85), "acechar", {"extra": {"mouth": "grin_evil"}}),
        ("9. Sonrisa en la oscuridad", dict(silhouette=True, height=1.2), "acechar", {"extra": {"mouth": "grin_evil", "head_tilt": 34}}),
        ("10. Fantasma", dict(color="palido", eyes="vacios", style="terror", height=0.85), "paralizado", {"extra": {"mouth": "o", "mouth_open": 0.8, "fear": 0}}),
        ("11. Vela (luz abajo)", dict(color="oxido", style="terror", light="abajo"), "hold", {"prop": "vela"}),
        ("12. Estilo original", dict(color="coral"), "neutral", {}),
    ]
    for i, (lab, kw, pose, extra) in enumerate(row2):
        x = 210 + i * 395
        ch = Character("x", x=x, y=1395 - (60 if i == 3 else 0), scale=0.82, facing=1 if i != 1 else -1, seed=i + 11, **kw)
        ch.do(0, 10, "pose", name=pose, fade=0, **extra)
        if i == 3:   # fantasma semitransparente
            p = skia.Paint(); p.setAlphaf(0.75); c.saveLayer(None, p); ch.draw(c, t); c.restore()
        else:
            ch.draw(c, t)
        label(c, lab, x, 1455)
    surf.makeImageSnapshot().save(out, skia.kPNG)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "docs", "hoja_terror.png"))
