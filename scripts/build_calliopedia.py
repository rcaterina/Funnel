"""Build the derivative from editable masters, then create static web fonts."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

from fontTools.ttLib import TTFont
from fontTools.otlLib.builder import buildStatTable
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / 'fonts/Funnel_Display/calliopedia/1.004'


def main():
    """Keep build timestamps fixed so the same tools produce identical files."""
    OUTPUT.mkdir(parents=True, exist_ok=True)
    environment = dict(os.environ, SOURCE_DATE_EPOCH='1796169600')
    variable = OUTPUT / 'FunnelDisplayCalliopedia-Variable.ttf'
    subprocess.run([sys.executable, '-m', 'fontmake', '-g', str(ROOT / 'sources/FunnelDisplay.glyphs'),
                    '-o', 'variable', '--output-path', str(variable)], cwd=ROOT, env=environment, check=True)
    variable_font = TTFont(variable)
    # Include the complete OFL in the font itself, including the copyright.
    variable_font['name'].setName((ROOT / 'OFL.txt').read_text(encoding='utf-8'), 13, 3, 1, 0x409)
    variable_font['name'].setName('https://openfontlicense.org', 14, 3, 1, 0x409)
    # fontmake emits the outlines/fvar; explicit STAT values let the instancer
    # produce correctly named static Bold and ExtraBold fonts.
    buildStatTable(variable_font, [{'tag': 'wght', 'name': 'Weight', 'values': [
        {'value': value, 'name': name} for value, name in
        [(300, 'Light'), (400, 'Regular'), (500, 'Medium'), (600, 'SemiBold'),
         (700, 'Bold'), (800, 'ExtraBold')]]}])
    variable_font.recalcTimestamp = False
    variable_font['head'].created = variable_font['head'].modified = 3879014400
    variable_font.save(variable)
    artifacts = []
    for weight in (700, 800):
        font = instantiateVariableFont(TTFont(variable), {'wght': weight}, inplace=True, updateFontNames=True)
        font.recalcTimestamp = False
        font['head'].created = font['head'].modified = 3879014400
        basename = f'funnel-display-calliopedia-1.004-{weight}'
        for flavor in ('ttf', 'woff2'):
            font.flavor = None if flavor == 'ttf' else flavor
            target = OUTPUT / f'{basename}.{flavor}'
            font.save(target)
            artifacts.append({'file': target.name, 'sha256': hashlib.sha256(target.read_bytes()).hexdigest(),
                              'weight': weight, 'bytes': target.stat().st_size})
    (OUTPUT / 'manifest.json').write_text(json.dumps({
        'family': 'Funnel Display Calliopedia', 'version': '1.004',
        'upstream': 'https://github.com/Dicotype/Funnel',
        'upstream_commit': '5f3a46a76b89b91e47d9c191042c91d73b7479c9',
        'added_codepoints': ['U+018F', 'U+0259'], 'artifacts': artifacts,
    }, indent=2) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
