# Renderer comparison benchmark

The benchmark uses a single 5-second horror scene brief at 720x1280 and 30 fps (150 frames).

## Candidate status

- HyperFrames: HTML/CSS/GSAP composition, rendered with the official CLI (the CLI receives the project directory containing index.html).
- ManimGX: Python scene rendered with the official `manimgx render` CLI.
- Motion Canvas: not yet included in the MP4 timing matrix. Its project scaffolder is available, but a reproducible headless MP4 export path must be verified before claiming a fair render comparison. A build-only smoke test would not count as a video benchmark.

## Run

Use the GitHub Actions workflow `Renderer comparison` with workflow_dispatch. Each candidate has a 120-second timeout. The workflow records elapsed time and validates MP4 dimensions, duration, and frame rate with ffprobe.

A candidate is not considered successful merely because dependencies install. The artifact must contain a playable MP4.

## Constraints

CPU-only GitHub-hosted runner; no paid services, API keys, model downloads, or cloud rendering. This branch is isolated; do not merge to main without explicit approval.
