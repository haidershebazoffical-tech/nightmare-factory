# JANCTION Blender cloud-render experiment

Isolated proof-of-concept branch. This does not change `main`.

## What this tests

- A completely different rendering path: Blender scene authored as Python, rendered on JANCTION cloud NVIDIA GPUs.
- Procedural Roblox-like block characters, a detailed corridor, animated limbs, a moving camera and horror lighting.
- Vertical 540x960 MP4 output; default is 5 seconds at 24 fps.
- No downloaded models, paid video APIs, or local computer required.

## Important cost controls

The workflow sets `max-cost-yen: 0`. It may use only free GPU credit available to the JANCTION key. If the free balance is insufficient, the service should refuse the render rather than charge money. Do not add a card, buy credit, enable auto top-up, or choose a paid plan.

JANCTION's published terms state a 100 JPY welcome credit per new key, no card required, valid for 14 days; after that, final renders are metered. Free previews are limited to 120 GPU-seconds/day. See https://render.janction.jp/pricing.

## One-time setup by repository owner

1. Open https://render.janction.jp/start and create the free API key (no sign-up or card required for the initial credit).
2. In this GitHub repository, open **Settings → Secrets and variables → Actions → New repository secret**.
3. Name it exactly `JANCTION_RENDER_API_KEY`; paste the key as its value. Never put the key in a committed file or workflow log.
4. Open **Actions → JANCTION Blender cloud-render proof of concept → Run workflow**.
5. Keep the default frames and resolution for the first test.

The workflow does not send a render if the secret is missing. The zero-yen cap is enforced on the render request as well as by the service.

## Acceptance criteria

- An MP4 artifact is produced and can be downloaded.
- Confirm duration, 540x960 resolution and 24 fps with ffprobe.
- Inspect actual frames: blocky characters must be visibly 3D, the hallway must have depth, Daniel must turn toward the approaching shadow, and camera movement must be visible.
- Compare with the prior Roblox Shorts Engine test. Do not integrate into the main pipeline unless the visual quality is clearly better.

## Known limitations

This is a renderer proof of concept, not the finished autonomous pipeline. JANCTION is a third-party hosted GPU service; free welcome credit is temporary and insufficient to promise ongoing daily production. The workflow currently waits for a user to add the API key and manually dispatch the job.
