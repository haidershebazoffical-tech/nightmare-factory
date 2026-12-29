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

- This MVP does not yet search TikTok or Instagram through live authorized APIs, contact creators, authenticate publishing accounts, generate subtitles, or publish.
- The YouTube adapter searches public metadata only and requires a user-provided API key; its live API path has not yet been verified.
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

The example command is expected to stop at the rights gate until valid permission is recorded. Source and output paths must remain inside the manifest directory; the clipper refuses path traversal and refuses to overwrite the source. It checks that FFmpeg produced a non-empty output file.

## Verification status

The isolated CI suite tests all seven story-family selections and four locale payloads. Unit tests cover the rights gate, clip command construction, path traversal rejection, output checks, metadata discovery, attribution, and the YouTube adapter using mocked API responses.

A separate real-media integration test now creates a synthetic 15-second video and tone inside CI, runs the actual FFmpeg clipper, and probes the resulting MP4. It checks for H.264 video, AAC audio, 1080×1920 dimensions, and an approximately 12-second duration. The test uses only generated media; its permission record is a test fixture and is **not** a real-world license. This verifies the technical rendering path, not permission to reuse any third-party footage.

## Cost and safety rules

No paid APIs, subscriptions, proxies, or hosting. No paid actions or expenses without explicit user approval. Do not fetch or process source footage before the rights gate passes. Keep this experiment isolated; never merge into `main` without explicit approval.

## Creator attribution

The helper in `clipping_factory/attribution.py` appends a factual `Inspired by` credit when a known creator/source is supplied. It does not invent a creator when source metadata is missing and avoids duplicate credit lines. Example:

```python
from clipping_factory.attribution import add_inspired_by

caption = add_inspired_by("A new horror short.", creator="Creator Name", handle="creator")
# A new horror short.

# Inspired by Creator Name (@creator)
```

Attribution is not permission, a license, or proof that footage may be reused. The rights gate remains mandatory for source footage.

## Metadata discovery (implemented; no media download)

`clipping_factory/discovery.py` provides:

- Search-query suggestions for Italian, English, German, and Hindi across YouTube, TikTok, and Instagram.
- URL/title validation and a simple relevance/reach ranking for public metadata supplied as JSON.
- A CLI that writes ranked JSON and labels every candidate `rights_status: unverified` and `media_download_allowed: false`.

Example input is a JSON array with `url`, `title`, and optional `creator`, `handle`, `description`, `views`, `published_at`, and `source_platform` fields. Run:

```bash
python -m clipping_factory.discovery --input candidates.json --output ranked-candidates.json
```

This is not yet a live multi-platform search connector: it does not crawl platform pages or download footage. Search query suggestions are intended for approved public discovery surfaces. The next integration must use an official/authorized metadata API or creator-submitted links and must preserve platform terms.

## Official YouTube metadata search adapter

`clipping_factory/youtube_search.py` connects to the official YouTube Data API v3 search and video-statistics endpoints. It retrieves titles, channel names, descriptions, publish dates, and view counts only. It does not retrieve video/audio streams.

Requirements:

- Enable YouTube Data API v3 in a Google Cloud project.
- Create an API key and keep it private.
- Set it as an environment variable named `YOUTUBE_API_KEY`; do not commit it to GitHub or place it in source code.
- The API has quota limits. This code makes one search request and, when results exist, one statistics request per search invocation. Check Google's current quota and terms before use.

Run:

```bash
export YOUTUBE_API_KEY="your-key"
python -m clipping_factory.youtube_search --query "Roblox horror story" --lang en --max-results 25
```

Supported language settings: Italian (`it`), English (`en`), German (`de`), Hindi (`hi`). This adapter is YouTube-only. It does not pretend to search TikTok or Instagram; those require separate authorized access paths. Search results are inspiration/discovery candidates only and remain unverified for reuse. The rights gate continues to block source-footage processing unless documented reuse rights are verified.

## Original concept brief generator

