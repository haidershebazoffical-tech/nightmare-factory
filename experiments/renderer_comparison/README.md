# Renderer comparison benchmark

The benchmark uses a single 5-second horror scene brief at 720x1280 and 30 fps (150 frames).

## Candidate status

- HyperFrames: HTML/CSS/GSAP composition, rendered with the official CLI (the CLI receives the project directory containing index.html).
- ManimGX: Python scene rendered with the official `manimgx render` CLI.
- Motion Canvas: not yet included in the MP4 timing matrix. Its project scaffolder is available, but a reproducible headless MP4 export path must be verified before claiming a fair render comparison. The official workflow documents rendering through the editor's RENDER control and frame-sequence output; the FFmpeg exporter is configured through the editor. There is no documented standalone headless CLI in the official docs, and an open upstream issue discusses this exact headless-rendering gap. For now Motion Canvas stays out of the fair MP4 timing matrix rather than claiming an unverified pipeline.

## First successful benchmark (2026-12-28)

| Engine | Verified MP4 | Render time | Output |
|---|---:|---:|---|
| HyperFrames | Yes | 6.1 s (CLI reports); 15 s workflow step | 720x1280, 30 fps, 5.0 s |
| ManimGX | Yes | 19.5 s first run; 4.1 s subsequent run | 720x1280, 30 fps, 5.0 s |

HyperFrames is currently faster on this CPU-only runner. These timings are for a simple 5-second scene and do not establish 60-second production performance or visual quality. ManimGX's caption was initially too small; after increasing it and moving it lower, the latest automated layout check reports no problems in 7 samples. The second render was substantially faster than the first, so repeated warm/cold runs are needed before choosing a winner.

## Run

Use the GitHub Actions workflow `Renderer comparison` with workflow_dispatch. Each candidate has a 120-second timeout. The workflow records elapsed time and validates MP4 dimensions, duration, and frame rate with ffprobe.

A candidate is not considered successful merely because dependencies install. The artifact must contain a playable MP4.

## Constraints

CPU-only GitHub-hosted runner; no paid services, API keys, model downloads, or cloud rendering. This branch is isolated; do not merge to main without explicit approval.
