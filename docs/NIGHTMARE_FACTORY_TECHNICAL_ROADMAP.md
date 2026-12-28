# Nightmare Factory — technical roadmap

**Status:** planning baseline, 28 December 2026  
**Branch:** `experiment/nightmare-factory-roadmap`  
**Cost policy:** €0 recurring spend until the user explicitly approves a change.  
**Protected branch:** `main` is not modified or merged by this roadmap.

## Product target

Build an iPhone-operated, autonomous horror-video production and publishing system. The intended steady-state schedule remains:

- Four independent language groups: Italian, English, German and Hindi.
- Per language, per day: one original 4–5 minute YouTube story and two original Shorts.
- Reuse each language's two Shorts on TikTok and Instagram Reels.
- Long-form stories must be separate stories, not compilations or extensions of that day's Shorts.
- Publishing should eventually run without per-video approval, with a dashboard-level pause and configuration control.

This is the target architecture, not a claim that the current repository can already sustain 28 daily posts.

## Hard constraints

1. No paid API, paid hosting, subscription, GPU rental, credit top-up, purchase or recurring expense without explicit user approval.
2. Do not rely on welcome credits, trials, expiring promotions or daily promotional credits for the production path.
3. Do not call a limited free quota "unlimited". A third-party provider qualifies for production only if its current terms, automation permissions, commercial rights and capacity are documented.
4. Work only on isolated experiment branches. Never modify or merge `main` without explicit consent.
5. No scraping, policy bypass, unattended use of interactive notebook services where prohibited, or storing credentials in source code.
6. A successful CI job is not a visual-quality pass. MP4s must be downloaded, probed and visually inspected before acceptance.
7. Keep stories, voice, shot planning, rendering, assembly, QA and publishing modular and restartable.

## Current baseline and known limitations

- The repository already has story/manifest generation, multilingual support, Blender scene scripts, FFmpeg-based assembly and GitHub Actions orchestration.
- A previous CPU-rendered horror prototype ran at approximately 3.8 fps on the tested software-rendering runner. This is too slow to assume production throughput.
- Roblox Shorts Engine produced a real short prototype, but its visuals and shot variety were not accepted as the target quality.
- Prompt-only improvements cannot repair a renderer whose actual scene/animation capabilities are insufficient.
- Standard GitHub-hosted runners are useful for orchestration, tests and lightweight CPU work; they do not provide a guaranteed free GPU.
- The free-cloud audit rejects Kaggle as a Blender-rendering production backend based on its published/staff guidance, and treats Colab/ZeroGPU as quota- or policy-limited experiments rather than unattended infrastructure.
- SheepIt is a possible collaborative Blender-rendering experiment, but it does not promise queue times, throughput or unlimited capacity. Do not make it a critical dependency until a complete permitted test proves otherwise.

## Architecture direction

Use GitHub as the control plane, not as an assumed unlimited render farm.

```text
iPhone dashboard / settings
          |
          v
GitHub Actions — orchestration, queues, retry, audit trail
          |
          +--> Story engine — 12 independent stories/day
          |
          +--> Voice/audio — narration, ambience, SFX, measured timings
          |
          +--> Cinematic director — shot list, continuity, camera, action
          |
          +--> Render adapter (provider-neutral VisualJob contract)
          |       |
          |       +--> Local Blender workstation later, after reinvestment
          |       +--> SheepIt only if terms and throughput pass a test
          |       +--> Other provider only after free/permission gates pass
          |
          +--> FFmpeg assembly — edit, sound mix, subtitles, platform encodes
          |
          +--> QA — duration, audio, captions, frame inspection, policy checks
          |
          +--> Publishing adapter — only after platform API/terms and credentials are validated
```

The renderer adapter must expose a provider-neutral job format: project/scene package, asset manifest, frame range, resolution, FPS, output format, job ID, status, logs and output artifact. The pipeline must not hard-code a single cloud vendor.

## Roadmap and acceptance gates

### Phase 0 — Freeze the cost and quality rules

- Keep the zero-cost strategy and free-cloud audit as controlling documents.
- Record every provider's quota, session limits, automation rules, commercial rights and expiry conditions.
- Reject any provider that needs paid credits or a card-backed fallback for the intended job.
- Keep production credentials out of Git and do not enable paid billing.

**Exit gate:** each candidate is classified as production-eligible, experiment-only or rejected, with evidence.

### Phase 1 — Prove one cinematic shot

**Next renderer to test: `anim-studio` (Blender-based headless shot pipeline).**

Why this is next:
- It is already in the repository's reviewed external shortlist.
- It provides a more structured scene/shot pipeline than the earlier primitive procedural tests.
- It can be compared against the current Blender renderer without committing to a cloud vendor.
- It is an actual 3D renderer workflow, not an image slideshow or a prompt-only video generator.

