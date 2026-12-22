"""Esconde nome e foto em prints de prova social, no padrão do Douglas:
nome -> rabisco laranja de marca-texto (opaco), foto -> emoji por cima.
Uso: python3 censurar.py entrada.jpg saida.png '<json>'
json = {"recorte":[x0,y0,x1,y1] (opcional, em px da imagem original),
        "nomes":[[x0,y0,x1,y1],...], "fotos":[[cx,cy,raio,"😎"],...], "borrar":[[x0,y0,x1,y1],...]}
As coordenadas são sempre da imagem ORIGINAL (antes do recorte)."""
import sys, json, math, random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter
try:
    import pillow_heif; pillow_heif.register_heif_opener()
except ImportError:
    pass

LARANJA = (239, 138, 52)
EMOJI_FONT = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

def rabisco(img, box, seed=0):
    rnd = random.Random(seed)
    x0, y0, x1, y1 = box
    h = y1 - y0; w = x1 - x0
    d = ImageDraw.Draw(img)
    # base opaca com borda irregular
    pts = []
    for i in range(13):
        pts.append((x0 + w * i / 12 + rnd.uniform(-3, 3), y0 + rnd.uniform(-h * .12, h * .05)))
    for i in range(13):
        pts.append((x1 - w * i / 12 + rnd.uniform(-3, 3), y1 + rnd.uniform(-h * .05, h * .12)))
    d.polygon(pts, fill=LARANJA)
    # traços de caneta passando um pouco das bordas
    for k in range(3):
        yy = y0 + h * (0.25 + 0.25 * k)
        line = []
        for i in range(25):
            t = i / 24
            line.append((x0 - w * .03 + t * w * 1.06, yy + math.sin(t * 9 + k) * h * .12 + rnd.uniform(-1, 1)))
        d.line(line, fill=LARANJA, width=max(4, int(h * .45)), joint="curve")
    return img

def emoji(img, cx, cy, r, ch="😎"):
    f = ImageFont.truetype(EMOJI_FONT, 109, layout_engine=ImageFont.Layout.RAQM) if False else ImageFont.truetype(EMOJI_FONT, 109)
    tile = Image.new("RGBA", (136, 128), (0, 0, 0, 0))
    ImageDraw.Draw(tile).text((0, 0), ch, font=f, embedded_color=True)
    tile = tile.crop(tile.getbbox())
    s = int(r * 2 * 1.12)
    tile = tile.resize((s, int(s * tile.height / tile.width)), Image.LANCZOS)
    # fundo escuro atrás do emoji para não vazar a foto
    d = ImageDraw.Draw(img)
    d.ellipse([cx - r * 1.05, cy - r * 1.05, cx + r * 1.05, cy + r * 1.05], fill=(18, 18, 18))
    img.paste(tile, (int(cx - tile.width / 2), int(cy - tile.height / 2)), tile)
    return img

def censurar(src, dst, spec):
    img = Image.open(src).convert("RGB")
    for i, b in enumerate(spec.get("borrar", [])):
        reg = img.crop(tuple(b)).filter(ImageFilter.GaussianBlur(18))
        img.paste(reg, tuple(b[:2]))
    for i, b in enumerate(spec.get("nomes", [])):
        rabisco(img, b, seed=i + 7)
    for f in spec.get("fotos", []):
        emoji(img, f[0], f[1], f[2], f[3] if len(f) > 3 else "😎")
    if spec.get("recorte"):
        img = img.crop(tuple(spec["recorte"]))
    img.save(dst)
    return dst

if __name__ == "__main__":
    censurar(sys.argv[1], sys.argv[2], json.loads(sys.argv[3]))
