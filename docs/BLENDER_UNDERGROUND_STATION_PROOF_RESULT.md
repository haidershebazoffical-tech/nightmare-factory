# Underground station scene proof — result

**Workflow:** [GitHub Actions run #52459241845](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52459241845)  
**Branch:** `experiment/blender-underground-station-test`  
**Status:** PASS as a visual environment prototype; not production-ready.

## Verified output

- Real MP4: 6 seconds, 540×960, 24 fps, H.264 + AAC.
- 144 rendered frames.
- Full-episode English audio segment and word-synced subtitles burned in.
- Camera follow QA passed; the protagonist stays in frame.
- The corrected camera position avoids the platform column that obscured the earlier version.

## Visual inspection

The rendered frames show a blocky protagonist on a subway platform, rails, platform edge markings, a bench, fluorescent ceiling panels and a distant dark silhouette in the tunnel. The character remains visible throughout the six-second shot.

This is a stronger horror environment than the earlier empty street proof and is suitable as a scene/environment prototype.

## Remaining gaps

- The distant silhouette is mostly static and needs a controlled approach/reveal animation.
- No character lip-sync or dialogue-driven facial animation.
- Only one six-second shot has been rendered; no full 18-scene episode.
- The render is CPU-only and still too slow for the target daily publishing volume.

The station renderer remains on this isolated experiment branch. No merge or publishing has occurred.


## Follow-up proof: approaching silhouette

A follow-up render is available in [workflow run #52460241419](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52460241419).

The distant shadow figure is now animated from Y=13.5 to Y=7.5 during the six-second shot. Runtime QA verifies the approach, Mara's forward movement and camera tracking. Frame inspection confirms that the silhouette grows more visible behind Mara while the platform composition remains clear.

This improves the scene's horror beat, but it remains a six-second prototype; the figure still needs a more expressive rig and the shot needs integration into the multi-scene episode renderer.
