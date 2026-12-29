# Visual job adapter smoke — verified result

**Workflow:** [GitHub Actions run #52457115191](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52457115191)  
**Regression CI:** [GitHub Actions run #52457115177](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52457115177)  
**Branch:** `experiment/episode-visual-job-adapter`  
**Status:** PASS for the measured English long-form render-plan stage. No video rendering or publishing is claimed.

## Actual source artifact

The smoke workflow downloaded the previously verified English full-episode audio artifact from run #63. It used the real `episode_manifest.json` and `audio/word_cues.json`, not a synthetic test fixture.

Measured source:
- 18 screenplay scenes.
- 241.305 seconds of assembled English narration/dialogue.
- 659 word-level timing cues.
- Measured audio timing, including short inter-utterance pauses.

## Generated visual job

The adapter created and validated:
- 144 unique shot records (8 per scene).
- Continuous timeline from 0.000 to 241.305 seconds.
- 16:9 YouTube long-form format at 24 fps.
- Scene continuity and protagonist locks retained.
- 659 word cues embedded in the visual job.
- Audio master, subtitle and word-cue references retained.
- Publishing explicitly false.

The adapter holds the final shot of each scene across the measured TTS pause, preserving a continuous render timeline without shifting the spoken-word timestamps. The 0.22-second pauses in the source audio were covered and verified at scene boundaries.

## Regression verification

The final CI run passed:
- 52 automated tests.
- Python compilation.
- Story and production-manifest generation.
- Short-form and 4-minute long-form manifest quality gates.

## Remaining work

This artifact is a renderer-neutral shot plan, not an MP4. The Blender renderer must still consume the 144-shot job, render the full 4-minute sequence, mix the audio, burn the word-synced subtitles, pass frame/audio QA and produce a visually approved MP4. No social publishing is enabled.
