"""Gera os packs OPCIONAIS de icones do mouse em alta resolucao (8x):
  pack/VanillaMouseHD.o2r       faixa do File Select em ingles
  pack/VanillaMouseHD-PtBr.o2r  igual, com "Decidir / Cancelar" e, no titulo, "Clique para iniciar"
                                (para quem usa traducao em portugues)
Use so um dos dois, na pasta mods do jogo. Sem eles ficam os icones embutidos no soh.o2r.
Tudo e desenhado aqui (formas e texto); nenhum recurso do jogo e copiado.
Uso: python make-mouse-hd-pack.py   (requer Pillow; fontes Arial Bold e Yu Gothic do Windows)"""
import json
import os
import struct
import zipfile
from PIL import Image, ImageChops, ImageDraw, ImageFont

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
K = 8    # resolucao final: 8x a original
SS = 4   # superamostragem para bordas suaves
U = K * SS
ARIAL = 'C:/Windows/Fonts/arialbd.ttf'
GOTHIC = 'C:/Windows/Fonts/YuGothB.ttc'
TYPE_I4, TYPE_IA8 = 5, 8


def canvas(w, h):
    """Par (intensidade, alfa) em coordenadas da textura original multiplicadas por U."""
    return Image.new('L', (w * U, h * U), 0), Image.new('L', (w * U, h * U), 0)


def box(x0, y0, x1, y1):
    return [round(x0 * U), round(y0 * U), round(x1 * U) - 1, round(y1 * U) - 1]


def rounded(size, rect, radius):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rounded_rectangle(box(*rect), radius=round(radius * U), fill=255)
    return m


def rectangle(size, rect):
    m = Image.new('L', size, 0)
    ImageDraw.Draw(m).rectangle(box(*rect), fill=255)
    return m


def mouse_icon(layer, ox, oy, right, halo, scale=1.0):
    """Mouse numa celula de 16x16: corpo arredondado, divisorias e o botao usado em destaque."""
    inten, alpha = layer
    size = inten.size

    def r(x0, y0, x1, y1):
        return (ox + x0 * scale, oy + y0 * scale, ox + x1 * scale, oy + y1 * scale)

    outer = rounded(size, r(2.5, 0.9, 13.5, 15.1), 5.2 * scale)
    inner = rounded(size, r(3.5, 1.9, 12.5, 14.1), 4.3 * scale)
    if halo:
        edge = rounded(size, r(1.5, -0.1, 14.5, 16.1), 6.2 * scale)
        inten.paste(14, mask=edge)
        alpha.paste(255, mask=edge)
    inten.paste(26 if halo else 0, mask=inner)
    # botao em destaque, com leve degrade vertical
    side = (8.35, 1.9, 12.5, 7.1) if right else (3.5, 1.9, 7.65, 7.1)
    mask = ImageChops.multiply(inner, rectangle(size, r(*side)))
    grad = Image.new('L', size, 0)
    gd = ImageDraw.Draw(grad)
    top, bottom = (oy + 1.9 * scale) * U, (oy + 7.1 * scale) * U
    for y in range(int(top), int(bottom) + 1):
        t = (y - top) / max(1.0, bottom - top)
        gd.line([(0, y), (size[0], y)], fill=round(255 - 45 * t))
    inten.paste(grad, mask=mask)
    # divisorias
    for rect in ((3.5, 7.1, 12.5, 7.95), (7.65, 1.9, 8.35, 7.1)):
        inten.paste(72, mask=ImageChops.multiply(inner, rectangle(size, r(*rect))))
    ring = ImageChops.subtract(outer, inner)
    inten.paste(120 if halo else 160, mask=ring)
    alpha.paste(255, mask=outer)


def down(layer, w, h):
    return tuple(im.resize((w * K, h * K), Image.LANCZOS) for im in layer)


def glyph(right):
    layer = canvas(16, 16)
    mouse_icon(layer, 0, 0, right, halo=False)
    inten = down(layer, 16, 16)[0]
    return Image.merge('RGBA', (inten, inten, inten, inten))  # textura I: intensidade tambem e o alfa


def a_button():
    layer = canvas(24, 16)
    mouse_icon(layer, 4.5, 0.55, False, halo=True, scale=0.93)
    i, a = down(layer, 24, 16)
    return Image.merge('RGBA', (i, i, i, a))


def text_layer(text, fontfile, units):
    font = ImageFont.truetype(fontfile, round(units * U))
    stroke = round(0.9 * U)
    l, t, r, b = font.getbbox(text, stroke_width=stroke)
    w = r - l
    inten, alpha = Image.new('L', (w, 16 * U), 0), Image.new('L', (w, 16 * U), 0)
    # linha de base comum: centraliza pela altura das maiusculas
    cap_top, cap_bottom = font.getbbox('H' if fontfile == ARIAL else text)[1::2]
    y = round(7.6 * U - (cap_top + cap_bottom) / 2)
    ImageDraw.Draw(alpha).text((-l, y), text, font=font, fill=255, stroke_width=stroke, stroke_fill=255)
    di = ImageDraw.Draw(inten)
    di.text((-l, y), text, font=font, fill=255, stroke_width=stroke, stroke_fill=14)
    di.text((-l, y), text, font=font, fill=255)
    return inten, alpha


