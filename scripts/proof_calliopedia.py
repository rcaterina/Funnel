"""Render large and small proofs from the actual generated TTF files."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'proofs/calliopedia'
FONTS = ROOT / 'fonts/Funnel_Display/calliopedia'


def main():
    """Use a fixed canvas so proofs can be compared across future revisions."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    image = Image.new('RGB', (1720, 1230), '#f5f2ed')
    draw = ImageDraw.Draw(image)
    for row, weight in enumerate((700, 800)):
        y = 35 + row * 590
        font_path = str(FONTS / f'funnel-display-calliopedia-1.002-{weight}.ttf')
        small = ImageFont.truetype(font_path, 28)
        medium = ImageFont.truetype(font_path, 63)
        large = ImageFont.truetype(font_path, 128)
        draw.text((45, y), f'Funnel Display Calliopedia / {weight} / 1.002', font=small, fill='#656064')
        draw.text((45, y + 45), 'e ə   E Ə   O Ə   G Ə', font=large, fill='#160b37')
        draw.text((45, y + 225), 'Fikrət Əmirov   ƏMİROV   əəə ƏƏƏ', font=medium, fill='#160b37')
        draw.text((45, y + 325), 'Ofatinți   Antonín Dvořák   Łódź', font=medium, fill='#160b37')
        draw.text((45, y + 440), 'ƏA AƏ VƏ ƏV TƏ ƏT — əa aə və əv tə ət — Fikrət Əmirov', font=small, fill='#160b37')
        draw.line((45, y + 545, 1675, y + 545), fill='#d6d0c9', width=2)
    image.save(OUTPUT / 'schwa-700-800.png')


if __name__ == '__main__':
    main()
