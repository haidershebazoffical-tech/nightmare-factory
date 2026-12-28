# Claude + Blender cinematic workflow

## Creative direction

Use the *production method* behind procedural 3D short-form videos: an AI coding agent plans and writes scene logic; Blender constructs, animates and renders the 3D scene. Nightmare Factory must use its own horror identity, stories, characters and environments. Do not reproduce another creator's characters, script, dialogue, shots or assets.

Target look: grounded cinematic 3D horror, not Roblox, emoji slides, flat cards or a sequence of stills with zooms.

## Responsibility split

- **Story engine:** original story, dialogue, beats, language and continuity IDs.
- **Claude Code (optional authoring agent):** inspect this repository, propose a shot plan, write/revise Blender Python, run validation and tests, explain render failures. It is not the renderer and does not create 3D pixels by itself.
- **Blender:** geometry, rigs, materials, physically motivated lighting, camera lenses, depth of field, keyframes and actual frame rendering.
- **Audio pipeline:** narration, room tone, ambience, impacts and designed sound cues as separate tracks.
- **FFmpeg:** assemble rendered shots, mix audio, captions and final platform encodes.
- **HyperFrames:** optional titles/captions/graphic overlays only; never use it to fake the primary 3D footage.

## First proof, not another long-form render

Build one 6–8 second vertical shot before attempting a full episode.

Required shot concept: a frightened person in a believable bedroom at night notices a tall, human-shaped silhouette in the doorway. The silhouette must remain visually consistent while the camera slowly pushes in. The person reacts with a restrained head turn and breathing movement; a practical light flickers once; the silhouette advances slightly near the end.

### Visual acceptance criteria

1. A real 3D environment with floor, walls, doorway, furniture and coherent scale.
2. A reusable human character asset with a proper armature/rig or a documented asset-based substitute. Avoid disconnected primitive body parts as the final character.
3. A distinct shadow entity with stable proportions and silhouette across frames.
4. Continuous animation at 24 fps minimum; no slideshow, repeated stills, abrupt pose jumps or frozen subjects.
5. Camera move has eased motion and deliberate composition; subject and entity stay readable in the vertical safe area.
6. Three-point/practical motivated lighting, controlled shadows, atmospheric depth and restrained color grade.
7. Rendered frames must be inspected at the beginning, middle and end; a successful process exit alone is not a quality pass.
8. Sound is a separate deliverable: room tone, low ambience, one synchronized light/effect cue and narration placeholder. Do not bake synthetic silence into the video.
9. Keep captions out of the 3D render; add them later in the assembly stage.
10. Record render duration, Blender version, CPU/RAM use, resolution, frame rate and output size.

### Technical gate

- First proof: 6–8 seconds, 9:16, 540x960 or 720x1280, 24 fps.
- Prefer an existing properly licensed rigged character and environment assets over procedural primitive people.
- Store asset source, exact license, attribution requirement and version in an asset manifest. Reject unknown or non-commercial licenses.
- Keep generated files/artifacts out of git; use workflow artifacts.
- Do not install paid assets, use paid APIs, buy credits, enable paid runners or create subscriptions.
- Standard GitHub Actions runners are CPU-only for this project. A CPU render is an engineering proof, not a promise of cinematic throughput or 24/7 production.
- No workflow may publish to social accounts or change `main`.

## Claude Code working brief

When using Claude Code on this repository, give it this task:

> Read `CLAUDE.md`, `docs/NO_PC_ARCHITECTURE_DECISION.md`, `docs/VIDEO_ENGINE_RESEARCH.md`, and this document. Work only on `experiment/renderer-comparison`. Audit the current Blender renderer and identify why its character animation and visual quality look primitive. Design one 6–8 second cinematic 3D horror proof using a properly licensed rigged character asset if one can be obtained without payment and without violating usage terms. Implement only what can be verified. Do not use paid APIs, paid cloud GPUs, subscription services, browser scraping or credential collection. Do not modify `main), do not merge, and do not publish. Run tests and the short render, inspect representative frames, report actual timing and limitations. If the machine has no Blender installation or no suitable asset, stop and document the blocker rather than claiming success.

## Current decision

The project is not yet using Claude Code as an autonomous production dependency. It is an optional coding/directing assistant. The Blender script and render workflow remain the executable production components. With the current iPhone-only and €0/month constraints, a reliable always-on cinematic GPU renderer is still unproven.
