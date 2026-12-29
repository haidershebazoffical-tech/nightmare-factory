# Blender Blocky 3D Shot Proof

## Goal

Test a different visual route after the earlier procedural Three.js clips failed the visual target. This proof uses Blender's real 3D scene graph and Eevee Next, with an original hand-built blocky character and environment. It is not a slideshow or a sequence of generated stills.

## Shot design

- Source scene: first scene of the already generated original English episode "The Room That Forgets".
- Visual beat: a student walks down a deserted night street; a window in a nearby building switches on.
- Character: Mara, constructed from separate cuboid meshes with hinged arms/legs, walk-cycle keyframes, backpack, hair, eyes and a head turn. The root path is aligned with the face direction, and a Blender runtime check rejects reverse travel.
- Environment: road, sidewalks, repeating block-built facades, windows, street lamps, wet road reflections, warm window spill, moonlit key/fill/rim lighting.
- Camera: vertical 9:16, slow dolly, 540x960, 24 fps.
- Render: Blender 4.5.3 Eevee Next on CPU; 144 frames for six seconds.
- Audio: first six seconds of the real full-episode English master WAV from GitHub Actions run #63.
- Output: H.264/AAC MP4 plus three representative PNG frames.

## Run

The workflow downloads Blender from the official Blender 4.5 release archive and verifies the archive against the official SHA-256 file. It downloads the already generated audio artifact from run #63, renders the scene, muxes the real narration, decodes the resulting MP4 for a basic integrity check, and uploads the result.

## Explicit limitations

This is a visual renderer proof, not a finished episode:
- Only one six-second scene is rendered.
- The characters are procedural block meshes, not a final reusable rig/asset library.
- No phoneme lip-sync is implemented.
- Word-synced subtitles are burned into the rendered frames before MP4 assembly.
- No designed music or sound-effect mix is added.
- The full four-minute episode has not been rendered.
- CPU rendering speed is a benchmark, not a promise of scalable free daily rendering.

No paid services or assets are used. The audio/story is original; no source video footage is downloaded or reused. This branch is isolated from `main`.
