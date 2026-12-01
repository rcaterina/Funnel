"""Add the two Azerbaijani schwas without rescaling stroke thickness.

Run once on the upstream source. All existing outlines remain untouched.
"""
from copy import deepcopy
from io import StringIO
from pathlib import Path

from fontTools.misc.bezierTools import splitCubicAtT
from glyphsLib import GSFont, GSGlyph, GSNode, GSPath, GSAnchor
from glyphsLib.writer import Writer

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'sources/FunnelDisplay.glyphs'


def cut_curve(curve, height):
    """Split a monotonic cubic at a horizontal line, preserving its curvature."""
    low, high = 0.0, 1.0
    ascending = curve[-1][1] > curve[0][1]
    for _ in range(60):
        middle = (low + high) / 2
        first, second = splitCubicAtT(*curve, middle)
        if (first[-1][1] < height) == ascending:
            low = middle
        else:
            high = middle
    return splitCubicAtT(*curve, (low + high) / 2)


def path_from_segments(start, segments):
    """Create a closed Glyphs path from line endpoints and cubic segments."""
    path = GSPath()
    path.closed = True
    path.nodes.append(GSNode(start, 'line'))
    for segment in segments:
        if len(segment) == 1:
            path.nodes.append(GSNode(segment[0], 'line'))
        else:
            assert tuple(path.nodes[-1].position) == tuple(segment[0]), 'Discontinuous cubic segment'
            for point in segment[1:3]:
                path.nodes.append(GSNode(point, 'offcurve'))
            path.nodes.append(GSNode(segment[3], 'curve'))
    # The last cubic ends at the initial point; transfer its node type.
    if tuple(path.nodes[-1].position) == tuple(path.nodes[0].position):
        path.nodes[0].type = path.nodes[-1].type
        del path.nodes[-1]
    return path


def capital_layer(font, master):
    """Build a capital schwa from O bowls, E crossbar and G aperture metrics.

    No outline is enlarged: the cap-height curves and their existing stroke
    contrast come directly from O. E supplies the crossbar thickness and G the
    aperture height. Rotation is a rigid transform, so it preserves thickness.
    """
    bowl = font.glyphs['O'].layers[master.id]
    letter_e = font.glyphs['E'].layers[master.id]
    letter_g = font.glyphs['G'].layers[master.id]
    outer = [tuple(node.position) for node in bowl.paths[0].nodes]
    inner = [tuple(node.position) for node in bowl.paths[1].nodes]
    bar_bottom = letter_e.paths[0].nodes[2].position.y
    bar_top = letter_e.paths[0].nodes[3].position.y
    aperture = master.capHeight - letter_g.paths[0].nodes[25].position.y

    # O's outer path starts at the bottom-right control points. Its counter has
    # the opposite winding; reversing those cubic segments retains that winding.
    bottom_right_outer = (outer[11], outer[0], outer[1], outer[2])
    bottom_right_inner = tuple(reversed((inner[8], inner[9], inner[10], inner[11])))
    bottom_left_inner = (inner[11], inner[0], inner[1], inner[2])
    top_left_inner = (inner[2], inner[3], inner[4], inner[5])
    top_right_inner = (inner[5], inner[6], inner[7], inner[8])
    lower_outer, _ = cut_curve(bottom_right_outer, aperture)
    lower_inner, _ = cut_curve(bottom_right_inner, aperture)
    lower_left, _ = cut_curve(bottom_left_inner, bar_bottom)
    _, upper_left = cut_curve(top_left_inner, bar_top)
    upper_right, _ = cut_curve(top_right_inner, bar_top)

    exterior = path_from_segments(lower_outer[-1], [
        (lower_inner[-1],), tuple(reversed(lower_inner)), lower_left,
        ((outer[2][0], bar_bottom),), (outer[2],),
        (outer[2], outer[3], outer[4], outer[5]),
        (outer[5], outer[6], outer[7], outer[8]),
        (outer[8], outer[9], outer[10], outer[11]), lower_outer,
    ])
    counter = path_from_segments(upper_left[0], [upper_left, upper_right, (upper_left[0],)])
    layer = deepcopy(bowl)
    layer.shapes = [exterior, counter]
    layer.anchors = []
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
    source = source.replace('versionMinor = 1;', 'versionMinor = 2;')
    # The existing automatic class is explicitly stored in the Glyphs source.
    source = source.replace('code = "A Aacute ', 'code = "Schwa A Aacute ', 1)
    SOURCE.write_text(source, encoding='utf-8', newline='\n')
    print('Added U+0259 and U+018F to both compatible masters.')


if __name__ == '__main__':
    main()
