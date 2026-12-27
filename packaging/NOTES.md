# Skies Above app icon

- **Model:** `qwen-image-3.0-pro` (Alibaba Cloud Token Plan) via DashScope native
  multimodal generation endpoint
  `https://token-plan.ap-southeast-1.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`
  (the token-plan OpenAI-compatible endpoint has no `/images/generations` — 404).
  Alternative that also works with the same key: `POST .../compatible-mode/v1/chat/completions`
  with `model: qwen-image-3.0-pro`, content parts `[{"type":"text","text":...}]` and
  optional `modalities: ["image","text"]` (returns a 2048² image URL). Hermes's
  `image_gen` openai plugin only calls `/images/generations`, which this host 404s.
- **Prompt:** saved in `scripts/finalize_icon.py` header context (four-point
  star + Milky Way + twilight horizon + observer and tripod telescope).
- **Raw output:** `qwen_icon_raw.png` (1024x1024 RGB, generated 2026-12-27) —
  the generator baked opaque white outside a rounded tile.
- **Finalize:** `scripts/finalize_icon.py` — deterministic corner inpaint
  (diffusion from neighbouring art; 34,836 px), 1.06x overscan into the macOS
  grid (824 px squircle body in a 1024 canvas, superellipse p=5, transparent
  outside), writes `AppIcon-1024.png`, `AppIcon.icns`, `icon_preview.png`
  (light/dark), `icon_sizes.png` (16/32/64/128/256).
- **Fallback:** `scripts/make_icon.py` is a procedural PIL generator (night sky,
  ridges, telescope silhouette) used for the first draft; not shipped.
- **Vision review:** final icon PASS (composition, squircle/alpha, 64 px legibility;
  32 px readable, 16 px colour identity only).
- **Packaging:** `scripts/package_dmg.sh [version]` builds
  `build/package/SkiesAbove.app` (launcher cds into `Contents/Resources` so the
  app's relative `data/assets`, `data/gpu`, `data/art` paths resolve), ad-hoc
  codesigns it, and writes `dist/SkiesAbove-<version>.dmg` (volume
  "Skies Above <version>" with an Applications symlink).
