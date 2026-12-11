"""Builds Arenabol race portraits from the shared race/origin art.

For each race: <race>_card.webp (full figure, 320px tall) and <race>_face.webp (160px square head crop).
`region` picks one figure out of group art (fractions of the source image: x0, y0, x1, y1).
`face` optionally overrides the auto head crop (fractions of the source image: cx, cy, size-as-fraction-of-width).
Every race in the game has art.
Run from the repo root:  python tools/build_arenabol_portraits.py
"""
import os
from PIL import Image

RACES = 'src/assets/images/races/'
FEATS = 'src/assets/images/originfeats/'
OUT = 'src/assets/images/arenabol/'

ART = {
    'Human':               dict(src=FEATS + 'pottytrained1.jpg', region=(0.28, 0.12, 0.74, 0.98), face=(0.50, 0.26, 0.16)),
    'Kittenfolk':          dict(src=RACES + 'kittenlings.png', region=(0.36, 0.0, 0.62, 1.0)),
    'Pupperling':          dict(src=RACES + 'pupperlings.png', region=(0.0, 0.0, 0.27, 1.0)),
    'Pupperlings':         dict(src=RACES + 'pupperlings.png', region=(0.665, 0.0, 0.83, 1.0)),
    'Bunbunkin':           dict(src=RACES + 'bunbunkin.png', region=(0.42, 0.0, 0.78, 0.62)),
    'Skunkiddo':           dict(src=RACES + 'skunkiddo.png'),
    'Darkling':            dict(src=RACES + 'ossuite.png'),
    'Cowbuddies':          dict(src=RACES + 'dairyfriend1.png'),
    'Seimei':              dict(src=RACES + 'seimei.png', region=(0.45, 0.0, 1.0, 1.0)),
    'Scampersaurian':      dict(src=RACES + 'scampersaurians.png', region=(0.04, 0.05, 0.165, 1.0)),
    'Diaparachnid':        dict(src=RACES + 'diaparachnids.png', region=(0.55, 0.0, 1.0, 0.75)),
    'Ghost':               dict(src=RACES + 'ghost.png', region=(0.0, 0.25, 0.55, 1.0)),
    'Morphian_Changeling': dict(src=RACES + 'morphian.png'),
    'Possumfolk':          dict(src=RACES + 'possumfolk.png'),
    'Living_Doll':         dict(src=RACES + 'guardiandoll.png'),
    'Crinkleheart':        dict(src=RACES + 'crinklehearts.png', region=(0.48, 0.0, 1.0, 1.0)),
    'Carcharodonian':      dict(src=RACES + 'carcharodonians.png', region=(0.0, 0.2, 0.29, 1.0)),
    'Pampire':             dict(src=RACES + 'pampires.png', region=(0.06, 0.0, 0.285, 1.0)),
    'Waddlehooves':        dict(src=RACES + 'waddlehooves.png', region=(0.02, 0.0, 0.335, 1.0)),
    'Elf':                 dict(src=FEATS + 'clockwise1.webp', region=(0.30, 0.08, 0.86, 1.0), face=(0.555, 0.235, 0.2)),
    'Dwarf':               dict(src=FEATS + 'kitchenbrewer1.webp', region=(0.15, 0.05, 0.85, 1.0), face=(0.47, 0.27, 0.19)),
    'Halfling':            dict(src=FEATS + 'foreversmall1.jpg', region=(0.28, 0.12, 0.74, 0.98), face=(0.50, 0.28, 0.16)),
    'Foxfolk':             dict(src=RACES + 'foxfolk.png'),
    'Demi_Gorgon':         dict(src=RACES + 'medusii.png'),
    'Semi_Gorgon':         dict(src=RACES + 'totan.png'),
    'Gemini_Celestian':    dict(src=RACES + 'geminicelestian.png', region=(0.0, 0.0, 0.5, 1.0)),
    'Celestian_Archist':   dict(src=RACES + 'archist.png'),
    'Tanukijin':           dict(src=RACES + 'tanukijin.webp'),
}


def figure(im, region):
    w, h = im.size
    if region:
        box = (int(region[0] * w), int(region[1] * h), int(region[2] * w), int(region[3] * h))
    else:
        box = (0, 0, w, h)
    crop = im.crop(box)
    if im.mode == 'RGBA':
        a = crop.split()[3].point(lambda v: 255 if v > 40 else 0)
        bb = a.getbbox()
        if bb:
            crop = crop.crop(bb)
            box = (box[0] + bb[0], box[1] + bb[1], box[0] + bb[2], box[1] + bb[3])
    return crop, box


def auto_face(im, box):
    """Head ≈ top ~40% of a chibi figure; centre it on the opaque pixels of that band."""
    x0, y0, x1, y1 = box
    fh = y1 - y0
    band = im.crop((x0, y0, x1, y0 + int(fh * 0.3)))
    cx = (x0 + x1) / 2
    if band.mode == 'RGBA':
        bb = band.split()[3].point(lambda v: 255 if v > 40 else 0).getbbox()
        if bb:
            cx = x0 + (bb[0] + bb[2]) / 2
    side = min(int(fh * 0.42), x1 - x0 + int(fh * 0.1))
    top = y0 - int(fh * 0.02)
    return (int(cx - side / 2), top, int(cx + side / 2), top + side)


def main():
    os.makedirs(OUT, exist_ok=True)
    for race, cfg in ART.items():
        im = Image.open(cfg['src'])
        im = im.convert('RGBA')
        fig, box = figure(im, cfg.get('region'))
        card = fig.copy()
        card.thumbnail((320, 320), Image.LANCZOS)
        card.save(OUT + race + '_card.webp', quality=86, method=6)
        if cfg.get('face'):
            fx, fy, fs = cfg['face']
            s = fs * im.width
            fbox = (int(fx * im.width - s / 2), int(fy * im.height - s / 2), int(fx * im.width + s / 2), int(fy * im.height + s / 2))
        else:
            fbox = auto_face(im, box)
        face = Image.new('RGBA', (fbox[2] - fbox[0], fbox[3] - fbox[1]), (0, 0, 0, 0))
        face.paste(im.crop((max(0, fbox[0]), max(0, fbox[1]), fbox[2], fbox[3])), (max(0, -fbox[0]), max(0, -fbox[1])))
        face = face.resize((160, 160), Image.LANCZOS)
        face.save(OUT + race + '_face.webp', quality=86, method=6)
        print(race, 'card', card.size, 'face from', fbox)


if __name__ == '__main__':
    main()
