# Nightmare Factory — Claude Code instructions

## Project goal
Build an original multilingual horror-video production system. Visual quality matters more than pretending a pipeline is complete.

## Non-negotiable constraints
- Work only on the current isolated experiment branch unless the owner explicitly authorizes otherwise.
- Never modify or merge into main without explicit approval.
- No paid APIs, cloud GPUs, subscriptions, purchased credits, paid runners or automatic renewals.
- Do not scrape consumer websites, collect passwords, bypass age/region eligibility or automate unsupported browser workflows.
- Do not use Colab or Kaggle as unattended rendering infrastructure. Kaggle staff explicitly discourages Blender/rendering workloads on its free compute; Colab free compute is restricted, dynamic and interactive.
- Do not enable social publishing or upload anything publicly.
- Never report a render as successful without checking the actual output file, duration, frame rate, dimensions and representative frames.
- Distinguish tests that passed from tests that have merely been written.
- Be honest when the iPhone-only / €0 constraint blocks a task.

## Creative direction
Use original cinematic 3D horror, not Roblox imitation, emoji compositions, slideshows or static images with simple zooms. See docs/CLAUDE_BLENDER_CINEMATIC_WORKFLOW.md for the first-shot brief and acceptance criteria.

## Tool roles
- Claude Code: code authoring, repository analysis, Blender Python scripting, test execution and debugging.
- Blender: actual 3D scene construction, character animation, lighting, camera and rendering.
- FFmpeg: final assembly, sound mix, subtitles and encoding.
- HyperFrames: finishing overlays only, not primary visual generation.

Claude is not itself a 3D renderer. Do not describe code generation as video generation.

## Before editing
1. Read docs/NO_PC_ARCHITECTURE_DECISION.md, docs/FREE_CLOUD_RENDERING_AUDIT.md and docs/CLAUDE_BLENDER_CINEMATIC_WORKFLOW.md.
2. Inspect existing renderer code and workflows before replacing anything.
3. Propose the smallest testable change.
4. Preserve current working paths and avoid broad rewrites.

## Quality gate
The first meaningful visual milestone is one 6–8 second 9:16 shot with continuous 24 fps animation, a coherent environment, a consistent character and entity, motivated lighting, an intentional camera move and separately delivered sound. Inspect beginning, middle and end frames. Do not build another four-minute prototype until this gate passes.

## Reporting
At the end, list exact files changed, commit/branch, tests actually run and their outcomes, render artifact and measured render time. Explicitly list unresolved blockers. Never claim cinematic quality without evidence.
