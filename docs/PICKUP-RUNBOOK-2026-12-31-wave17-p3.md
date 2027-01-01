# Pickup runbook — Skies Above Wave 17 (cities), P3 in progress (2026-12-31)

> **CLOSED 2026-12-31 — Wave 17 P3 is complete (app 1.9.0).** This file is kept as the
> session's pickup record; the body below describes the pre-T3.7 state and is superseded by
> the plan record (`~/.hermes/plans/2026-12-31_0948-wave17-cities-roadmap.md`, entries after
> "T3.6 DONE") and `packaging/NOTES.md` § "Release artifact — 1.9.0".
>
> Final state: T3.7 water renderer (`ebd64a6`, `55cf7d5`, `b203931`), T3.8 phase24 QA +
> captures (`3e9c359`), T3.9 closeout 1.9.0 (`cd97e33`, `e08f6e4`), lake-polygon bake fix
> after the owner's phase24 review (`7aa2803`, `bd143d9`). App **1.9.0**; DMG
> `dist/SkiesAbove-1.9.0.dmg` **148,015,750 B** sha256
> `98abccd60ec5d759241718e799c4456aee36f0b0f85d5b351c803f823ef73bca` (mounted plist 1.9.0,
> codesign ok; `chicago_lake` bundled as the 5th site); tests **398/398**; selftest 98/98 ×2;
> matrix 6/6; captures manifest **180 rows** (`water` tag, phase24 day/dusk/night + wateroff).
> Open KIs: W17-1, W17-2, W17-3, W17-4, W17-6, W17-7, W17-8, W17-10, W17-11, W17-12, W17-14
> (W17-5, W17-9, W17-13, W17-15 resolved).
>
> **P4 (hero buildings) also closed 2026-12-31 — app 1.10.0**: `landmark` v0.2.0 + `facade`
> v0.13.0 (`ROOF_DOME`/`ROOF_ONION`, `HeroExtras`, `BespokePart`), `data/landmarks/<site>/heroes.json`
> (chicago 33 heroes), `SKY_HEROES` default on, phase25 hero captures, manifest 183 rows / 57
> vocab, tests 408/408, DMG `dist/SkiesAbove-1.10.0.dmg` 148,044,306 B sha256
> `872d4b04073965873a08a50097cb9ad20b2c74fd040184d9a7e36ed1dd05c04a` (bundles `data/landmarks`,
> KI-W17-15 resolved).
>
> **P5 (cars, boats, snow) also closed 2026-12-31 — app 1.11.0**: `traffic` v0.1.0 + `weather`
> v0.3.0 (`snow.blood`) + `gpu3d` v0.37.0 (`streak_ribbon`, box/car instance helpers),
> `SKY_CARS`/`SKY_BOATS`/`SKY_SNOW` default off, phase26 captures (`traffic`/`boats`/`snow` tags),
> manifest 187 rows / 60 vocab, tests 419/419, bench p95 gate FAIL on the snow cloud (KI-W17-21,
> NOT QUALIFIED), DMG `dist/SkiesAbove-1.11.0.dmg` 148,065,744 B sha256
> `02e39225c0cd4ff164a695bbbcd664692b5dc8971ab7afd5c05c9801202304f7` (ships the snow fixture).
> Open KIs W17-1, 2, 3, 4, 6, 7, 8, 10, 11, 12, 14, 16, 17, 18, 19, 20, 21, 22, 23, 24.
>
> **P6 + KI burndown closed — Wave 17 complete — app 1.12.0**: P6 decisions recorded (EUBUCCO +
> PMTiles deferred; shade/AO + markings not adopted), city-3d MIT in NOTICE, burndown closed
> W17-4, 7, 8, 9, 10, 13, 14, 15, 16, 17, 19, 22, 23, 24, 25, 27, 28 (18 resolved / 5 accepted /
> 7 open of 30: W17-1, 2, 3, 21, 26, 29, 30), `water` v0.3.0 + `weather` v0.3.1 pinned, 428/428
> tests, 187 rows, DMG `dist/SkiesAbove-1.12.0.dmg` 148,032,356 B sha256
> `615687eee903a18a982f256255649f9d5063edfe989af79fbe1656afb7bd86db`. Next: pushes (see below)
> then Wave 18 planning — no queued phases left.

