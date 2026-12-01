"""Check cmap coverage, shaping and the geometry used to construct the schwas."""
import argparse
from io import BytesIO
import json
from pathlib import Path

from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from glyphsLib import GSFont
import uharfbuzz as hb

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'fonts/Funnel_Display/calliopedia/1.004'
SAMPLES = ['Fikrət Əmirov', 'ƏMİROV', 'Ofatinți', 'Antonín Dvořák', 'Leoš Janáček',
           'Witold Lutosławski', 'Łódź', 'Māori', 'ƏA AƏ VƏ ƏV TƏ ƏT', 'əa aə və əv tə ət']


def shape(font, text):
    """Decompress WOFF2 before shaping; ensure every character maps to a glyph."""
    font.flavor = None
    output = BytesIO()
    font.save(output)
    face = hb.Face(output.getvalue())
    shaping_font = hb.Font(face)
    buffer = hb.Buffer()
    buffer.add_str(text)
    buffer.guess_segment_properties()
    hb.shape(shaping_font, buffer)
    assert all(item.codepoint != 0 for item in buffer.glyph_infos), repr(text)
    return [(item.codepoint, pos.x_advance, pos.x_offset, pos.y_offset)
            for item, pos in zip(buffer.glyph_infos, buffer.glyph_positions)]


def main():
    """Optionally check private catalog titles without adding them to this repo."""
    parser = argparse.ArgumentParser()
    parser.add_argument('--titles', type=Path)
    arguments = parser.parse_args()
    samples = list(SAMPLES)
    if arguments.titles:
        catalog = json.loads(arguments.titles.read_text(encoding='utf-8'))
        samples += [item['valor'].replace('ţ', 'ț') for item in catalog['problemas'] if item['tipo'] == 'principal']
    source = GSFont(ROOT / 'sources/FunnelDisplay.glyphs')
    for master in source.masters:
        e = source.glyphs['e'].layers[master.id]
        schwa = source.glyphs['schwa'].layers[master.id]
        capital = source.glyphs['Schwa'].layers[master.id]
        assert schwa.width == e.width
        assert capital.width == source.glyphs['O'].layers[master.id].width
        for original, rotated in zip(e.paths, schwa.paths):
            for old, new in zip(original.nodes, rotated.nodes):
                assert old.position.x + new.position.x == e.width
                assert old.position.y + new.position.y == master.xHeight
        # Regression for the first capital design: its E-derived bar looked too
        # light. The bar stays slightly lighter than the capital O side stroke.
        bowl = source.glyphs['O'].layers[master.id]
        target_stem = bowl.paths[1].nodes[2].position.x - bowl.paths[0].nodes[8].position.x
        bar = abs(capital.paths[0].nodes[9].position.y - capital.paths[1].nodes[5].position.y)
        side = abs(capital.paths[0].nodes[9].position.x - capital.paths[0].nodes[17].position.x)
        assert abs(bar - target_stem * 0.95) <= 1, 'Capital crossbar is too light'
        assert abs(side - target_stem) <= 1, 'Capital side stroke changed weight'
        # Both masters must have the same topology for interpolation.
        reference = source.glyphs['Schwa'].layers[source.masters[0].id]
        assert [len(path.nodes) for path in capital.paths] == [len(path.nodes) for path in reference.paths]
    for weight, upstream_style in [(700, 'Bold'), (800, 'ExtraBold')]:
        upstream = TTFont(ROOT / f'fonts/Funnel_Display/ttf/FunnelDisplay-{upstream_style}.ttf')
        ttf = TTFont(OUTPUT / f'funnel-display-calliopedia-1.004-{weight}.ttf')
        web = TTFont(OUTPUT / f'funnel-display-calliopedia-1.004-{weight}.woff2')
        cmap = ttf.getBestCmap()
        assert set(upstream.getBestCmap()) <= set(cmap), 'Upstream coverage lost'
        assert {0x018F, 0x0259, 0x021B, 0x021A} <= set(cmap)
        assert ttf['OS/2'].usWeightClass == weight
        assert ttf['name'].getDebugName(13).startswith('Copyright 2025')
        assert 'SIL OPEN FONT LICENSE' in ttf['name'].getDebugName(13)
        for text in samples:
            assert shape(ttf, text) == shape(web, text), 'WOFF2 changed shaping'
        for codepoint in upstream.getBestCmap():
            before = upstream['hmtx'][upstream.getBestCmap()[codepoint]][0]
            after = ttf['hmtx'][cmap[codepoint]][0]
            assert abs(before - after) <= 1, f'Advance changed: U+{codepoint:04X}'
        print(f'{weight}: {len(cmap)} Unicode points; {len(samples)} titles/pairs shaped without .notdef.')
    variable = TTFont(OUTPUT / 'FunnelDisplayCalliopedia-Variable.ttf')
    for weight in (300, 400, 500, 600, 700, 800):
        instance = instantiateVariableFont(variable, {'wght': weight}, inplace=False)
        shape(instance, 'Fikrət Əmirov')
    print('Compatible masters, rigid lowercase rotation, upstream advances and all six weights: OK.')


if __name__ == '__main__':
    main()
