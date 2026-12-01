# Funnel Display Calliopedia 1.002

This derivative adds Azerbaijani **Ə** (U+018F) and **ə** (U+0259) to Funnel
Display's complete existing character set. Upstream commit:
`5f3a46a76b89b91e47d9c191042c91d73b7479c9` (Dicotype/Funnel).
The original SIL OFL 1.1 in `OFL.txt` applies to this derivative as well.
The full notice is also embedded in name ID 13 of the generated fonts.

## Design

- `schwa` is the existing `e` rotated 180 degrees around the advance-width and
  x-height center, without scaling. It uses the round lowercase kerning groups.
- `Schwa` is constructed at cap height from the unscaled `O` bowl curves, the `E`
  crossbar thickness and the mirrored `G` aperture height. Cubic curves are split
  at the required heights. Rotating that construction gives the capital schwa
  without increasing stroke thickness. It uses the capital `O` kerning groups.
- Both compatible masters contain the new outlines and top/bottom anchors.
  Existing glyph outlines and kerning pairs are unchanged.
- Romanian **ț** (U+021B) and **Ț** (U+021A) already exist upstream. The legacy
  cedilla form **ţ** (U+0163) is deliberately not added to remedy a spelling error.

`scripts/extend_display.py` records the one-time source modification. The edited
Glyphs file is committed and ready for further editing; do not rerun the extension
script on the already extended source.

## Build and check

Use Python 3.14 and an isolated environment:

```sh
python -m pip install -r requirements-calliopedia.txt
python scripts/build_calliopedia.py
python scripts/check_calliopedia.py
python scripts/proof_calliopedia.py
```

The build produces a variable TTF and static 700/800 TTF and WOFF2 files in
`fonts/Funnel_Display/calliopedia/`, with a SHA-256 manifest. Fixed timestamps make
the build reproducible with the recorded tool versions. This fontmake build has
no TrueType autohinting; the delivered fonts are intended for display headings.

Checks cover preservation of upstream Unicode coverage and advances (at most one
font unit of interpolation rounding), no missing glyphs during HarfBuzz shaping,
identical TTF/WOFF2 shaping, rigid lowercase rotation and all six named weights.
An optional `--titles path/to/private-audit.json` checks a local catalog audit;
private data is never copied into this repository. That check substitutes the
correct Romanian comma-below character for the known legacy spelling.

`proofs/calliopedia/schwa-700-800.png` shows both weights at display and smaller
sizes, with control letters and kerning pairs. It is a visual review aid, not a
claim of professional typographic certification.

## Integration

The Calliopedia application vendors only the two WOFF2 files, the OFL and a
provenance manifest pinning the exact fork commit. Its local checkout of this
repository, build dependencies and audit data are excluded from the application's
Git index. The website build does not compile fonts or require this checkout.
