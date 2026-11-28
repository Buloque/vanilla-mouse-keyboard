"""Gera o icone do mod (docs/images/icon.png, 512x512): um mouse com o botao esquerdo aceso e a tecla F.
Desenho original, so formas e texto; nao usa logotipos, personagens ou imagens do jogo.
Uso: python make-mod-icon.py   (requer Pillow e a fonte Arial Bold do Windows)"""
import os
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE = 512
S = 4  # superamostragem
W = SIZE * S


def px(*v):
    return [round(x * S) for x in v]


def mask(draw_fn):
    m = Image.new('L', (W, W), 0)
    draw_fn(ImageDraw.Draw(m))
    return m


def rounded(rect, radius):
    return mask(lambda d: d.rounded_rectangle(px(*rect), radius=radius * S, fill=255))


def gradient(top, bottom, y0=0, y1=SIZE):
    column = Image.new('RGBA', (1, W))
    for y in range(W):
        t = min(1.0, max(0.0, (y / S - y0) / (y1 - y0)))
        column.putpixel((0, y), tuple(round(a + (b - a) * t) for a, b in zip(top, bottom)) + (255,))
    return column.resize((W, W))


def paint(base, fill, m):
    layer = fill if isinstance(fill, Image.Image) else Image.new('RGBA', (W, W), fill)
    base.paste(layer, (0, 0), m)


def glow(base, m, color, blur, strength):
    soft = m.filter(ImageFilter.GaussianBlur(blur * S)).point(lambda v: min(255, round(v * strength)))
    layer = Image.new('RGBA', (W, W), color + (0,))
    layer.putalpha(soft)
    base.alpha_composite(layer)


def main():
    img = Image.new('RGBA', (W, W), (0, 0, 0, 0))
    # fundo: quadrado arredondado verde-floresta com borda dourada
    paint(img, gradient((226, 188, 92), (150, 108, 34)), rounded((8, 8, 504, 504), 104))
    paint(img, gradient((28, 84, 66), (8, 30, 38)), rounded((22, 22, 490, 490), 92))

    # fio do mouse
    paint(img, (226, 188, 92, 255),
          mask(lambda d: d.arc(px(206, 34, 306, 150), 90, 250, fill=255, width=12 * S)))

    body_rect = (112, 112, 336, 446)
    body = rounded(body_rect, 108)
    shadow = rounded((124, 130, 348, 462), 108)
    glow(img, shadow, (0, 0, 0), 10, 0.75)
    paint(img, gradient((250, 246, 232), (178, 170, 150), 112, 446), body)

    # botao esquerdo aceso
    left = ImageChops.multiply(body, mask(lambda d: d.rectangle(px(0, 0, 218, 252), fill=255)))
    glow(img, left, (255, 196, 40), 20, 0.9)
    paint(img, gradient((255, 224, 96), (232, 150, 22), 112, 252), left)

    # divisorias e roda
    for rect in ((218, 112, 230, 252), (112, 252, 336, 264)):
        paint(img, (20, 52, 48, 255), ImageChops.multiply(body, mask(lambda d, r=rect: d.rectangle(px(*r), fill=255))))
    paint(img, (20, 52, 48, 255), rounded((200, 148, 248, 226), 24))
    paint(img, gradient((226, 188, 92), (150, 108, 34), 156, 218), rounded((210, 158, 238, 216), 14))

    # tecla F
    glow(img, rounded((300, 312, 456, 468), 30), (0, 0, 0), 9, 0.8)
    paint(img, gradient((198, 190, 170), (120, 112, 96), 300, 456), rounded((294, 300, 450, 456), 30))
    paint(img, gradient((255, 252, 240), (214, 206, 186), 310, 430), rounded((310, 310, 434, 430), 20))
    font = ImageFont.truetype('C:/Windows/Fonts/arialbd.ttf', 92 * S)
    ImageDraw.Draw(img).text(px(372, 370), 'F', font=font, fill=(20, 52, 48, 255), anchor='mm')

    out = os.path.join(REPO, 'docs', 'images', 'icon.png')
    os.makedirs(os.path.dirname(out), exist_ok=True)
    img.resize((SIZE, SIZE), Image.LANCZOS).save(out, optimize=True)
    print(out, os.path.getsize(out), 'bytes')


if __name__ == '__main__':
    main()
