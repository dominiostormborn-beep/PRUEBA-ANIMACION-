"""Hoja de personajes (frente y 3/4) -> hoja_personajes.png.
  node engine3d/render.js projects/llorona3d/sets/hoja.html <dir> --fps 1 --dur 15 --w 720 --h 1280
  python3 projects/llorona3d/hoja.py <dir>
"""
import glob
import os
import sys

import skia

HERE = os.path.dirname(os.path.abspath(__file__))
fs = sorted(glob.glob(os.path.join(sys.argv[1], "[0-9]*.png")))
labels = ['MARÍA (en vida) · frente', 'MARÍA · 3/4', 'MARÍA · llanto', 'LA LLORONA · frente', 'LA LLORONA · 3/4',
          'LA LLORONA · TENEBROSA', 'HOMBRE RICO · frente', 'HOMBRE RICO · 3/4', 'LA OTRA MUJER · frente', 'LA OTRA MUJER · 3/4',
          'LOS DOS HIJOS', 'LA ABUELA Y EL NIÑO', 'MEXICAS', 'MEXICAS', 'CABALLO DEL CARRUAJE']
cw, ch, cols, rows = 480, 853, 5, 3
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
