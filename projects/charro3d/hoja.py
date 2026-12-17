"""Hoja de personajes (frente y 3/4) -> hoja_personajes.png.
  node engine3d/render.js projects/charro3d/sets/hoja.html <dir> --fps 1 --dur 9 --w 720 --h 1280
  python3 projects/charro3d/hoja.py <dir>
"""
import glob
import os
import sys

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
fs = sorted(glob.glob(os.path.join(sys.argv[1], "[0-9]*.png")))
labels = ['EL HOMBRE · frente', 'EL HOMBRE · 3/4', 'EL CHARRO NEGRO · normal', 'EL CHARRO NEGRO · 3/4',
          'EL CHARRO · TENEBROSA', 'LA ABUELA · frente', 'LA ABUELA · 3/4', 'EL CABALLO NEGRO · 3/4',
          'EL CABALLO NEGRO · perfil']
cw, ch, cols, rows = 480, 853, 5, 2
surf = skia.Surface(cw * cols, ch * rows)
c = surf.getCanvas()
c.clear(0xff1a161e)
font = skia.Font(skia.Typeface.MakeFromFile("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"), 26)
for i, (f, l) in enumerate(zip(fs, labels)):
    x, y = (i % cols) * cw, (i // cols) * ch
    c.drawImageRect(skia.Image.open(f), skia.Rect.MakeXYWH(x, y, cw, ch))
    c.drawRect(skia.Rect.MakeXYWH(x, y + ch - 50, cw, 50), skia.Paint(Color=0xcc000000))
    c.drawString(l, x + 16, y + ch - 16, font, skia.Paint(Color=0xfff2ecdc, AntiAlias=True))
surf.makeImageSnapshot().save(os.path.join(HERE, "hoja_personajes.png"), skia.kPNG)
print("ok", len(fs))
