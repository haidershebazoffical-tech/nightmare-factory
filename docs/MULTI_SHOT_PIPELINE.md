# Multi-shot production planner and quality gate

## What was added

- `production_manifest.py` splits each timed story scene into short editorial shots, retaining the original narration and visual prompt. Each shot receives a stable ID, scene continuity ID, camera framing and camera-motion plan.
- `quality_gate.py` validates language, unique shot IDs, continuous timeline coverage, positive durations, visual prompts, continuity IDs and camera variety. Its optional frame check rejects missing, unreadable, wrong-sized and fully static image sequences.
- `main.py` now writes one manifest per language to `output/production/manifests/manifest_<language>.json`.
- `tests/test_production_manifest.py` covers shot splitting, timeline errors, long-form duration blocking and static-frame detection.
- CI now runs on the isolated renderer experiment branch and validates generated development manifests.

## Run locally or in a permitted CI environment

Generate the story and shot manifests:

```bash
python main.py
```

Validate a development manifest without requiring a long-form duration:

```bash
python quality_gate.py --manifest output/production/manifests/manifest_it.json --min-duration 0
```

Apply the actual long-form release threshold (four minutes):

```bash
python quality_gate.py --manifest output/production/manifests/manifest_it.json --min-duration 240
```

The current built-in story source is only 60 seconds. Therefore the four-minute release gate is expected to reject the current source stories. The planner does not fabricate extra narration or pretend that extra cuts make a story longer.

## What this does not do

- It does not generate 3D footage, rigs, images, voices or sound.
- It does not integrate a new rendering backend.
- It does not make the 60-second story engine into a four-minute story engine.
- It does not enable publishing.

## Verification status

Code and tests have been committed to `experiment/renderer-comparison`. The GitHub Actions workflow definition was updated to include the branch, but no workflow run was returned for the latest commit; therefore the tests are **not yet confirmed as passing**. No changes were made to `main`.
