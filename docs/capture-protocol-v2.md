# Capture protocol v2 (Wave 16 — renderer v2)

Status: closed set (R-PROTO, 0AA4 §"Capture protocol v2"). Applies to every
capture path: `SKY_CAPTURE_PNG`, `SKY_QA_SCRIPT` `capture`, the golden matrix,
the selftest captures, and the HDR bench.

## 1. Warm-up

Every capture in renderer v2 renders a **16-frame equal warm-up** before the
capture frame (`SKY_AA_WARMUP`, default 16). Temporal AA history (`Taa` in
`PostChain.process_taa`) converges from the jitter sequence; stateless arms
(`SKY_AA=off`, legacy internal path) are pumped the same number of frames so
captures are always compared at equal warm-up.

- `sky_hdr_pump` keeps rendering while `warmup_frame < aa_warmup` even for an
  identical dirty key (`warmup_pending` clause in `key_same`).
- `capture_once` pumps `aa_warmup - 1` frames after the first pump (16 total).
- QA-script `capture` pumps the same warm-up before its capture frame, then
  any in-flight spread cloud-deck bake (`weather.bake_deck_band`, ≤ 48 bands).
- Matrix baselines go through `capture_once`; the bench warms 16 frames before
  its measured loop.

## 2. Reset rules (R-TAA-RESET)

TAA history resets (`TaaCam.reset = true`, counted in `aa_resets`) on:

- frame 0 / first VP;
- target rebuild (size or AA-mode change);
- `|Δyaw|`, `|Δpitch|`, `|Δfov| > 2°`;
- `|ΔJD| > 0.01 d`;
- observer lat/lon change `> 1e-7°`;
- `|Δwind| > 0.5 s`;
- any site/layer/asset change (`key_same` false).

Jitter is Halton(2,3) indexed by frames since the last reset
(`aa_jitter_for(frame)`), mapped to `[-0.5, 0.5]` pixels. Captures are
compared only at equal warm-up.

## 3. Stability stacks

`SKY_AA_SEQ=<n>` renders `n` further frames at the same state and writes
`<SKY_AA_SEQ_DIR>/f_<k>.png` (per-frame temporal-noise stacks). On the
stateless `SKY_AA=off` arm the stack uses jitter-only history-off frames.

## 4. 16-spp ground truth

`SKY_AA_REF=16` (`SKY_AA_REF_SCALE=1|2`) builds the 16-spp reference from a
4×4 rotated-grid projection jitter (`aa_ref_offset`) averaged in linear HDR
before post; the candidate's sampling scale must match the reference scale
(`--candidate-scale == --gt-scale` in `qa_metrics.py taa`).

## 5. Determinism

Every committed capture is byte-deterministic: repeated runs of the same
command in the same build produce identical PNG bytes (verified on the
phase22 rows and the legacy internal guard set).

## 6. Env

| Env | Effect |
|---|---|
| `SKY_AA=taa\|off\|ssaa` | AA arm (default `taa` in v2; `off` = MSAA 4× inside v2, `ssaa` = stills/GT, 1× only) |
| `SKY_AA_SCALE=2\|4` | SSAA / reference scale |
| `SKY_AA_SHARPEN` (0.2), `SKY_AA_BLEND_MIN` (0.1), `SKY_AA_BLEND_MAX` (0.9), `SKY_AA_GAMMA` (1.0), `SKY_AA_LOD` (0), `SKY_AA_FILTER=nearest`, `SKY_AA_TAPS=5` | TAA v3 config |
| `SKY_AA_WARMUP` (16) | capture/bench warm-up frames |
| `SKY_AA_SEQ[_DIR]` | temporal stability stack |
| `SKY_AA_REF[_SCALE]` | 16-spp reference capture |
| `SKY_DECAL_MODE=equal\|lift`, `SKY_DECAL_EPS` (0.02) | v2 depth-equal decals (lift 0) vs legacy 12 mm lift |
| `SKY_GB_AMBIENT=on\|off` | G-buffer ambient AO (`compute_gb`) vs SSAO fallback |
| `SKY_GLASS_RT=on\|off` | opt-in RT glass (default off; not wired in this increment) |
| `SKY_INTERNAL_TEST=1 SKY_RENDERER=legacy` | internal test-only legacy 1.5.0 frame-graph gate (not user-facing) |
