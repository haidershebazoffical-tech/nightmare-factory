# Renderer comparison and HyperFrames production path

The benchmark uses a single 5-second horror scene at 720x1280 and 30 fps (150 frames). The user reviewed both candidate videos and selected HyperFrames on visual quality; ManimGX is not selected for production.

## Decision

- **Production renderer: HyperFrames.** It renders the selected browser-native composition through the official CLI.
- **ManimGX: benchmark-only.** Its render time is lower in the repeated CPU sample, but the user judged the visual output substantially worse. Do not spend further production effort on it unless the visual direction changes.
- **Motion Canvas: not included.** A repeatable headless MP4 export path has not been verified.

## Repeated benchmark (2026-12-28)

Three 5-second renders per candidate, CPU-only GitHub-hosted runners:

| Engine | CLI render time per sample | Output validation |
|---|---:|---|
| HyperFrames | 6.5 s / 6.1 s / 6.3 s | 3/3 valid MP4, 720x1280, 30 fps, 5.0 s |
| ManimGX | 4.6 s / 4.6 s / 4.6 s | 3/3 valid MP4, 720x1280, 30 fps, 5.0 s |

ManimGX is about 1.5–2 seconds faster per 5-second sample in this run, but rendering speed is not the selection criterion by itself. The visual review favored HyperFrames. These tests do not establish 60-second production performance.

Run: https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52239138196

## HyperFrames scene direction

The current prototype is a layered CSS/GSAP horror corridor: perspective walls and floor, textured door, moving camera, flickering practical light, drifting fog, silhouette reveal, phone screen reveal, vignette, film grain, and timed caption. Keep the composition deterministic and driven by the timeline so the renderer can seek frames reliably.

## Production integration rules

1. Keep story/scene planning, narration, music, sound effects, rendering, and final mux as separate modules.
2. Generate voice, ambience, and sound effects concurrently with the visual scene when dependencies allow.
3. Render the scene without audio first; combine narration, music, and timestamped SFX in one FFmpeg mux pass.
4. Captions must be word-timed and stay in the lower safe area without covering the focal action.
5. Every render must pass ffprobe checks for dimensions, frame rate, duration, audio stream, and non-zero file size.
6. Keep the 60-second end-to-end target as a benchmark, not a promise. Measure cold and warm runs on the actual available runner.
7. Do not introduce paid cloud rendering, API keys, or services. Keep this branch isolated; do not merge to main without explicit approval.

## Workflow

Run the `Renderer comparison` GitHub Actions workflow. The HyperFrames project lives in `hyperframes/index.html`; the workflow uses the official CLI to render the project directory.