Forward-looking handoff for the next session. Read this after `README.md` / `docs/known-issues.md`;
the authoritative plan and detailed log are in
`~/.hermes/plans/2026-12-31_0948-wave17-cities-roadmap.md` (state per phase + every commit id).

## 1. Current state (one line)

App **1.8.0** is shipped (P1 tiles + P2 roof/height vocabulary closed, DMG verified);
**P3 (water) has T3.1–T3.6 done (libraries + site bake + T3.5 seat wired)** and is blocked only on
**T3.7 app water rendering** → T3.8 captures → T3.9 1.9.0/DMG.

## 2. What works — do not break

| Area | Proof / anchor |
|---|---|
| App tests **391/391** | `cd ~/Projects/skiesabove-blood/tests && BLOOD_TEST_TIMEOUT_MS=60000 BLOOD_NO_VERDICT_CACHE=1 blood test . --release` |
| Build | `export PATH="$HOME/.blood/bin:$PATH"; cd ~/Projects/skiesabove-blood && blood check . && blood build sky.app.main --release` → `./app` |
| Captures manifest (176 rows, local-only) | `python3 scripts/captures.py check` (must say OK) |
| Closeout gate | `bash ~/.hermes/skills/skiesabove-blood-maintenance/scripts/verify_fresh.sh` (passes at 1.8.0; rerun after T3.7/T3.8 before 1.9.0) |
| App repo HEAD | `cee5fd6` (pushed, `git@github.com:adelvillar1/skiesabove.git`) — working tree clean |
| P1 city tiles | `SKY_CITY_TILES=on SKY_TILE_AT=41.877292,-87.624198` renders Loop from OpenFreeMap z14 tiles; phase23 captures + `qa_city_tiles.script` (473 buildings / 2060 road runs / DEM 183.0044 m) |
| P2 roofs/heights | `facade` v0.12.0 (13 roof forms), `typology` v0.3.0 (13 RoofForm + `heights.blood`), `osmgeo` v0.2.1 (`bldgtags`); `sky.data.tag_policy.tag_roof_code` → osmgeo codes 6..12 |
| P3 libraries | `water` **v0.2.0** (model + `mesh.blood`), `dem` **v0.2.0** (`clean.blood`), `terrain` **v0.10.0** (`building_base.blood`) — all tagged/pushed/CATALOG'd |
| T3.5 seat wired | `sky.gpu.terrain_building_base` (`packages/sky.gpu/src/ground.blood:3020`) calls `terrain.building_base_profile` over the footprint rectangle; `PLINTH_UNDERCUT_M = 0.75`; 116 captures recaptured and pins synced |
| T3.6 `chicago_lake` bundle (local fixtures, git-excluded) | `tests/fixtures/loc/chicago_lake/{buildings.json(157),veg_density.json,roads.json(9),water.json(10 bodies @ 175.8 m),site.json}` + `tests/fixtures/dem/chicago_lake/` (16 z14 tiles, centre 175.21 m); `wave17_p3_tests` asserts the contract |
| Release facts (1.8.0) | `dist/SkiesAbove-1.8.0.dmg` 147,422,929 B, sha256 `08344077c972cf271b3a803467bd90387ad597ea3f70e35a315c2191191fc609`, mounted plist 1.8.0, codesign ok |

Plasma submodule pins in the app (all pushed, `~/Projects/plasma/CATALOG.md`): vectile v0.1.2,
maptile v0.3.1, tiles v0.2.0, net v0.3.0, terrain v0.10.0, dem v0.2.0, osmgeo v0.2.1,
typology v0.3.0, facade v0.12.0, water v0.2.0, gpu3d v0.36.0.

## 3. Deliberate deferrals (do not "fix" without the owner)

