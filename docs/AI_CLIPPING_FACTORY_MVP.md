# AI Clipping Factory — MVP

## Scope

An isolated, zero-cost experiment for producing vertical clips from creator footage that is explicitly cleared for the intended commercial platforms. It does **not** scrape or download arbitrary TikTok/YouTube videos, remove watermarks, evade Content ID, or assume that editing makes copyrighted footage lawful.

## Pipeline

1. Discover candidate Roblox/horror creators and videos using public discovery surfaces or creator-submitted links.
2. Obtain a written license or creator permission that expressly covers editing, commercial use, the selected platforms, territory, and duration. Keep a verifiable evidence URL/reference.
3. Record the grant in a source manifest. The pipeline fails closed unless permission is marked `verified`, commercial use is expressly allowed, the target platform is listed, and the permission has not expired.
4. A human rights reviewer verifies the actual grant before changing `permission_status` to `verified`. A URL or a creator's public upload is not itself permission.
5. The clipper cuts a 10–60 second segment and reframes it to 9:16 with FFmpeg.
6. Later stages can add original commentary, captions, sound design, per-platform QA, and publishing adapters.

## Current limitations

- This MVP does not yet search the web, contact creators, authenticate platform accounts, generate subtitles, or publish.
- It does not decide whether a license is legally sufficient; it enforces recorded operational conditions only.
- YouTube/TikTok/Instagram monetization and reused-content rules are separate from copyright permission and must be checked independently.
- The example manifest is deliberately `pending` and cannot be processed until replaced with verified, valid permission metadata.
- GitHub Actions remains orchestration/test infrastructure; this is not a 24/7 rendering service.

## Run locally

```bash
python -m pip install pytest
python -m pytest -q
python -m clipping_factory.clipper clipping_factory/example_manifest.json --platform youtube_shorts
```

The example command is expected to stop at the rights gate until valid permission is recorded.

## Cost and safety rules

No paid APIs, subscriptions, proxies, or hosting. No paid actions or expenses without explicit user approval. Do not fetch or process source footage before the rights gate passes. Keep this experiment isolated; never merge into `main` without explicit approval.

## Creator attribution

The helper in `clipping_factory/attribution.py` appends a factual `Inspired by` credit when a known creator/source is supplied. It does not invent a creator when source metadata is missing and avoids duplicate credit lines. Example:

```python
from clipping_factory.attribution import add_inspired_by

caption = add_inspired_by("A new horror short.", creator="Creator Name", handle="creator")
# A new horror short.\n\nInspired by Creator Name (@creator)
```

Attribution is not permission, a license, or proof that footage may be reused. The rights gate remains mandatory for source footage.
