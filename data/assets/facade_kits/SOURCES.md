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

## Raw fixtures (committed for v0.10.0)

The nine raw 1024×1024 generations and `gen_records.json` are committed under
`tests/fixtures/kit/raw/` (11,116,863 B total). The scratch spike is prunable;
the repo is the owner. `scripts/gen_kit_atlas.py` re-derives the atlases from
these raws; it verifies every raw sha256 against `gen_records.json` first.

## Derived assets (v0.10.0 atlas bake)

| File | Bytes | sha256 |
|---|---:|---|
| `kit_albedo.png` (2048² RGBA) | 4966596 | `27eeae758f518e1dc836ea70a32b7d8367f98eb732a14c0c32c1401fcd64694c` |
| `kit_normal.png` (2048² RGB) | 2870063 | `3b1377de07c23c46bfe1ddcfbe90c5cc7d57118a5b3ea4b1454974ff5fbe239a` |
| `kit_orm.png` (1024² RGB) | 302271 | `831dbf3a6f6181d72e26775a0693ae465203bbf200bab9c37588d5658b035feb` |
| `kit_emissive.png` (1024² RGB, blank) | 3129 | `d69112264db6c2c1b6f6bc930b7d7cf38c27a4fead1b5000259265c5405c66ef` |
| `sign_albedo.png` (2048×1024 RGBA) | 1883508 | `62c242159c0d99f92bafb39e0135509e92d03077aa737a05d2344b115e4af844` |
| `sign_normal.png` (1024×512 RGB) | 376978 | `986d7e4bbd9b0f6737a5cf0c4f30355f7f236edca19cabe24fbf773fd9e1c30f` |
| `sign_emissive.png` (2048×1024 RGB) | 268373 | `a96e460fed013c40c83553249b90d4871118ba5fe3d6bca4ca58e1a2f29e17f7` |
| `kit_atlas.json` | manifest | cells + sign emissive metrics |
| `cells.tsv` | 9 cell rows | kind/name/role/atlas/pixel rect/UV rect/aspect/raw sha |
| `atlas_manifest.tsv` | 7 PNG rows | dims/bytes/sha256 |

The six kit cells are packed at a uniform 0.91 fit scale (largest scale that
fits 2048²; no upscale, no regeneration); the three sign cells at native
isolated resolution. ORM/emissive/normal copies sit at exactly half
coordinates, so one normalised UV rect addresses every map of an atlas. Sign
emissive is a board-face gradient with edge falloff (face p99 150–152 DN,
letters 188–190 DN, frame 63 DN).

## Atlas layout (facade v0.10.0)

- **kit_albedo.png** 2048×2048 RGBA sRGB: 6 cells (door_panel6, door_glazed,
  door_double, cornice_ornament, shutter_leaf, awning_fabric), deterministic
  skyline pack, 4 px gutter with edge-texel bleed.
- **kit_normal.png** 2048×2048 RGB linear: same rects as albedo.
- **kit_orm.png** 1024×1024 RGB linear: half-res, half coordinates.
- **kit_emissive.png** 1024×1024 RGB: blank (signs moved to the sign atlas).
- **sign_albedo.png** 2048×1024 RGBA sRGB: sign_bakery, sign_coffee,
  sign_books at native isolated resolution.
- **sign_normal.png** 1024×512 RGB linear: half-res sign normals.
- **sign_emissive.png** 2048×1024 RGB: board-face gradient with edge falloff.
- Total raw 51.9 MB; decoded RGBA8 base 60.8 MB (mips ×4/3 ≈ 81 MB).

## Calls

- `element_for(style, role, seed)`: `role` ∈ {door, sign, cornice_band,
  shutter, awning}; door → 3 cells, sign → 3 sign-atlas cells, cornice_band /
  shutter / awning single cells.
- `kit_rect(kind)` returns the atlas id, UV rect, pixel rect and the exact
  content aspect (`w/h`); `SignFit.LockAspect` uses that ratio.
