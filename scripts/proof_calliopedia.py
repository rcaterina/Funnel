"""Render large and small proofs from the actual generated TTF files."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'proofs/calliopedia/1.003'
FONTS = ROOT / 'fonts/Funnel_Display/calliopedia/1.003'


def main():
    """Use a fixed canvas so proofs can be compared across future revisions."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    image = Image.new('RGB', (1720, 1230), '#f5f2ed')
    draw = ImageDraw.Draw(image)
    for row, weight in enumerate((700, 800)):
        y = 35 + row * 590
        font_path = str(FONTS / f'funnel-display-calliopedia-1.003-{weight}.ttf')
        small = ImageFont.truetype(font_path, 28)
        medium = ImageFont.truetype(font_path, 63)
        large = ImageFont.truetype(font_path, 128)
        draw.text((45, y), f'Funnel Display Calliopedia / {weight} / 1.003', font=small, fill='#656064')
        draw.text((45, y + 45), 'e ə   E Ə   O Ə   G Ə', font=large, fill='#160b37')
        draw.text((45, y + 225), 'Fikrət Əmirov   ƏMİROV   əəə ƏƏƏ', font=medium, fill='#160b37')
        draw.text((45, y + 325), 'Ofatinți   Antonín Dvořák   Łódź', font=medium, fill='#160b37')
        draw.text((45, y + 440), 'ƏA AƏ VƏ ƏV TƏ ƏT — əa aə və əv tə ət — Fikrət Əmirov', font=small, fill='#160b37')
        draw.line((45, y + 545, 1675, y + 545), fill='#d6d0c9', width=2)
    image.save(OUTPUT / 'schwa-700-800.png')
    # Keep both actual font revisions side by side for the capital review.
    comparison = Image.new('RGB', (1560, 650), '#f5f2ed')
    canvas = ImageDraw.Draw(comparison)
    for row, weight in enumerate((700, 800)):
        for column, version in enumerate(('1.002', '1.003')):
            directory = ROOT / 'fonts/Funnel_Display/calliopedia'
            if version != '1.002':
                directory /= version
            font_path = str(directory / f'funnel-display-calliopedia-{version}-{weight}.ttf')
            label = ImageFont.truetype(font_path, 26)
            sample = ImageFont.truetype(font_path, 110)
            text = ImageFont.truetype(font_path, 54)
            x, y = 35 + column * 780, 25 + row * 315
            canvas.text((x, y), f'{version} / {weight}', font=label, fill='#656064')
            canvas.text((x, y + 35), 'Ə O G ə', font=sample, fill='#160b37')
            canvas.text((x, y + 190), 'Fikrət Əmirov', font=text, fill='#160b37')
    comparison.save(OUTPUT / 'comparison-1.002-1.003.png')


if __name__ == '__main__':
    main()
