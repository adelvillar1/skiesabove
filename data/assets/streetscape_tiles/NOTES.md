# Baked streetscape atlas (`streetscape` v0.1.0)

Generated from the canonical `plasma/streetscape` v0.1.0 (`88267f1`)
`streetscape.atlas_png()` pixel generator — do not hand-edit.

```sh
cd plasma/streetscape && blood run --release streetscape.main
cp tests/fixtures/atlas_streetscape.png ../../data/assets/streetscape_tiles/atlas_streetscape.png
```

One PNG: `atlas_streetscape.png` — 1024² RGBA8 sRGB display-referred albedo,
4 × 4 tiles of 256 px (4,194,304 B raw / 1,143,833 B PNG), sha256
`c5dce970318206ca34802682d5fd102bcf064e87fcab80362be61db5199b2f04`.
16 slots (lamp paint, steel, concrete, wood, hedge, fence, glass, tire, car
body, lens, sign green, sign white, signal face, hydrant red, road paint,
pavers). The runtime decodes it lazily with `imaging.decode_any` and uploads it
once via `texture_mip(..., srgb = true, wrap = true)` (mip chain + Aniso8).
The tile bytes equal `streetscape.atlas_rgba()` losslessly.
