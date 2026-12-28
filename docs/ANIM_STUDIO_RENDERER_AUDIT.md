# anim-studio renderer audit

**Reviewed:** 28 December 2026  
**Upstream:** https://github.com/DvaitAI-tech/anim-studio  
**Reviewed upstream license:** MIT for repository code/docs only  
**Pinned revision previously shortlisted:** `58c258f674788360ed855eceb0cfdbedfff7a65b`  
**Status:** candidate approved for a constrained proof only; not integrated.

## What it actually provides

- Headless Blender 4.5+ scene and shot rendering.
- YAML-driven scene orchestration.
- Rigged character support, body animation clips and camera shot grammar.
- Per-line voice synthesis, measured line durations, subtitles and FFmpeg assembly.
- A subprocess pipeline for rigged body-motion characters.
- A separate live-MCP pipeline for simple talking-head characters with amplitude-based mouth movement.

The upstream README identifies its current state as M2. The subprocess pipeline has no lip-sync yet (M3 is work in progress). The live-MCP path has amplitude mouth movement, but uses its own primitive characters and one fixed two-shot camera; this is not phoneme-accurate lip-sync.

## Positive fit

- It is a real 3D Blender renderer, not a slideshow or image-to-video wrapper.
- It has a more explicit scene/shot structure than our earlier ad hoc scene scripts.
- It supports character motion clips and camera movement.
- Its code license is MIT.
- Its documentation explains useful Blender 4.4+ action-slot and animation-timeline pitfalls.

## Risks and blockers

1. **Hardware:** upstream prefers NVIDIA CUDA/OptiX; EEVEE can work on modest hardware, but no guaranteed GPU exists on the standard GitHub runner. CPU feasibility must be measured.
2. **Assets are not bundled:** character, animation, HDRI and world files must be downloaded separately. Each exact asset license and commercial-use permission must be checked before use.
3. **Voice dependencies are heavy:** upstream describes two separate Python environments because Orpheus and dots.tts do not co-install cleanly. The full voice stack is not appropriate for the first renderer-only proof.
4. **Lip-sync gap:** the normal subprocess route does not provide lip-sync yet.
5. **Style gap:** the included Quaternius/VRM assets are not automatically the blocky Roblox-like style requested. We must test whether a suitable licensed character can be adapted without losing the target look.
6. **Small upstream project:** the repository is early-stage and has a small public contributor footprint. Pin the exact revision and avoid depending on unreviewed updates.
7. **No production performance guarantee:** no documented free compute quota is supplied by this repository. It is software, not a render farm.

## Test scope

Do not run the full voice pipeline or download large model weights for the first test.

1. Clone the pinned upstream revision in an isolated GitHub Actions workflow.
2. Install a Blender 4.5+ build and FFmpeg from permitted public distributions.
3. Obtain one small, clearly licensed rigged GLB with an included animation clip; record the source URL and license in the artifact report. If this cannot be done without unclear terms, stop.
4. Run the upstream M0 single-model renderer for a 6-second 9:16 proof.
5. If M0 does not support a vertical aspect or a usable animation clip, do not patch around it silently; document the exact blocker.
6. Probe the MP4 with ffprobe and inspect beginning, middle and end frames.
7. Record Blender version, runner CPU/RAM, frame rate, resolution, render duration, output size and any QA failures.

## Pass criteria

- Actual MP4 output, 6 seconds, 9:16, 24 fps or higher.
- A visibly animated, rigged character, not a static model or a camera-only zoom.
- Coherent camera motion and a readable horror composition.
- No obvious rig deformation, clipping, floor intersection or frozen frames.
- All assets have verified commercial-use rights.
- The run succeeds without paid services, secrets, trials or credit-based APIs.
- The measured runtime is reported honestly; a CPU proof is not evidence of production-scale throughput.

## Decision rule

If the constrained proof passes, compare it with the current renderer on the same brief and consider a separate full-scene test. If it fails any core visual, licensing or reproducibility gate, reject it without integrating its code. Do not merge this branch or alter `main`.

## Sources

- Upstream README and current status: https://github.com/DvaitAI-tech/anim-studio
- Upstream architecture: https://github.com/DvaitAI-tech/anim-studio/blob/main/docs/ARCHITECTURE.md
- Character pipeline and asset baking: https://github.com/DvaitAI-tech/anim-studio/blob/main/docs/CHARACTER_PIPELINE.md
- Blender: https://www.blender.org/


## Headless runner dependency follow-up

The first isolated M0 CI attempt reached Blender 4.5.3 and imported the CC BY 4.0 CesiumMan GLB, but Blender aborted because the GitHub runner lacked `libEGL.so.1`. The workflow now installs Mesa/EGL runtime libraries and sets software/surfaceless rendering variables for the retry. This is an environment correction only; no successful MP4 is claimed until the artifact is probed and visually inspected.
