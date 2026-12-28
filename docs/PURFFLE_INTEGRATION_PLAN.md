# PurffleShorts integration plan

Status: discovery and integration scaffold only. No upstream source code has been copied yet.

## Protected branches

- Production baseline: `main` (must remain unchanged during this work).
- Point-in-time safety branch: `backup/pre-purffle-integration-2026-12-28`.
- Integration work: `integration/purffle-shorts`.

All integration changes must stay on `integration/purffle-shorts` until reviewed and tested. Do not merge automatically.

## Upstream project reviewed

- Repository: https://github.com/Chamanrajragu/purffle-shorts
- Upstream branch: `main`
- Reviewed upstream commit: `a9a82460ab2f2612f94b15cc9e3badc44b2233e8`
- License file: MIT, copyright Purffle (2025). If code is copied or adapted, preserve the copyright and license notice and include the upstream license in the distribution.

## What appears reusable

Based on inspection of the upstream README and source modules:

- Script generation, script review, topic selection and multilingual localization: `purffle_shorts/script.py`, `pipeline.py`.
- Speech, captions, timing, sound effects and FFmpeg rendering: pipeline modules and settings in `config.py`.
- Web Studio and autopilot/scheduling: upstream Studio and `autopilot.py` modules.
- Publishing adapters: `crosspost.py`, with YouTube handled separately.
- Language codes include Italian (`it`), English (`en`), German (`de`) and Hindi (`hi`).

## Important mismatches and constraints

1. Upstream is primarily a 9:16 Shorts/Reels generator using stock footage, images or supplied background video. It is not a procedural 3D horror engine.
2. Its configured target duration is constrained to 15–170 seconds. Nightmare Factory's 4–5 minute YouTube stories need a separate long-form path or an upstream change that is tested.
3. Upstream `also_languages` translates the same script/footage. Nightmare Factory needs separately generated, original stories for each language and must not use translated copies as substitutes.
4. TikTok publishing currently routes through Upload-Post; upstream documentation says its free tier does not include TikTok. Do not assume the 12-account publishing plan is free.
5. Instagram has a direct official API route; other relay publishing and account permissions require real account setup and testing. YouTube publishing requires its own credentials/quota handling.
6. Edge TTS and some other components may be free to use, but hosted LLMs, image services, relays, compute and always-on hosting may incur costs. No paid service or credential should be enabled without explicit user approval.
7. Upstream dependencies, API behavior, security posture, and actual end-to-end publishing have not yet been independently tested in this repository.

## Intended architecture

Keep Nightmare Factory as the orchestrator and 3D horror renderer. Integrate selected PurffleShorts components behind adapters rather than replacing the existing project wholesale:

- Preserve `story_engine.py` for the independent horror-story generation requirement, extending it only where tests show a gap.
- Preserve Blender scene generation and the existing 3D rendering path.
- Evaluate reuse of speech/audio/caption/rendering components after dependency and API compatibility checks.
- Evaluate the Studio/autopilot as a separate subsystem; do not expose credentials in the browser or commit secrets.
- Add an orchestration layer that creates 3 independent stories per language/day (one 4–5 minute YouTube story plus two Shorts), for four languages, and routes the Shorts to the corresponding YouTube Shorts, TikTok and Instagram accounts.
- Keep publishing disabled by default until platform permissions, privacy settings, quotas, retry behavior and account mapping are tested.

## Next implementation sequence

1. Import a pinned upstream snapshot into an isolated vendor directory or integration package, including its MIT license and copyright notice.
2. Review dependency conflicts with Nightmare Factory and identify the minimal reusable modules.
3. Add adapters and tests for language selection, story independence, duration rules, audio/caption rendering and publishing dry-run.
4. Run a small local/CI render test before attempting full video generation.
5. Test publishing with private/unlisted or draft modes where supported; never publish publicly during integration tests.
6. Only propose merging to `main` after the user reviews the diff and the tests pass.

## Non-goals for this stage

- No changes to `main`.
- No public posts or social account connections.
- No paid APIs, subscriptions, hosting, or relay services.
- No claim that the final system can run 24/7 at zero cost.


## Integration milestone — audio and captions

- Imported PurffleShorts 3.1.0 source is isolated under `vendor/purffle_shorts/`.
- `nightmare_audio.py` is the narrow adapter boundary for the upstream SFX synthesizer and word-caption timing utilities.
- `video_renderer.py` now mixes a separate Purffle-generated effects track into both the Blender-frame and still-image render paths.
- `mvp_renderer.py` uses the same effects track and word-timed caption generation.
- Existing Nightmare Factory Edge TTS voice selection and original story manifests remain authoritative; no upstream LLM, translation, publishing, or credential paths are enabled.
- New tests cover effects WAV generation and word-timed caption offsets.
- CI is being rerun against the updated draft PR. No rendered MP4 has been produced by this integration commit yet.