def strip(decide, cancel, fontfile=ARIAL):
    W = 224
    parts = []  # (largura em unidades, desenhista(layer, x))

    def icon(right):
        parts.append((13.0, lambda layer, x: mouse_icon(layer, x - 1.5 * 0.88, 0.55, right, True, 0.88)))

    def text(s):
        inten, alpha = text_layer(s, fontfile, 11.2)

        def paint(layer, x):
            layer[0].paste(inten, (round(x * U), 0), alpha)
            layer[1].paste(255, (round(x * U), 0), alpha)
        parts.append((inten.size[0] / U, paint))

    def bullet():
        def paint(layer, x):
            for rect, value in (((x, 5.0, x + 6.0, 11.0), 14), ((x + 0.9, 5.9, x + 5.1, 10.1), 255)):
                m = Image.new('L', layer[0].size, 0)
                ImageDraw.Draw(m).ellipse(box(*rect), fill=255)
                layer[0].paste(value, mask=m)
                layer[1].paste(255, mask=m)
        parts.append((6.0, paint))

    icon(False)
    text(decide)
    bullet()
    icon(True)
    text(cancel)
    gaps = [1.0, 3.0, 3.0, 1.0, 0.0]
    total = sum(w for w, _ in parts) + sum(gaps)
    if total > W:
        raise SystemExit(f'faixa "{decide}/{cancel}" nao cabe: {total:.0f} > {W}')
    layer = canvas(W, 16)
    x = (W - total) / 2
    for (w, paint), gap in zip(parts, gaps):
        paint(layer, x)
        x += w + gap
    i, a = down(layer, W, 16)
    return Image.merge('RGBA', (i, i, i, a))


def resource(header, img, kind, orig_w, orig_h):
    """Recurso de textura versao 1: RGBA32 cru com as escalas em relacao a textura original."""
    orig_line = orig_w // 2 if kind == TYPE_I4 else orig_w  # bytes por linha da original (I4 ou IA8)
    w, h = img.size
    head = bytearray(header)
    struct.pack_into('<I', head, 8, 1)
    data = img.tobytes()
    body = struct.pack('<IIIIffI', kind, w, h, 1, w * 4 / orig_line, h / orig_h, len(data))
    return bytes(head) + body + data


def main():
    base_pack = os.path.join(REPO, 'pack', 'VanillaMouseButtonPrompts.o2r')
    with zipfile.ZipFile(base_pack) as z:
        header = z.read('alt/textures/nes_font_static/gMsgCharMouseLeftTex')[:64]
        port_version = z.read('portVersion')
    common = {
        'alt/textures/nes_font_static/gMsgCharMouseLeftTex': (glyph(False), TYPE_I4, 16, 16),
        'alt/textures/nes_font_static/gMsgCharMouseRightTex': (glyph(True), TYPE_I4, 16, 16),
        'alt/textures/icon_item_static/gABtnSymbolMouseTex': (a_button(), TYPE_IA8, 24, 16),
    }
    strips = {
        'GER': strip('Bestätigen', 'Abbrechen'),
        'FRA': strip('Valider', 'Annuler'),
        'JPN': strip('決定', 'キャンセル', GOTHIC),
    }
    for name, english in (('VanillaMouseHD', ('Decide', 'Cancel')), ('VanillaMouseHD-PtBr', ('Decidir', 'Cancelar'))):
        entries = dict(common)
        for lang, img in dict(strips, ENG=strip(*english)).items():
            entries[f'alt/textures/title_static/gFileSelControlsMouse{lang}Tex'] = (img, TYPE_IA8, 224, 16)
        if name.endswith('-PtBr'):
            # marcador lido pelo jogo: troca "CLICK TO START" por "CLIQUE PARA INICIAR" na tela de titulo
            entries['alt/textures/vanilla_mouse/gTitlePtBrMarker'] = (Image.new('RGBA', (8, 8)), TYPE_IA8, 8, 8)
        out = os.path.join(REPO, 'pack', name + '.o2r')
        with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as z:
            z.writestr('manifest.json', json.dumps({'name': name, 'description': 'Icones do mouse em alta resolucao'}))
            z.writestr('portVersion', port_version)
            for path, (img, kind, ow, oh) in entries.items():
                z.writestr(path, resource(header, img, kind, ow, oh))
        print(out, len(entries), 'texturas', os.path.getsize(out), 'bytes')
        preview = os.environ.get('PREVIEW_DIR')
        if preview:
            sheet = Image.new('RGBA', (1792, 128 * 6), (40, 70, 140, 255))
            y = 0
            x = 0
            for path, (img, *_) in entries.items():
                if img.width < 400:
                    if 'marker' in path.lower():
                        continue
                    sheet.alpha_composite(img, (x, 0))
                    x += img.width + 40
                    continue
                y += 128
                sheet.alpha_composite(img, (0, y))
            sheet.save(os.path.join(preview, name + '.png'))


if __name__ == '__main__':
    main()