`clipping_factory/original_brief.py` converts a discovered metadata candidate into a new story seed. It classifies broad horror motifs and produces an original multilingual concept brief for Italian, English, German, and Hindi. It carries an optional `Inspired by @handle` credit when creator metadata is available.

The current generator selects one of seven independently authored story families from broad metadata motifs: forbidden rule, identity mystery, time anomaly, haunted place, creature threat, town secret, or psychological mystery. Each family has authored Italian, English, German, and Hindi seed text. This is deterministic template selection, not an LLM, not dynamic translation, and not a complete screenplay. Human review is still needed to ensure the new story is sufficiently distinct and that any attribution is accurate. The inspiration credit does not grant reuse rights.


## Combinatorial story outline engine

`clipping_factory/story_builder.py` adds a deterministic six-beat outline builder in Italian, English, German, and Hindi. It combines separately authored protagonist, location, clue, escalation, confrontation, and ending choices. The detected broad horror motif also selects a localized central rule (for example, a time loop removes memories, while a creature approaches only when unseen).

A `variation_seed` lets the caller request reproducible alternate combinations without copying source dialogue, characters, scenes, or plot. The same source URL, motif, and seed produce the same outline; a different seed can produce another combination.

This is a combinatorial template engine with authored text, **not** an LLM, not a fully written screenplay, not a translation model, and not a guarantee of literary quality. It does not generate final 3D assets, shot-level camera directions, dialogue timing, audio, or an MP4. Human review remains necessary before production.


## Story engine hardening (ML experiment)

The isolated `experiment/ai-clipping-factory-story-engine-ml` branch adds:
- Italian, German, and Hindi keywords alongside English for the seven broad motif classes. Classification remains a lightweight keyword heuristic; it is not semantic language understanding and may still misclassify ambiguous titles.
- A motif-specific threat mechanic in each locale, so the central danger is selected from the detected story family rather than independently from an unrelated generic list.
- Independent deterministic hash slots for protagonist, setting, clue, escalation, confrontation, and ending. This avoids reusing the same digest bytes for unrelated choices while keeping the four translations aligned to the same selection indices.
- Inspiration credit propagated into the outline and every localized payload. Credit is metadata for a later caption/publishing stage, not a rights grant.
- Validation for non-empty variation seeds with a 128-character limit.

The outline remains a compact six-beat template assembly, not a finished screenplay or generative AI model. The motif classifier is heuristic, and the localized strings require editorial review before public release.


The ML hardening pass also makes the central twist motif-specific, rather than selecting a generic reveal that could contradict the threat mechanic. For example, a creature story now resolves around the creature's own motive; a time-anomaly story resolves through the established time loop. The classifier remains a keyword heuristic and the outline remains a template-based draft, so a human editorial pass is still required.


## Long-form Horror Story Director v1

The isolated `experiment/horror-story-director-v1` branch adds `clipping_factory/horror_story_director.py`. It expands the motif-aware outline into an 18-scene screenplay in Italian, English, German, or Hindi. Each scene includes narrator text, a separately attributed dialogue line, estimated scene timing, a Roblox-like 3D visual prompt, camera direction, character action, emotion, lighting, sound cues, and a continuity lock.

The default target is 240–300 seconds. The duration is calculated from script word counts and locale-specific speaking-rate estimates; it is **not** measured from generated audio. The builder refuses a script whose estimate falls outside four to five minutes. A later voice-first step must synthesize speech, measure actual duration, retime scenes, and generate word-level subtitle timestamps.

Run it with a JSON metadata candidate:

```bash
python -m clipping_factory.horror_story_director \
  --candidate candidate.json --language en --seed episode-001 \
  --output output/episode-en.json
```

This module is a deterministic authored-template director, not an LLM or a finished video engine. It does not synthesize voices, render animation, produce an MP4, or publish. Scene text and Hindi/German localization require editorial review. The visual prompts are renderer-neutral planning directions and still need translation into executable animation commands.
