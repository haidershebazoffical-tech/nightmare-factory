# anim-studio M0 renderer proof — result

**Workflow:** [GitHub Actions run #52456116202](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52456116202)  
**Pinned upstream:** `DvaitAI-tech/anim-studio@58c258f674788360ed855eceb0cfdbedfff7a65b`  
**Blender:** 4.5.3, headless software rendering  
**Status:** REJECTED for Nightmare Factory production; no integration.

## Measured output

The upstream renderer did create a real MP4:

- H.264, 360×640 (9:16), 12 fps.
- Measured duration: **4.083 seconds**, not the requested six seconds.
- File size: 81,189 bytes.
- The render and artifact upload steps completed. The validation step failed because the actual duration was outside the required 5.5–7.5 second range.

## Visual inspection

The beginning and ending frames were extracted from the uploaded artifact and inspected.

- A rigged animated character is visible and changes pose.
- The environment is only a plain grey floor and dark background.
- There is no authored horror location, no blocky Roblox-like character design, no cinematic camera move, no prop interaction, and no lip-sync.
- The character is small in the frame and includes the Cesium-branded texture from the test asset.

## Asset rights

The CesiumMan model's own README and `metadata.json` identify CC BY 4.0 for the model. The same metadata separately identifies the Cesium logo/trademark. This asset was used only as a temporary technical test. Do not reuse the logo or this test character in commercial Nightmare Factory content.

## Decision

The test proves that the pinned anim-studio subprocess can launch Blender and emit an MP4 on the standard CPU runner. It does **not** pass the project's visual or duration gates. The renderer is rejected for production and must not be integrated into the main pipeline. The branch remains isolated; `main` is untouched.

The current custom Blender blocky-street proof is the stronger visual baseline, but it still needs camera-framing correction, lip-sync, reusable rigs/environments, and full-episode rendering before production acceptance.