- **KI-W17-1 open perf gap (W17-PERF):** Loop tile city steady p95 wall 33–39 ms at 1× (GPU p95
  7–11 ms; gate 16.7 ms wall). First frame fixed to 1.7 s. Recorded, not solved.
- **KI-W17-2 follow-ups:** `typology.guess_height` not applied at runtime; wall/roof colours not
  consumed; no phase24 visual capture for the new roof forms.
- **Fixtures policy:** everything under `tests/fixtures/` is local-only (`.git/info/exclude`);
  only generator scripts / bake tools are committed (`tools/loc_bake/*`).
- **Baked sites unchanged:** `chicago`, `chicago_res`, `chicago_ind`, `golden` bundles were NOT
  re-baked during P3 (only `chicago_lake` is new).

## 4. What is missing — the work for the next session

### T3.7 app water renderer (main blocker; path already traced)
1. **Loader** — read `water.json` from the site bundle into `sky.data` (fixtures dir via the
   site-data resolution in `packages/sky.app/src/state.blood`; same mechanism as `buildings.json`).
   Schema: `{level_m, bodies:[{id, class, name, level_m, polys:[{exterior:[[x,z]…], holes:[…]}]}]}`
   (all coordinates local metres, frame x east / z south, same as buildings). Consider adding a
   compact flat file emitted by `build_bundles.py` if JSON parsing in Blood is painful.
2. **Mesh** — call the shipped `water.surface_mesh(polys, level_m)`,
   `water.bank_strip_mesh(polys, level_m, rim_m)`, `water.foam_band_mesh(polys, level_m, 1.6)`.
   Local lake surface height: `level_m` relative to the terrain heightfield datum (DEM centre
   175.21 m vs lake 175.8 m → expect the plane ~0.6 m above base; check first capture and adjust
   the datum conversion, not the data).
3. **Ground pipeline** — extend `OsmGround` (`packages/sky.gpu/src/ground.blood:2436`, built by
   `build_osm_ground:2874` / `build_osm_ground_terrain:3569`, both called from
   `packages/sky.gpu/src/ground_gpu.blood:4129-4130`) with a water `MeshBuf`; upload with the
   existing `upload_mesh(ctx, mb)` (`ground_gpu.blood:1325`) next to `pav_mb` (~line 4356), and
   draw in `ground_draw_prepared` (`ground_gpu.blood:8319`) after terrain/roads using the
   `draw_pavement` pattern (`ground_gpu.blood:6601`: `MeshOpts`, `albedo = .Some(tex)`, roughness/
   specular/env_reflect, sun/hemi/fog, `rt.draw_mesh(m, cam, o)`). Needs a small solid/albedo
   texture for water + foam (find the existing texture-creation helper used for `pavement_tex`).
   Planar reflections: reuse the glass planar path if cheap, otherwise ship without reflections and
   record it; keep `SKY_WATER=on|off` gating in `GroundGpu` (mirror `detail_on` / `decals_on`).
4. **Status line** — add `water: N bodies (level …)` to the status/QA string so `qa_lake.script`
   can assert it.

### T3.8 QA + captures
- New `tests/fixtures/phase24/qa_lake.script` + capture + lakefront day/dusk/night captures
  (`SKY_SITE=chicago_lake SKY_LAYERS=osm`); add rows to `scripts/gen_captures_manifest.py`
  (`COMMANDS`/TAGS; new tag `water`, plus `lake`/`sites` groups) → `tests/fixtures/captures.json`.
- Water probes (waterline pixel/height probes, foam band presence) as script `expect` lines or
  unit tests on the mesh builders; p95 delta ≤ 0.5 ms measurement in packaging notes.
- Recapture ONLY affected rows; see §6 workflow. Remember `chicago_lake` fixtures are local —
  `verify_fresh.sh` copies the working tree so it sees them.

