# NIGHTMARE FACTORY AI 👻

An automated horror-story production project, designed for vertical 2D animated videos.

## Supported languages

- English 🇬🇧
- Hindi 🇮🇳
- Italian 🇮🇹
- German 🇩🇪

## Current capabilities

- Generate structured horror stories (six scenes / 60 seconds).
- Generate character descriptions and scene animation plans.
- Export consistent 9:16 image prompts for every scene.
- Keep a stable character reference and negative prompt across scenes.
- Run automated tests with Python's standard library.
- Run CI checks with GitHub Actions.

## Run locally

Requires Python 3.12 or newer. No third-party Python packages are currently required.

```bash
python -m unittest discover -s tests -v
python main.py
```

Generated files are written to `output/`:

- `characters/` — character reference data.
- `stories/` — story JSON for each language.
- `scenes/` — animation scene plans.
- `images/` — provider-neutral image prompt manifests.

## Image rendering status

The project currently prepares image-generation prompts; it does not yet render PNG images.
A rendering provider (for example, a self-hosted ComfyUI server) must be configured for actual image generation. This keeps the core project free of mandatory paid API keys.

## Project status

Development — Version 0.2.0
