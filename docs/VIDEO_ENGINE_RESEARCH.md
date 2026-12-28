# Visual engine research — December 28, 2026

This is a research shortlist, not an integration. Nothing here changes the production renderer or enables paid services.

## Findings

| Candidate | What it actually does | Strength for horror | Cost / hardware reality | Decision |
|---|---|---|---|---|
| [ComfyUI](https://github.com/Comfy-Org/ComfyUI) | Local node-graph runtime and API/orchestration layer for image, video, audio and 3D models. | Best modular hub: can chain reference images, image-to-video, control, interpolation, upscaling and audio workflows. | Software is free/open source; model weights and execution still need storage and suitable GPU. It does not magically provide free hosted inference. | **Use as orchestration target**, not the visual model itself. |
| [LTX-2.5](https://github.com/Lightricks/LTX-2) | Newer audio-video generation model with text/image-to-video, keyframes, retakes and synchronized audio/video. | Most promising single-model candidate for short cinematic shots with sound. | Repo code Apache-2.0, but weights use LTX-2.x Community License. Quick-start weights are about 66 GiB; standard config recommends 80GB+ VRAM, with a 32GB low-VRAM path requiring optimizations. Not realistic on GitHub-hosted CPU runners. | **Top quality candidate**, but hardware gate before any integration. |
| [Wan 2.2](https://github.com/Wan-Video/Wan2.2) | Open video generation family. Includes 5B hybrid TI2V and larger A14B models. | Strong cinematic aesthetics and motion; image-to-video can animate a designed keyframe. | The 5B model targets consumer GPUs such as RTX 4090; A14B 720p text-to-video docs state at least 80GB VRAM. Not a free cloud runtime. | **Second model to benchmark** if hardware is available. |
| [Blender](https://www.blender.org/) + existing [anim-studio](https://github.com/DvaitAI-tech/anim-studio) | Deterministic 3D scene, rig, camera, lighting and prop animation. | Better control and repeatability for recurring characters, creature design and story continuity; less photorealistic without good assets and animation. | Free software; render time and GPU/CPU resources remain real costs. Existing project already has this candidate pinned on another branch. | **Fallback / continuity route**, not a substitute for generative video quality. |
| [HyperFrames](https://github.com/) (current experiment) | HTML/CSS/GSAP composition and encoding. | Useful for titles, captions, overlays and final motion graphics. | Fast on our tests, but cannot create realistic scene content by itself. | **Keep only as finishing/compositing layer**, not primary scene generator. |

## Important evidence

- ComfyUI's current README lists support for video families including Wan 2.1/2.2, LTX Video, HunyuanVideo and others, plus audio and 3D workflows. See the upstream README.
- LTX-2's repository identifies LTX-2.5 as the recommended model, lists audio/video pipelines, and separates Apache-2.0 code licensing from the Community License for model weights.
- The LTX-2.5 quick-start download set is approximately 66 GiB; the trainer documentation recommends 80GB+ NVIDIA VRAM for standard settings and describes a lower-VRAM 32GB route.
- Wan 2.2's documentation says its A14B 720p single-GPU route needs at least 80GB VRAM; its 5B hybrid model is the more plausible consumer-GPU candidate.
- Therefore, none of these diffusion models should be shoved into the current GitHub Actions CPU workflow and expected to render quickly or reliably.

## Recommended architecture

1. Story engine writes a shot list with one visual anchor/reference per scene.
2. Generate or select a strong still/keyframe for each shot, preserving character and creature references.
3. Animate each approved keyframe into a short 4–8 second clip with LTX-2.5 or Wan 2.2, depending on measured hardware and visual quality.
4. Use Blender only for shots requiring deterministic character/prop blocking or repeatable camera movement.
5. Generate narration and ambience/SFX as separate parallel tasks; do not make a video model responsible for all audio unless its synchronized audio is demonstrably better.
6. Assemble clips, narration, music, SFX and captions with FFmpeg; HyperFrames may add overlays/titles.

## Test plan — before integration

- Do not render a four-minute episode. Produce one 6–10 second vertical horror shot.
- Use the same prompt, reference image, duration and resolution for each candidate.
- Record cold-start time, render time, peak VRAM, RAM, artifact size and failure reason.
- Review the actual MP4 for subject consistency, believable motion, camera movement, flicker/artifacts and temporal coherence.
- Compare on the same hardware. A model that cannot run on available hardware is not a valid candidate regardless of benchmark quality.
- Require explicit visual approval before promoting any engine to the long-form pipeline.

## Cost and licensing guardrails

- No paid APIs, cloud inference, hosted GPUs, subscriptions or automatic renewals are authorized.
- GitHub Actions CPU time is not a replacement for a GPU. Do not silently use paid GitHub larger runners or third-party GPU endpoints.
- Check each model's separate weight license and commercial-use conditions before publishing monetized videos. "Open source code" does not automatically mean unrestricted model weights.
- Keep all experiments on isolated branches. Do not merge to main or alter the existing publishing behavior without explicit approval.

## Current decision

**Do not integrate another renderer yet.** The next valid engineering step is a hardware inventory and a single-shot benchmark. If no suitable local GPU is available and the zero-euro rule remains strict, use a designed still/keyframe plus controlled camera/2.5D animation as a deliberate fallback rather than pretending a large diffusion model can run cheaply on GitHub Actions.
