# BENCH-VIEWS — Wave 5a gpu3d view cards (1098×828, 200k–321k points)

Measured 2026-12-25 on `~/Projects/skiesabove-blood` (committed tree) with
Blood 0.0.19 release (`blood build sky.app.main --release`), macOS 27.2.1,
Apple M4 arm64.

```sh
export PATH="$HOME/.blood/bin:$PATH"
SKY_VIEW_BENCH=1 SKY_STORE_DIR=$(mktemp -d) /tmp/skyapp
```

Method (`run_view_bench` in `sky.app/main.blood`): parses `data/gpu/
galaxies.json` and `milkyway_model.json`, builds each scene once (sample +
512² CPU bake + GPU upload, timed as `build_ms`), then renders 30 consecutive
frames of the same pose into a 1098×828 Rgba8 sRGB target (`draw_scene`:
baked emission plane → additive stars → dust veil → dust points) and reports
median wall (`std.perf.now_ns` around `draw_scene`/`end_frame`), median GPU
(`rt.gpu_ms_last()`) and fps = 1000 / median wall.

| View | Points | Build ms | Median wall ms | Median GPU ms | fps |
| --- | ---: | ---: | ---: | ---: | ---: |
| Galaxy Atlas m31, observed | 207,900 | 169.4 | 4.1 | 3.6 | 241.6 |
| Galaxy Atlas m51, face-on (incl. 5,200 companion) | 280,350 | 202.8 | 2.7 | 2.3 | 365.4 |
| Galaxy Atlas ngc1300, edge-on | 229,300 | 195.8 | 2.2 | 1.9 | 454.1 |
| Milky Way oblique | 320,900 | 196.8 | 3.2 | 2.8 | 312.7 |
| Milky Way face-on | 320,900 | 196.8 | 3.2 | 2.8 | 316.3 |
| Milky Way edge-on | 320,900 | 196.8 | 3.1 | 2.7 | 323.8 |
| Milky Way from the Sun | 320,900 | 196.8 | 2.8 | 2.4 | 360.7 |

Measured 2026-12-25 after Wave 5a.1 polish (gpu3d v0.2 round soft sprites,
retuned star/dust sizes+alpha/bake gains; same point counts). Gate: ≥30 fps
(≤33.3 ms/frame). Worst view = 4.1 ms wall / 3.6 ms GPU (~242 fps), ~8×
headroom; 208k–321k points cost ~1.9–3.6 ms GPU. Full record point counts are
used (no cap); scene building is lazy per open/switch and not on the frame
path. `tests/p7_views_tests.blood` asserts average wall and GPU < 33.3 ms for
m31 (207,900 pts) and Milky Way (320,900 pts) over 12 frames.

The CPU frame bench for the base sky (day/dusk/night HUD pipeline) remains
`BENCH.md`; this file covers the Wave 5a GPU view cards only.
