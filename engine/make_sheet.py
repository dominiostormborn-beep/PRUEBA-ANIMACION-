"""Genera docs/hoja_personajes.png con el reparto de ejemplo y poses."""
import os, sys, skia
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from character import Character

def main(out):
    W, H = 2400, 1500
    surf = skia.Surface(W, H); c = surf.getCanvas(); c.clear(0xFFE9E4DA)
    specs = [("Rita","coral",dict(neckwear="bufanda:azul"),"neutral",None),
             ("Beto","menta",dict(hat="casco"),"point",None),
             ("Don Plata","mostaza",dict(hat="copa",mustache=True,neckwear="moño:rojo"),"smug","$"),
             ("Lalo","lila",dict(hat="gorra",glasses="redondas"),"surprise","!"),
             ("Sheriff","naranja",dict(hat="vaquero",neckwear="bufanda:rojo"),"angry","enojo"),
             ("Profe","cielo",dict(glasses="redondas",neckwear="corbata:azul"),"think","?")]
    for i,(n,col,kw,pose,em) in enumerate(specs):
        ch = Character(n, col, x=230+i*390, y=720, scale=0.95, facing=1 if i%2==0 else -1, seed=i, **kw)
        ch.do(0,10,"pose",name=pose,fade=0,**({"emote":em} if em else {})); ch.draw(c, 1.0)
    rows = [("arms_up","verde",None,"chispas",None),("shrug","rosa","gorro",None,None),("sad","gris",None,"sudor",None),
            ("wave","coral","fedora",None,None),("scared","menta","chef","sudor",None),("hold_up","mostaza","policia",None,"bolsa_dinero")]
    for i,(p,col,hat,em,prop) in enumerate(rows):
        ch = Character("x", col, x=230+i*390, y=1440, scale=0.95, facing=1, seed=i+7, hat=hat)
        kw = {}
        if em: kw["emote"]=em
        if prop: kw["prop"]=prop
        ch.do(0,10,"pose",name=p,fade=0,**kw); ch.draw(c, 1.0)
    surf.makeImageSnapshot().save(out, skia.kPNG)

if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "docs", "hoja_personajes.png"))
