"""Gera as faixas de dicas do File Select (mouse) em GER/FRA/JPN a partir da faixa em ingles.
Reaproveita os icones do original (mouse esquerdo, ponto, mouse direito) e redesenha so o texto.
Uso: python make-mouse-hint-strips.py <pasta soh/assets/custom/textures/title_static>"""
import sys, os
from PIL import Image, ImageDraw, ImageFont

d = sys.argv[1]
src = Image.open(os.path.join(d, 'gFileSelControlsMouseENGTex.ia8.png')).convert('RGBA')
W, H = src.size
ICON1, BULLET, ICON2 = (49, 66), (106, 118), (118, 136)  # recortes x (ini, fim) na faixa em ingles
def crop(r): return src.crop((r[0], 0, r[1], H))
LANGS = {
    'GER': ('Best\u00e4tigen', 'Abbrechen', 'C:/Windows/Fonts/arialbd.ttf', 11),
    'FRA': ('Valider', 'Annuler', 'C:/Windows/Fonts/arialbd.ttf', 11),
    'JPN': ('\u6c7a\u5b9a', '\u30ad\u30e3\u30f3\u30bb\u30eb', 'C:/Windows/Fonts/YuGothB.ttc', 11),
}
def text_img(t, font):
    tmp = Image.new('RGBA', (120, H), (0, 0, 0, 0))
    dr = ImageDraw.Draw(tmp)
    dr.fontmode = '1'  # sem antialias: bordas nitidas como o original
    dr.text((2, 1), t, font=font, fill=(255, 255, 255, 255), stroke_width=1, stroke_fill=(0, 0, 0, 255))
    bb = tmp.getbbox()
    return tmp.crop((bb[0], 0, bb[2], H))
for lang, (t1, t2, ff, sz) in LANGS.items():
    font = ImageFont.truetype(ff, sz)
    a, b = text_img(t1, font), text_img(t2, font)
    i1, bl, i2 = crop(ICON1), crop(BULLET), crop(ICON2)
    parts = [i1, a, bl, i2, b]
    gaps = [1, 2, 1, 1]
    total = sum(p.size[0] for p in parts) + sum(gaps)
    out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    x = (W - total) // 2
    for k, p in enumerate(parts):
        out.alpha_composite(p, (x, 0)); x += p.size[0] + (gaps[k] if k < len(gaps) else 0)
    out.save(os.path.join(d, f'gFileSelControlsMouse{lang}Tex.ia8.png'))
    print(lang, total)