Test plan:
1. Use a fresh isolated branch based on the current roadmap branch.
2. Pin the reviewed upstream revision and inspect its license, dependencies and asset requirements before executing it.
3. Create one 6–8 second vertical horror shot: one rigged character, a doorway silhouette, one prop interaction, a continuous camera move and visible character acting.
4. Use only assets with verified licenses that permit the intended use; if no suitable asset is available at €0, document the blocker rather than silently substituting primitive parts.
5. Render with the available standard CPU runner as a feasibility baseline. Do not assume Kaggle/Colab GPU access is permitted or permanent.
6. Capture beginning, middle and ending frames; save Blender version, CPU/RAM, render time, FPS, dimensions, logs and artifact checksum.
7. Compare with the current renderer on the same creative brief.

Acceptance:
- A real MP4 exists and passes ffprobe checks.
- Continuous animation at 24 fps output, with no still-image slideshow or repeated-frame trick.
- Character, silhouette, prop and camera motion remain coherent throughout.
- No visible intersections, floating props, clipping, broken rigging or off-screen dialogue.
- The first/middle/last frames are inspected by a human.
- Render time and memory use are measured, not estimated.

**Decision:** adopt anim-studio only if it materially improves visual quality and can run reproducibly within the available no-cost environment. Otherwise retain it as rejected/experimental and test the next candidate; do not merge it into the production path.

### Phase 2 — Build a reusable visual production pipeline

Only after Phase 1 passes:
- Create reusable character rigs, expression sets, walk/run/talk/turn/interaction cycles.
- Build a small consistent environment library: bedroom, street, school, corridor, town square and interiors.
- Drive camera/action/lighting from the cinematic shot manifest.
- Generate voice first, then align shots and word-level captions to measured audio.
- Add sound design as separate stems and mix only in the assembly stage.
- Inspect representative frames for every shot and run automated geometry/audio/timeline checks.

**Exit gate:** one complete short story with consistent characters, varied shots, clean animation, measured narration timing, captions and final MP4 passes visual review.

### Phase 3 — Validate long-form economics and reliability

- Produce one independent 4–5 minute story in one language.
- Measure render time, retries, storage, output size and total workflow duration.
- Test resumable shot rendering and recovery from failed jobs.
- Calculate real cost per finished video (including compute and storage); target €0 recurring spend.
- Do not scale to all four languages until a complete long-form run is stable.

**Exit gate:** repeated successful long-form runs, not a single lucky render, with no hidden paid dependency.

### Phase 4 — Controlled publishing pilot

- Validate the official publishing interfaces and current terms for YouTube, TikTok and Instagram.
- Keep tokens in GitHub Secrets or an approved secret manager; never commit them.
- Start with one language group and one account set.
- Add duplicate detection, scheduling, retry handling, upload-state tracking and a pause switch.
- Only then expand to the remaining language groups and profiles.

**Exit gate:** successful, compliant, repeatable publishing with a user-controlled global pause. No automatic publishing is enabled by this document.

### Phase 5 — Reinvest and scale

Only after channel revenue exists:
1. Preserve a cash reserve.
2. Propose a specific PC/GPU budget and expected throughput improvement.
3. Obtain the user's explicit approval before any purchase or subscription.
4. Move repeatable Blender rendering and open-source inference to user-controlled hardware.
5. Re-measure cost per published video and scale only when quality and reliability remain stable.

## Candidate disposition

| Candidate | Current role | Production decision |
|---|---|---|
| GitHub Actions standard runner | Orchestration, tests, lightweight CPU tasks, FFmpeg | Keep; not an unlimited GPU |
| Current Blender procedural renderer | Baseline and comparison target | Keep for experiments; visual quality/throughput not yet accepted |
| `anim-studio` | Next controlled renderer proof | Test next; no integration until MP4 passes QA |
| SheepIt | Optional collaborative Blender render test | Experimental only; queue/capacity not guaranteed |
| Kaggle | Free notebook GPU | Do not use for Blender rendering based on current platform guidance |
| Google Colab | Interactive experiments | Not a production worker or unattended dependency |
| Hugging Face ZeroGPU | Small model inference experiments | Quota-limited; not a full-video render backend |
| JANCTION | Temporary introductory credits | Reject as a core backend; not permanently free |
| Dreamina / PixVerse / Flow | Manual visual experiments | Not core dependencies without verified API, rights, automation permission and durable free quota |

## Immediate next actions

1. Create `experiment/anim-studio-renderer-proof` from this roadmap branch.
2. Audit upstream source, pinned revision, license, dependencies and asset download paths.
3. Implement a minimal 6–8 second scene proof only; do not alter the story engine or main workflow.
4. Run CI, retrieve the artifact and inspect the actual MP4 and representative frames.
5. Publish a pass/fail report with measured render time and limitations.
6. Decide whether to proceed, revise or reject before any integration.

## Honest status

This roadmap does not claim that unlimited third-party free compute exists. The long-term path to predictable high-volume rendering is likely user-controlled hardware funded by channel revenue. Until then, the first goal is a small, visually convincing and reproducible proof using only permitted resources at €0.
