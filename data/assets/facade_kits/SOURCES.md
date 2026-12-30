# Wave 14 spike 0Q — facade kit sources & provenance (courtesy record)

**Status: courtesy record only. Per Wave 14 plan Decision 8 (approved 2026-12-29), the
app is the owner's personal Blood-language testbed: no commercial or licence gate applies
to these generated elements. No NOTICE line is required; this file records prompt, model,
seed and sha256 so the kit is reproducible and auditable.**

## Generation

- Route: DashScope Model Studio native multimodal endpoint (key read from `~/.hermes/.env`
  inside the process, never printed). Endpoint recorded per row below.
- Model: `qwen-image-3.0-pro`, size 1024×1024, `prompt_extend: false`, one image per element.
- Script: `scripts/gen_elements.py` (chroma-key isolation prompts: flat orthographic elevation,
  even shadowless lighting, `isolated on a completely flat solid pure magenta #FF00FF chroma-key
  background`).
- Terms note (read 2026-12-29, recorded as courtesy): Model Studio service-specific terms
  (https://help.aliyun.com/en/model-studio/bailian-service-notes) restrict trial output to
  model evaluation; the Key in `~/.hermes/.env` was already used for the Wave 13 0M trial
  (token-plan host, `DASHSCOPE_BASE_URL`). Under D8 the app is non-commercial/personal and no
  licence condition is a gate; if the kit later ships in a public 1.5.0 DMG, re-check the
  account tier / add a NOTICE line (plan D17/D22 note).

## Elements (9 generated, raw PNGs in `out/raw/`)

| Element | Model | Seed | Raw sha256 | Bytes | Cell (px) | Role |
|---|---|---|---|---:|---|---|
| `door_panel6` | `qwen-image-3.0-pro` | n/a (not returned) | `9ef66b6b2a52aa442c54adb4091b6086bc41d8cbc378a0394efdd125bf96d66d` | 1055751 | 193×370 @ (0,628) | door |
| `door_glazed` | `qwen-image-3.0-pro` | n/a (not returned) | `aefa08bf6e3e41a577e170bbf7194b87b1991d7a405d9b3014417a6aa1d0285c` | 953276 | 203×378 @ (753,0) | door |
| `door_double` | `qwen-image-3.0-pro` | n/a (not returned) | `35cce5dcdd15cd13929a990c42353d8c6626c4577ddcfb0daec3af65aa23a5f3` | 1386890 | 312×354 @ (0,0) | door |
| `sign_bakery` | `qwen-image-3.0-pro` | n/a (not returned) | `e662f174ce27c72cc4e2bf9d60959333e264a499ec29d680b58937dd266675f5` | 1134088 | 419×207 @ (318,245) | sign |
| `sign_coffee` | `qwen-image-3.0-pro` | n/a (not returned) | `58b209bba3556a666e87f22c94126cbdb032cfc1d948d4ebc7c96515cbc212ca` | 991103 | 413×152 @ (284,458) | sign |
| `sign_books` | `qwen-image-3.0-pro` | n/a (not returned) | `ec7eb1be4676146f2909b68e243e9df79ae8f6eabd74e85089cdb71ae4aec322` | 1188966 | 429×239 @ (318,0) | sign |
| `cornice_ornament` | `qwen-image-3.0-pro` | n/a (not returned) | `128c03440e6404643cf90290a6ad3e34c627bd08c72442f6271351dda4c7eb02` | 1171576 | 430×156 @ (199,628) | cornice_band |
| `shutter_leaf` | `qwen-image-3.0-pro` | n/a (not returned) | `a138a70fa6b937b3d587a0dd53ce9f6dd56dbd29ef19a3bfc6dc3dfb1313db93` | 1422251 | 257×260 @ (743,384) | shutter |
| `awning_fabric` | `qwen-image-3.0-pro` | n/a (not returned) | `700b4ef07161716f9ab3b1c40e42548f67543eabaf342d3acfb0cfb10d4e530f` | 1801128 | 278×262 @ (0,360) | awning |

Endpoint used for every row (route `multimodal`): `https://token-plan.maas.qwencloudapi.com/api/v1/services/aigc/multimodal-generation/generation`. Seed: no `seed` parameter was sent and the
response carried no seed, so the raw images are identified by sha256 only (a re-run is not
seed-identical). Model + prompt + size are the reproducible inputs; the baked atlas sha256s
below pin the exact bytes used.

### Prompts (verbatim)

**`door_panel6`**

> A traditional painted timber six-panel front door leaf, dark forest green oil paint with slight wear at the panel edges, six recessed rectangular panels, a small brass letter plate and round brass knob at mid height, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the door leaf only, no frame, no wall, 1:1

**`door_glazed`**

> A shopfront glazed timber door leaf with a large single glass pane in the upper two thirds and a solid timber kick panel below, deep blue-green paint with subtle weathering, slim brass push plate and lever handle, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the door leaf only, no frame, no wall, 1:1

**`door_double`**

> A pair of double entrance doors, two symmetric timber leaves meeting in the centre, each leaf with two tall raised panels, warm varnished brown oak, a pair of brass pull handles on the meeting stiles, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the two door leaves only, no frame, no wall, 1:1

**`sign_bakery`**

> A flat rectangular shop fascia sign board reading the word BAKERY in large cream serif capital letters, hand-painted lettering with slight brush wear, on a dark bottle-green painted wooden board with a thin cream border line, exact legible spelling B A K E R Y, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the sign board only, 3:1 landscape

**`sign_coffee`**

> A flat rectangular shop fascia sign board reading the word COFFEE in large cream slab-serif capital letters on a black painted board with a thin gold border line, slight enamel wear, exact legible spelling C O F F E E, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the sign board only, 4:1 landscape

**`sign_books`**

> A flat rectangular shop fascia sign board reading the word BOOKS in large black letterpress serif capital letters on a warm cream painted board with a thin black border line, subtle paper grain and edge wear, exact legible spelling B O O K S, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the sign board only, 4:1 landscape

**`cornice_ornament`**

> A horizontal repeating classical stone cornice ornament band: a row of carved acanthus leaf brackets alternating with egg-and-dart ovolo and a dentil course, weathered pale limestone, seamless repeating pattern along the horizontal axis, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the ornament strip only, 4:1 landscape

**`shutter_leaf`**

> A closed galvanised steel roller security shutter, horizontal slat curtain with seven visible slats, grey painted with light grime streaks and a few small dents, steel guide rails on both left and right sides, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the shutter only, 1:1

**`awning_fabric`**

> A shopfront canvas awning fabric panel with vertical stripes of deep burgundy red and cream, fine woven canvas texture with a little sun fading and a scalloped valance edge along the bottom, flat orthographic front elevation view, straight-on and square to the camera, no perspective, no tilt, no cast shadow, no shading gradient, even shadowless flat studio lighting, centred, subject fills about 80 percent of the frame, sharp focus, high detail, realistic material texture, isolated on a completely flat solid pure magenta #FF00FF chroma-key background, the background occupies the entire border of the image, the awning fabric only, 2:1 landscape

## Raw fixtures (committed for v0.10.0; unchanged in v0.11.0)

The nine raw 1024×1024 generations and `gen_records.json` are committed under
`tests/fixtures/kit/raw/` (11,116,863 B total). The scratch spike is prunable;
the repo is the owner. `scripts/gen_kit_atlas.py` re-derives the atlases from
these raws; it verifies every raw sha256 against `gen_records.json` first.

## v0.11.0 sign word boards (generated by the library, not Qwen)

The twelve OSM word cells are drawn by `sign_word_board(word, gstyle,
palette, 1000, 488)` (the library's own 5×7 pixel font; runtime-free,
deterministic) and committed as `tests/fixtures/kit/words/<WORD>.png`
(1000×488 opaque RGBA; `words/manifest.tsv` pins cell/kind/gstyle/palette/
bytes/sha). Cells 3..14 (kinds 9..20):

| Cell | Kind | Word | gstyle | palette | Bytes | sha256 |
|---:|---:|---|---:|---:|---:|---|
| 3 | 9 | BRIDGEHOUSE | 2 condensed | 3 | 6798 | `83ae3031b864c4ae840e32ea5e1468cd828cdf60abda7e274b1f9804bdc7f8f7` |
| 4 | 10 | BANK | 1 drop-shadow | 0 | 8641 | `f36ee3ad7a129a8c4bcbf4d3a16425f123775c8937e03f9d56613c7eb03a1611` |
| 5 | 11 | MONROE | 3 slab | 1 | 7113 | `22b47712dc846d9d7f223c8ff6c1685e45997d13cd3c75ca7967513c05dc7055` |
| 6 | 12 | LASALLE | 0 block | 2 | 6113 | `70aa176154ec18553e318688750c3b1f36a42c25530ad64578afd6b0dc05fbd6` |
| 7 | 13 | WACKER | 3 slab | 3 | 6847 | `fe2a505abd270944111cbf19f2879ee9981dcf5338739b23d4d433c8d6a4d963` |
| 8 | 14 | COLLEGE | 1 drop-shadow | 0 | 6566 | `bda0c97b251e87fc35a5c8082a98b2eadddf64dd3d86acbb43686a5785a32630` |
| 9 | 15 | GOLDEN | 0 block | 1 | 6902 | `51e3dcb0851d9d630b0f71f31df853f104b545a0a906d16d0ab80e3ebc4621ec` |
| 10 | 16 | WELLS | 3 slab | 2 | 6236 | `26bd375476f7143113126848e4310380a56e2f61a248984a344af67c9f52ba7a` |
| 11 | 17 | UNIVERSITY | 2 condensed | 3 | 6795 | `a8bd54c4c9faa35f41e34b96b1c5df69333f5f2e12a3371cb037339092d2d93d` |
| 12 | 18 | MILLENNIUM | 2 condensed | 0 | 6931 | `49a88110766be2ca280efdc6eac65b6830d5e1dc17ddfe914ba2acf20387f1d2` |
| 13 | 19 | EXCHANGE | 2 condensed | 1 | 6409 | `585494feaf3f5cb4ab89f986b7488c28da277eec9abdbaddffe3ed8e2dd1e7d8` |
| 14 | 20 | FRANKLIN | 2 condensed | 2 | 6880 | `d736315e9edc1ef737709551f64c0c5a7e5046ffb30687ee3107a12e28583ef9` |

## Derived assets (v0.11.0 atlas bake; kit maps unchanged from v0.10.0)

| File | Bytes | sha256 |
|---|---:|---|
| `kit_albedo.png` (2048² RGBA) | 4966596 | `27eeae758f518e1dc836ea70a32b7d8367f98eb732a14c0c32c1401fcd64694c` |
| `kit_normal.png` (2048² RGB) | 2870063 | `3b1377de07c23c46bfe1ddcfbe90c5cc7d57118a5b3ea4b1454974ff5fbe239a` |
| `kit_orm.png` (1024² RGB) | 302271 | `831dbf3a6f6181d72e26775a0693ae465203bbf200bab9c37588d5658b035feb` |
| `kit_emissive.png` (1024² RGB, blank) | 3129 | `d69112264db6c2c1b6f6bc930b7d7cf38c27a4fead1b5000259265c5405c66ef` |
| `sign_albedo.png` (2048×4096 RGBA) | 2021567 | `461d9096a3b5021053f7335a4ad615861bf73c7955050621138a12612afb4b5b` |
| `sign_normal.png` (1024×2048 RGB) | 520455 | `e8c7a88edd771ab149c344c8f4252bd48498293d3656d7a3bff899cb49468892` |
| `sign_emissive.png` (1024×2048 RGB) | 621411 | `3e3b3542ee37ebe420e9895309afc1689c1620411bddc5b11046ffe51aa632e5` |
| `kit_atlas.json` | manifest | cells + sign emissive metrics |
| `cells.tsv` | 21 cell rows | kind/name/role/atlas/pixel rect/UV rect/aspect/raw sha |
| `sign_ink.tsv` | 15 cell rows | ink bounds + L/R/T/B margins (contract `SIGN_CELL_INK_MARGIN_PX` 8) |
| `atlas_manifest.tsv` | 7 PNG rows | dims/bytes/sha256 |

The six kit cells are packed at a uniform 0.91 fit scale (largest scale that
fits 2048²; no upscale, no regeneration). The sign atlas is a fixed 2-column ×
8-row grid of 1024×512 cells in a 2048×4096 atlas (cell aspect 2.0, 15 cells
used of 16; cells 0..2 = baked BAKERY / COFFEE / BOOKS with the 0Q raw art
aspect-fitted into the 1000×488 content box, cells 3..14 = the twelve OSM
words at 1000×488). Every cell carries the 12 px keyed border (edge-replicated
RGB under alpha 0, emissive-dark; ink margins 12–74 px, ≥ 8 px on every side;
the three old cells now sit at (0,0)/(1024,0)/(0,512) and keep ≥ 12 px pad).
Sign emissive is a half-res board-face gradient with edge falloff (face p99
146–152 DN, letters 148–191 DN, frame 21–49 DN, max channel ≤ 229); normal is
half-res, derived from the baked cell albedo luma and renormalised. Sign
albedo `sbSize` 2048×4096 RGBA8 = 32 MiB base (normal 6 MiB raw + emissive
6 MiB raw); ORM/emissive/normal copies sit at exactly half coordinates, so one
normalised UV rect addresses every map of an atlas.

## Atlas layout (facade v0.11.0)

- **kit_albedo.png** 2048×2048 RGBA sRGB: 6 cells (door_panel6, door_glazed,
  door_double, cornice_ornament, shutter_leaf, awning_fabric), deterministic
  skyline pack, 4 px gutter with edge-texel bleed.
- **kit_normal.png** 2048×2048 RGB linear: same rects as albedo.
- **kit_orm.png** 1024×1024 RGB linear: half-res, half coordinates.
- **kit_emissive.png** 1024×1024 RGB: blank (signs moved to the sign atlas).
- **sign_albedo.png** 2048×4096 RGBA sRGB: 2 × 8 grid of 1024×512 cells
  (cell i at x = (i % 2)·1024, y = (i // 2)·512; order = `sign_words.txt`:
  BAKERY, COFFEE, BOOKS, BRIDGEHOUSE, BANK, MONROE, LASALLE, WACKER, COLLEGE,
  GOLDEN, WELLS, UNIVERSITY, MILLENNIUM, EXCHANGE, FRANKLIN; slot 15 unused).
- **sign_normal.png** 1024×2048 RGB linear: half-res sign normals.
- **sign_emissive.png** 1024×2048 RGB: half-res board-face gradient.
- Total raw 81.8 MB (kit 35.7 + sign 46.1 MB); decoded RGBA8 base 92.3 MB
  (kit 41.9 + sign 50.3 MB; mips ×4/3 ≈ 123 MB). v0.10.1 was 51.9 / 60.8 MB.

## Calls

- `element_for(style, role, seed)`: `role` ∈ {door, sign, cornice_band,
  shutter, awning}; door → 3 cells, sign → the 3 baked fallback cells, cornice_band /
  shutter / awning single cells.
- `sign_cell_word(cell)` / `sign_cell_kind(cell)` / `sign_cell_rect(cell)` /
  `sign_cell_name(cell)` / `sign_atlas_cells_v11()` address the 15 sign cells
  in cell-index order; `kit_rect(kind)` returns the atlas id, UV rect, pixel
  rect and the exact content aspect (`w/h`, 2.0 for every sign cell);
  `SignFit.LockAspect` uses that ratio.
