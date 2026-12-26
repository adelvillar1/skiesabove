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
| Galaxy Atlas m31, observed | 207,900 | 178.0 | 3.0 | 2.7 | 328.1 |
| Galaxy Atlas m51, face-on (incl. 5,200 companion) | 280,350 | 205.0 | 3.0 | 2.5 | 335.0 |
| Galaxy Atlas ngc1300, edge-on | 229,300 | 205.2 | 2.5 | 2.1 | 399.0 |
| Milky Way oblique | 320,900 | 200.6 | 3.4 | 3.0 | 292.2 |
| Milky Way face-on | 320,900 | 200.6 | 3.5 | 3.1 | 286.5 |
| Milky Way edge-on | 320,900 | 200.6 | 3.4 | 3.0 | 297.3 |
| Milky Way from the Sun | 320,900 | 200.6 | 3.4 | 3.0 | 297.7 |

Gate: ≥30 fps (≤33.3 ms/frame). Worst view = 3.5 ms wall / 3.1 ms GPU
(~286 fps), ~9.5× headroom; 280k–321k points cost ~2.1–3.1 ms GPU as
predicted by the gpu3d bench. Full record point counts are used (no cap);
scene building is lazy per open/switch and not on the frame path.
`tests/p7_views_tests.blood` asserts average wall and GPU < 33.3 ms for m31
(207,900 pts) and Milky Way (320,900 pts) over 12 frames.

The CPU frame bench for the base sky (day/dusk/night HUD pipeline) remains
`BENCH.md`; this file covers the Wave 5a GPU view cards only.