### T3.9 closeout (1.9.0)
Version bump 1.8.0 → 1.9.0 everywhere (`packages/sky.hud/src/about.blood`, `selftest.blood`,
`scripts/package_dmg.sh` default, `tests/wave10p7_tests.blood`, `wave12p6_capture_tests.blood`,
`wave15_tests.blood`, `tests/fixtures/phase16/qa_about.script`), About re-capture + NOTES pin,
`verify_fresh.sh`, DMG 1.9.0 + mounted check, `packaging/NOTES.md` release section, KI-W17-3,
plan record + library-first audit.

### Later phases (not started)
P4 landmark tooling (`heroes.json`, masks, ≥20 Chicago heroes, NOTICE), P5 traffic/boats/snow,
P6 optional EUBUCCO/heights polish. See the plan file.

## 5. Cold-start commands

```bash
cd ~/Projects/skiesabove-blood && git status --short && git log --oneline -5
git submodule status | awk '{print $1, $2}'      # expect water f2aaecf, terrain 1e44e59, dem f282bec, facade d6b69d6, typology a13e515, osmgeo 42ac2c1
cd ~/Projects/plasma && git log --oneline -3 && grep -n "water\|terrain\|dem" CATALOG.md | head
tail -60 ~/.hermes/plans/2026-12-31_0948-wave17-cities-roadmap.md   # latest P3 log entries
```

## 6. Common commands (copy-paste)

```bash
export PATH="$HOME/.blood/bin:$PATH"
# build + app tests
cd ~/Projects/skiesabove-blood && blood check . && blood build sky.app.main --release
cd tests && BLOOD_TEST_TIMEOUT_MS=60000 BLOOD_NO_VERDICT_CACHE=1 blood test . --release

# library test pattern (facade / typology / osmgeo / terrain / dem / water / vectile / maptile)
cd ~/Projects/plasma/water && blood check . && cd tests && BLOOD_TEST_TIMEOUT_MS=60000 BLOOD_NO_VERDICT_CACHE=1 blood test . --release

# chicago_lake render (after water wiring) — fixtures are local, SKY_OFFLINE=1
cd ~/Projects/skiesabove-blood && env SKY_OFFLINE=1 SKY_STORE_DIR=$(mktemp -d) SKY_SITE=chicago_lake \
  SKY_LAYERS=osm SKY_STATUS=off SKY_CAPTURE_YAW=<y> SKY_CAPTURE_PITCH=<p> SKY_CAPTURE_FOV=<f> \
  SKY_CAPTURE_EYE_Y=<e> SKY_CAPTURE_JD=<jd> SKY_CAPTURE_PNG=tests/fixtures/phase24/<name>.png ./app
# (JD 2461213.333333 ≈ day Chicago, 2461213.576388889 dusk, 2461216.667 night; view from site.json "view")

# re-bake chicago_lake from scratch (network: Overpass + Overture S3 + WorldCover COG + terrarium)
cd ~/Projects/skiesabove-blood/tools/loc_bake
uv run --quiet --with duckdb python extract_overture.py chicago_lake
python3 extract_osm.py chicago_lake            # 13,659 elements, ~2 s, 5.2 MB
uv run --quiet --with rasterio python extract_worldcover.py chicago_lake
python3 dem_tiles.py download chicago_lake     # 16 z14 tiles -> tests/fixtures/dem/chicago_lake
python3 extract_roads.py chicago_lake
python3 build_bundles.py chicago_lake          # writes buildings/veg/roads/water/site + bake_manifest

# captures workflow — NEVER regenerate captures.json before rendering
python3 scripts/gen_captures_manifest.py       # only after adding/removing rows
python3 scripts/captures.py check
python3 scripts/captures.py affected --change-tags <tag>      # rows to re-render
python3 scripts/captures.py repin --change-tags <tag>         # updates rows + rewrites sha/bytes pins in tests/NOTES
python3 scripts/captures.py check && python3 scripts/captures.py guard --change-tags <tag>

# release
scripts/package_dmg.sh 1.9.0   # then mount -nobrowse, PlistBuddy CFBundleShortVersionString, codesign --verify --deep --strict
```

## 7. Pinned conventions (do not deviate)

