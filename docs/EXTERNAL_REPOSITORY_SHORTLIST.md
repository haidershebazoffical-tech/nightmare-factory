# External repository shortlist for Nightmare Factory

These projects are pinned as Git submodules on the isolated `integration/purffle-shorts` branch. They are **not merged into `main`**, not installed as runtime dependencies, and none of their code or models is executed automatically.

## Selected repositories

| Repository | Role in Nightmare Factory | Decision / constraints |
|---|---|---|
| [3D Stickman Animation](https://github.com/Clara-Vale-Studio/3d-stickman-animation) | Storyboard beats, shot planning, Blender scene/film structure, word-timed captions, sound and render QA. | Useful production workflow and fallback stylized visual route. Its stickman aesthetic is not the target horror look; adapt the workflow, not its default style. Apache-2.0. |
| [Blender Procedural Animation Skill](https://github.com/remi-kailli/blender-procedural-animation-skill) | Character rigging, acting, golden poses, overlap, hands/contacts, camera staging, look development and independent quality gates. | Highest-value animation craft/QA reference. Use its prove-early and review gates before rendering full episodes. MIT. |
| [anim-studio](https://github.com/DvaitAI-tech/anim-studio) | A more complete headless Blender pipeline: scene YAML, rigged characters, shot rendering, voice timing and muxing. | Strong candidate for a controlled renderer prototype. Requires Blender 4.5+, GPU preferred, separate Python environments and external character assets; lip-sync is still WIP in the documented subprocess path. MIT. |
| [OpenKatana](https://github.com/rk0neki/OpenKatana) | Finishing/editing: timeline, transitions, camera motion, typography, compositing effects, audio and encoding. | Candidate for a later post-production stage, not a replacement for the 3D scene renderer. Separate ComfyUI/Studio/CLI stack; Apache-2.0. |
| [UniMate-B3D](https://github.com/nopeburger/UniMate-B3D) | Prompt-driven skeletal motion for an already-rigged human or creature character in Blender. | Optional motion-generation experiment only. Windows + NVIDIA/CUDA setup, roughly 2.2 GB model downloads, rig constraints; not suitable for current CPU GitHub Actions rendering. MIT. |

## Deliberately not added

- [Screenplay-to-Blender Pre-vis](https://github.com/nishit47/Blender-Pre-vis-Pipeline---Screenplay-to-Animatic): useful camera-planning ideas, but depends on an LLM API key, separately downloaded ~200 MB asset library and a human review stage. Its own README lists no audio and no runtime physics/IK.
- [Animato](https://github.com/otdnnc/Animato): potentially interesting local rig animation, but a clear repository license was not verified. Do not vendor or adapt its code until licensing is clarified.
- Small or incomplete demo repositories that duplicate existing scene generation without a proven quality advantage are excluded.

## Integration order

1. **Quality workflow first:** adopt the procedural animation skill's brief → blockout → hero-shot proof → animation review → final render gates. Keep explicit visual QA; a passing Python test is not proof of good motion.
2. **Renderer proof:** build one 5–10 second horror shot using anim-studio's scene/shot pipeline, with one rigged character, a prop interaction and a moving camera. Compare its actual MP4 against the current MVP before selecting it.
3. **Motion experiment:** only if the rigged character proof needs better acting, test UniMate on a suitable local NVIDIA machine. Keep this optional and out of default CI.
4. **Finishing:** evaluate OpenKatana only after a stable rendered sequence exists; use it for edit, transitions, sound and typography if it improves the result.
5. Keep 3D Stickman as a storyboard/shot-planning and lightweight fallback workflow, not the main horror look.

## Cost, privacy and safety boundaries

- No paid APIs, cloud rendering, hosted model services, publishing credentials or social uploads are enabled by this shortlist.
- Model weights, character assets and external services are not bundled. Their downloads, hardware requirements and licenses must be reviewed separately.
- The 3D Stickman voice step uses Edge TTS online; narration text is sent to Microsoft's speech service if that step is run. Do not run it without an explicit decision.
- Keep Nightmare Factory's independent story-per-language requirement and separate long-form story requirement. Do not use a translation-only pipeline as a substitute for original stories.
- Preserve each upstream license and attribution if code is later copied or adapted.
- Submodules are pinned to specific upstream commits so updates are deliberate and reviewable.

## Pinned upstream revisions

- 3D Stickman Animation: `e57530f64002f8f428954066402c9877bff1b0db`
- Blender Procedural Animation Skill: `16b6356e1cfce6bfeaebd9803567fe7d3910c2fa`
- anim-studio: `58c258f674788360ed855eceb0cfdbedfff7a65b`
- OpenKatana: `3f8237979c52585725fe597894426c18ed1c7347`
- UniMate-B3D: `afdaee78e047c2db1e7f95e4fcbb3c5e38f52f90`

## Checkout

Use `git clone --recurse-submodules` when cloning the repository. For an existing checkout, use `git submodule update --init --recursive`. The external repositories remain separate projects under `vendor/external/`.
