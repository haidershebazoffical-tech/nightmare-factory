# NIGHTMARE FACTORY AI 👻

An automated horror-story production project for vertical 2D animated videos.

## Supported languages

English, Hindi, Italian and German.

## Current capabilities

- Generate structured horror stories (six scenes / 60 seconds).
- Generate consistent character descriptions and scene animation plans.
- Export six consistent 9:16 image prompts per language.
- Optional ComfyUI API adapter for a reachable ComfyUI server.
- GitHub Actions tests and downloadable production assets.

## iPhone-only workflow

You can prepare and download the prompts using Safari on iPhone. No local Python or PC is needed.

1. Open the repository's **Actions** tab: https://github.com/haidershebazoffical-tech/nightmare-factory/actions
2. Select **Nightmare Factory CI**, tap **Run workflow**, then **Run workflow** again.
3. Wait for the run to finish successfully.
4. Open that run, scroll to **Artifacts**, and download `nightmare-factory-assets`.
5. Extract the ZIP in the iPhone Files app. Open `images/image_prompts_en.json` (or `it`, `de`, `hi`) to copy each scene prompt.
6. Open Comfy Cloud in Safari: https://cloud.comfy.org and sign in. Choose a text-to-image template, paste a prompt, and run it. Save the generated image to your assets.

Comfy Cloud runs on remote GPUs in a browser. New accounts currently receive five free workflow runs; further usage requires credits or a paid plan. Check current pricing before running a batch.

## Generate locally

Requires Python 3.12 or newer. The core pipeline uses only Python's standard library.

```bash
python -m unittest discover -s tests -v
python main.py
```

Generated files are written to `output/`: character references, stories, scene plans and image prompt manifests.

## Optional ComfyUI API adapter

`comfyui_client.py` and `render_images.py` target a standard ComfyUI server API reachable from the machine running Python. They do not directly call the Comfy Cloud hosted API. For iPhone-only use, follow the browser workflow above.

## Important limitations

- Visual consistency is prompt-based. For stronger identity consistency, use a character reference image or a compatible character-consistency workflow.
- GitHub Actions generates downloadable JSON assets; it does not render PNG images itself.
- Comfy Cloud is a separate hosted service with its own usage limits and pricing.

## Project status

Development — Version 0.3.1