- **Library-first (owner mandate):** reusable pieces go to `~/Projects/plasma/<lib>` first (public
  repo, tagged `vX.Y.Z`, pushed, `CATALOG.md` row, tests in the lib), then the app composes. App
  packages `sky.*` only wire settings/render.
- **Blood 0.0.28:** `provide { … }` only at program root; FFI declared per package; `std.text.get_view`
  returns `Option<view str>`; mutable params must be declared `mut p:` and passed `mut p` at the
  call site; owned structs in arrays need `.clone()`/`move`; array float literals need type
  annotation (`let a: [f64; 3] = [1.0, 2.0, 3.0]`); no closures.
- **Submodule tags:** `git -C plasma/<lib> fetch origin '+refs/tags/*:refs/tags/*'` then checkout the
  tag — plain `fetch --tags` into a submodule has silently missed new tags before.
- **Pin tests:** historical `tests/wave1*_tests.blood` pin assertions are updated to the current
  lib versions whenever a pin moves (test names stay stale on purpose).
- **Capture pins:** tests and `tests/fixtures/**/NOTES.md` embed 64-hex sha256 + byte sizes; after
  any recapture use `captures.py repin` (it rewrites those pins) — do not hand-edit manifests.
- **Credentials:** `~/.hermes/.env` is a credential store — never print its bytes.
- **Non-commercial ruling:** no licence gating; attribution via NOTICE.md (city-3d MIT attribution
  planned for roof/heuristic ports).
- **QA loop:** change-scoped (`SKY_CHANGE_TAGS`) — only re-render changed rows + regressions.

## 8. Watch-out gotchas (learned the hard way)

- **Overpass water relations:** `out tags geom` returns relation members without geometry (`members: 0`).
  Use `out body geom(bbox)` (already in `extract_osm.py`); full Lake Michigan body times out on
  `overpass-api.de` (406/504) — bbox clipping works (kumi endpoint also works). `build_bundles.py`
  must tolerate `None` geometries (`osm_way_ring`, `is_closed`, `relation_rings` guards added).
- **`water.json` level vs DEM datum:** DEM centre at chicago_lake is 175.21 m, lake tagged 175.8 m.
  Decide the conversion in the renderer (`GROUND_Y + (level − dem_base)`), not in the data.
- **Captures regen hazards:** the full sweep is ~147 commands; do not start `gen_captures_manifest.py`
  while a background recapture is running (rows re-rendered after manifest regen caused 3 mismatches).
  `captures.json` is untracked/local; `captures check` is the source of truth.
- **NOTES.md sync corruption:** bulk sha/byte replacement on NOTES is substring-unsafe
  (`terrain_day.png` matched inside `qa_terrain_day.png`). Prefer `captures.py repin`; if doing it by
  hand, match full table rows.
- **Fixture paths in tests:** tests run from `tests/` (paths like `../tests/fixtures/...`); tile/water
  fixtures are excluded from git, so a clean clone lacks them (generators under `tools/`/`scripts/`).
- **`chicago_lake` roads are sparse (9 runs: 1 service, 8 footways)** — Museum Campus is parkland;
  the water + buildings carry the capture.
- **Submodule dirtiness:** after bumping a submodule always `git add plasma/<lib>` and include the
  gitlink in the app commit; `.gitmodules` changes need staging too.
- **`captures.json` not in HEAD** (`git show HEAD:...` fails) — never rely on git to recover old row shas.

## 9. Open question for the user (ask before coding if unsure)

T3.7 has two viable scopes; the plan's default is (A):

- **A (default, plan):** full water draw in `ground_gpu` — surface + bank strip + foam band with a
  water albedo texture and `SKY_WATER` gate (planar reflections only if cheap).
- **B (smaller):** surface plane only (flat reflective quad at lake level, no bank/foam) to get
  lakefront captures in T3.8 quickly, then add banks/foam.
- **C:** defer T3.7/T3.8 and jump to P4 (landmarks) or fix the open W17-PERF wall-p95 gap first.

If the next session's first turn is uncertain, use the `clarify` tool with these options — do not
guess between A/B/C if the owner has not already said "continue with the plan".
