# NIGHTMARE FACTORY AI 👻

An automated horror-story production project for vertical 2D animated videos.

## Supported languages

English, Hindi, Italian and German.

## Current capabilities

- Generate structured horror stories (six scenes / 60 seconds).
- Generate consistent character descriptions and scene animation plans.
- Export six consistent 9:16 image prompts per language.
- Optional ComfyUI integration to render actual PNG images.
- Automated tests and GitHub Actions CI.

## Generate project assets

Requires Python 3.12 or newer. The core pipeline uses only Python's standard library.

```bash
python -m unittest discover -s tests -v
python main.py
```

Generated files are written to `output/`: character references, stories, scene plans and image prompt manifests.

## Render actual images with ComfyUI

The repository includes an optional ComfyUI API client. ComfyUI is not hosted by GitHub Actions and must be running on a computer or hosted server reachable from the machine running this project.

1. Open ComfyUI and load an image-generation workflow with a checkpoint/model installed.
2. Export it using **Save (API Format)** and save the JSON as `workflow_api.json` in the project root.
3. Identify the two text-encoder nodes used for positive and negative prompts. Both nodes must have an input named `text`.
4. Set these environment variables in the terminal/session running the project:
   - `COMFYUI_URL` — base URL of the ComfyUI server, e.g. `http://127.0.0.1:8188`.
   - `COMFYUI_WORKFLOW` — path to the exported API workflow JSON.
   - `COMFYUI_POSITIVE_NODE` — node ID for the positive prompt.
   - `COMFYUI_NEGATIVE_NODE` — node ID for the negative prompt.
5. Run `python render_images.py en` to render the six English scenes. Use `it`, `de` or `hi` for another language.

Rendered PNG files are saved in `output/rendered_images/<language>/`.

**Security:** do not commit private server URLs, passwords, access tokens, or API keys. Do not expose a ComfyUI server directly to the public internet without authentication and appropriate network protection.

## Important limitations

- Visual consistency is prompt-based. For stronger identity consistency, add a character reference image, IP-Adapter or a compatible character-consistency workflow in ComfyUI.
- The adapter downloads generated images but does not install ComfyUI, download model checkpoints, or host a GPU server.
- A local ComfyUI server cannot run directly inside the GitHub repository or on the iPhone browser alone.

## Project status

Development — Version 0.3.0
