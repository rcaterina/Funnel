"""Add Azerbaijani schwas with optically compensated capital strokes.

Run once on the upstream source. All existing outlines remain untouched.
"""
from copy import deepcopy
from io import StringIO
from pathlib import Path

from glyphsLib import GSFont, GSGlyph, GSAnchor
from glyphsLib.writer import Writer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'sources/FunnelDisplay.glyphs'


def capital_layer(font, master):
    """Enlarge the rotated lowercase with optical compensation against capital O.

    Native weight interpolation keeps all curves compatible. Horizontal and
    vertical compensation use O's side and crown thickness respectively, rather
    than subtracting a fixed stroke amount that would weaken the crossbar.
    The crossbar uses 95% of O's side stroke for a slightly lighter horizontal.
    """
    light = font.glyphs['e'].layers[font.masters[0].id]
    heavy = font.glyphs['e'].layers[font.masters[1].id]
    current = font.glyphs['e'].layers[master.id]
    bowl = font.glyphs['O'].layers[master.id]
    scale_x = bowl.width / current.width
    scale_y = master.capHeight / master.xHeight
    stem = bowl.paths[1].nodes[2].position.x - bowl.paths[0].nodes[8].position.x
    crown_y = bowl.paths[1].nodes[5].position.y
    light_stem = light.paths[0].nodes[9].position.x - light.paths[0].nodes[17].position.x
    heavy_stem = heavy.paths[0].nodes[9].position.x - heavy.paths[0].nodes[17].position.x
    weight_x = (stem / scale_x - light_stem) / (heavy_stem - light_stem)
    light_crown = light.paths[1].nodes[2].position.y
    heavy_crown = heavy.paths[1].nodes[2].position.y
    weight_y = (crown_y / scale_y - light_crown) / (heavy_crown - light_crown)
    layer = deepcopy(current)
    layer.width = bowl.width
    layer.anchors = []
    for path, low_path, high_path in zip(layer.paths, light.paths, heavy.paths):
        for node, low, high in zip(path.nodes, low_path.nodes, high_path.nodes):
            x = (low.position.x + weight_x * (high.position.x - low.position.x)) * scale_x
            y = (low.position.y + weight_y * (high.position.y - low.position.y)) * scale_y
            # Capital and lowercase overshoots are both 12 units in this family.
            # Retain the capital overshoot instead of enlarging it with the body.
            if low.position.y == high.position.y == -12:
                y = -12
            elif low.position.y == high.position.y == 612:
                y = master.capHeight + 12
            node.position = (x, y)
    outer, counter = layer.paths
    bar_bottom = outer.nodes[9].position.y
    bar_top = counter.nodes[5].position.y
    center = (bar_top + bar_bottom) / 2
    bar_thickness = stem * 0.95
    bottom_shift = center - bar_thickness / 2 - bar_bottom
    top_shift = center + bar_thickness / 2 - bar_top
    # Keep the bar and both adjoining counter curves continuous while thickening
    # the bar; its original enlarged width would otherwise look too light.
    for index in (9, 10, 11):
        outer.nodes[index].position.y += bottom_shift
    outer.nodes[8].position.y += bottom_shift / 2
    for index in (5, 6):
        counter.nodes[index].position.y += top_shift
    for index in (0, 4):
        counter.nodes[index].position.y += top_shift / 2
    for path in layer.paths:
        for node in path.nodes:
            node.position = (round(layer.width - node.position.x),
                             round(master.capHeight - node.position.y))
    layer.anchors.append(GSAnchor('top', (layer.width / 2, master.capHeight)))
    layer.anchors.append(GSAnchor('bottom', (layer.width / 2, 0)))
    return layer


def glyph_text(glyph):
    """Serialize only the added glyph, leaving upstream formatting intact."""
    output = StringIO()
    Writer(output, format_version=3).write(glyph)
    return output.getvalue().rstrip()


def main():
    """Extend the editable masters and label this as the Calliopedia derivative."""
    font = GSFont(SOURCE)
    if font.glyphs['schwa'] or font.glyphs['Schwa']:
        raise SystemExit('Schwas already present; refusing to duplicate them.')
    lowercase = GSGlyph('schwa')
    lowercase.unicode = '0259'
    lowercase.category = 'Letter'
    lowercase.subCategory = 'Lowercase'
    # Rotation exchanges the sides. Use conservative round-letter kerning.
    lowercase.leftKerningGroup = font.glyphs['o'].leftKerningGroup
    lowercase.rightKerningGroup = font.glyphs['o'].rightKerningGroup
    uppercase = GSGlyph('Schwa')
    uppercase.unicode = '018F'
    uppercase.category = 'Letter'
    uppercase.subCategory = 'Uppercase'
    uppercase.leftKerningGroup = 'C'
    uppercase.rightKerningGroup = 'D'
    for master in font.masters:
        layer = deepcopy(font.glyphs['e'].layers[master.id])
        layer.anchors = []
        for path in layer.paths:
            for node in path.nodes:
                node.position = (layer.width - node.position.x, master.xHeight - node.position.y)
        layer.anchors.append(GSAnchor('top', (layer.width / 2, master.xHeight)))
        layer.anchors.append(GSAnchor('bottom', (layer.width / 2, 0)))
        lowercase.layers.append(layer)
        uppercase.layers.append(capital_layer(font, master))
    # Attach the glyphs before serialization so layer/master references resolve.
    font.glyphs.append(lowercase)
    font.glyphs.append(uppercase)
    source = SOURCE.read_text(encoding='utf-8')
    boundary = '\n);\ninstances = ('
    assert source.count(boundary) == 1
    source = source.replace(boundary, ',\n' + glyph_text(lowercase) + ',\n' + glyph_text(uppercase) + boundary)
    source = source.replace('familyName = "Funnel Display";', 'familyName = "Funnel Display Calliopedia";')
    source = source.replace('versionMinor = 1;', 'versionMinor = 4;')
    # The existing automatic class is explicitly stored in the Glyphs source.
    source = source.replace('code = "A Aacute ', 'code = "Schwa A Aacute ', 1)
    SOURCE.write_text(source, encoding='utf-8', newline='\n')
    print('Added U+0259 and U+018F to both compatible masters.')


if __name__ == '__main__':
    main()
