# Low-frame-rate Blender proof with motion interpolation

**Workflow:** [GitHub Actions run #52462286143](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52462286143)  
**Branch:** `experiment/blender-blocky-shot-proof`  
**Status:** PASS as a six-second rendering technique proof.

## Render and output

- Blender source: 360×640, 6 fps, one Eevee temporal sample, area-light shadows disabled.
- Source frames: 36.
- FFmpeg motion-compensated interpolation: 6 fps to 24 fps, with the final source frame padded so the output has exactly 144 frames.
- Subtitles are burned after interpolation, avoiding blurred or doubled caption text.
- Final MP4: 6 seconds, 540×960, 24 fps, H.264 + AAC.
- Runtime QA: forward walk and camera-follow checks passed.

## Visual inspection

The output frames preserve the blocky 3D character and scene composition. Captions remain sharp because they are composited after frame interpolation. The 6 fps result is acceptable for a prototype, although it is a more aggressive motion-interpolation setting than the 8 fps test.

## Measured performance and limits

The 36-frame Blender render took about 64 seconds on the free CPU runner. A simple linear estimate for a 4-minute episode is roughly 43 minutes of Blender rendering alone; a 5-minute episode would be roughly 54 minutes. These are optimistic estimates from one simple six-second scene, not a measured full-episode benchmark. Setup, interpolation, audio assembly, subtitles, more complex sets and QA add time.

This technique does not solve the full production-scale compute requirement for 12 original stories and 28 daily posts. The complete multi-scene renderer and 4-language full-episode validation remain outstanding.
