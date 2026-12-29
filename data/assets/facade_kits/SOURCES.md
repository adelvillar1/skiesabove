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

## Derived assets (this spike)

| File | Bytes | sha256 |
|---|---:|---|
| `out/atlas/kit_albedo.png` | 1169204 | `c5843fa9e289df6850ff08b997d15e23ebc0b22dceb2a874ebfdf61c892a9903` |
| `out/atlas/kit_normal.png` | 980566 | `ed21ae49d7a427cee2a56dd0cf64f0ed9cf1f1e30f52a77f7cc8be591a8c64dd` |
| `out/atlas/kit_orm.png` | 65018 | `80c8b131fc2ba800f2f0812e1faa763f3504bc714e1546592e207c6b056ed576` |
| `out/atlas/kit_emissive.png` | 91872 | `f66bd44bdf877178e28f1052d1a3c962459ef82a03701f34916a53661f7e779a` |
| `out/atlas/kit_atlas.json` | 12833 | `4a2d5f281a6e0a8544f95d98af385f5e183c7996b5e8bc0a3ab1d41adfd5c466` |

Atlas manifest (`out/atlas/kit_atlas.json`) carries per-cell UV rects, roles, raw sha256 and
normalisation metrics; `out/elements/metrics.json` carries the per-element numbers.

## Atlas layout (proposal for facade v0.9.0)

- **kit_albedo.png** 1024×1024 RGBA sRGB (4.0 MiB base): 9 cells, MaxRects packed, 6 px gutter,
  RGB bleed under transparent pixels (no key colour in mips).
- **kit_normal.png** 1024×1024 RGB linear (3.0 MiB): same cell rects as albedo.
- **kit_orm.png** 512×512 RGB linear (0.75 MiB): ORM at half res (R AO 255, G roughness, B metallic 0).
- **kit_emissive.png** 512×512 RGB sRGB (0.75 MiB): warm lightbox mask for sign cells only.
- Total raw 8.5 MiB (gate ≤ 12 MiB); PNG on disk: 2.31 MB.
- GPU upload as decoded today (RGBA8 + mips): albedo 4 + normal 4 + ORM 1 + emissive 1 = 10.0 MiB
  base, ×4/3 = 13.3 MiB with mips. **Recommendation for v0.9.0:** pack ORM RGB + emissive in
  alpha into one 512×512 RGBA `kit_aux` (2 MiB) → 10.0 MiB base / 13.3 → 12.0 MiB with mips, or
  drop the normal atlas to 512² if the memory ledger needs it (≈ 11 MiB with mips).

## Calls

- `element_for(style, role, seed)` (proposed): `role` ∈ {door, sign, cornice_band, shutter, awning};
  door → 3 cells (panel6 / glazed / double), sign → 3 cells (bakery / coffee / books), cornice_band,
  shutter, awning single cells; `style` picks the sub-cell by a fixed table, `seed` rotates.
- `kit_cell(role, variant)` returns the UV rect + sha256 + source record (provenance carried in code).
- Sign cells carry the emissive mask; facade storefront lightbox uses it instead of the
  procedural pseudo-lettering when `SKY_KIT=on`.

