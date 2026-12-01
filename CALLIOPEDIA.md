# Funnel Display Calliopedia 1.004

This derivative adds Azerbaijani **Ə** (U+018F) and **ə** (U+0259) to Funnel
Display's complete existing character set. Upstream commit:
`5f3a46a76b89b91e47d9c191042c91d73b7479c9` (Dicotype/Funnel).
The original SIL OFL 1.1 in `OFL.txt` applies to this derivative as well.
The full notice is also embedded in name ID 13 of the generated fonts.

## Design

- `schwa` is the existing `e` rotated 180 degrees around the advance-width and
  x-height center, without scaling. It uses the round lowercase kerning groups.
- `Schwa` starts from the enlarged lowercase design. Native weight
  interpolation compensates the side and crown against the existing capital
  `O`, separately along x and y. Capital overshoots remain 12 units. The crossbar
  uses 95% of the O side stroke, preserving continuous adjoining curves.
  This reduces the 1.003 bar by 5% while keeping its center and the bowl unchanged.
  Uniform erosion is avoided: it would thin the crossbar more than the bowl.
  This replaces the 1.002 capital assembled from O/E/G metrics after visual review.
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
`fonts/Funnel_Display/calliopedia/1.004/`, with a SHA-256 manifest. Fixed timestamps make
the build reproducible with the recorded tool versions. This fontmake build has
no TrueType autohinting; the delivered fonts are intended for display headings.

Checks cover preservation of upstream Unicode coverage and advances (at most one
font unit of interpolation rounding), no missing glyphs during HarfBuzz shaping,
identical TTF/WOFF2 shaping, rigid lowercase rotation and all six named weights.
An optional `--titles path/to/private-audit.json` checks a local catalog audit;
private data is never copied into this repository. That check substitutes the
correct Romanian comma-below character for the known legacy spelling.

`proofs/calliopedia/1.004/schwa-700-800.png` shows both weights at display and smaller
sizes, with control letters and kerning pairs. The adjacent comparison proof shows the previous and revised capital side by side.

## Integration

The Calliopedia application vendors only the two WOFF2 files, the OFL and a
provenance manifest pinning the exact fork commit. Its local checkout of this
repository, build dependencies and audit data are excluded from the application's
Git index. The website build does not compile fonts or require this checkout.
