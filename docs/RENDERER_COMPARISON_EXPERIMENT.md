# Renderer comparison experiment

This branch compares three open-source animation/rendering candidates for Nightmare Factory.
No candidate is selected for production until the same scene is rendered and inspected.

## Candidates

1. **HyperFrames** — https://github.com/heygen-com/hyperframes
   - HTML/CSS/JavaScript composition; supports browser animation runtimes such as GSAP and Three.js.
   - Apache-2.0 according to upstream repository metadata.
   - Main risk: browser frame capture and encoding cost on GitHub-hosted CPU runners.
2. **ManimGX** — https://github.com/academa-labs/manimgx
   - Rust/wgpu rendering, 2D/3D scenes, H.264 export; upstream describes a CPU fallback through Mesa lavapipe.
   - Main risk: project maturity, Linux runner compatibility, and whether CPU fallback is fast enough.
3. **Motion Canvas** — https://github.com/motion-canvas/motion-canvas
   - TypeScript animation framework; can render image sequences and convert them with FFmpeg. Its FFmpeg exporter is documented as relatively new.
   - Main risk: frame-by-frame rendering may be too slow for our time budget.

## Fair benchmark contract

Render the same original 5-second horror scene in each candidate:
- 720x1280 portrait, 30 fps (150 frames)
- same scene brief, timing, camera movement, lighting changes, and caption placement
- no network assets, paid APIs, cloud rendering, or downloaded model weights
- CPU-only GitHub Actions runner; record runner type and available hardware
- hard timeout: 120 seconds per candidate, so a slow candidate cannot stall the whole matrix
- validate MP4 with ffprobe; record wall time, output size, frame rate, resolution, and render errors
- retain artifacts for visual inspection; performance alone does not determine winner

## Scene specification

A dark apartment corridor. Camera slowly pushes toward a closed wooden door. The ceiling light flickers twice. A shadow passes briefly under the door. A phone screen lights up in the foreground. Final beat: the door handle moves slightly. Use smooth easing and continuous motion; no static slideshow. Keep all captions in a safe lower-third region.

## Decision rule

Reject candidates that fail to produce a valid MP4, exceed the timeout, or cannot reproduce the required continuous motion. Compare visual smoothness and frame consistency by inspecting the rendered artifacts. Only after a candidate passes the 5-second test should we benchmark a 60-second version.

## Project constraints

- This is an isolated experiment branch.
- Do not merge to `main` without explicit approval.
- Keep the existing story/audio pipeline intact.
- No paid services, API keys, subscriptions, or unexpected costs.
