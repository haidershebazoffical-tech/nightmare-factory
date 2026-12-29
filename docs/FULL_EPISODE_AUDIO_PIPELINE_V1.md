# Full Episode Audio Pipeline v1

## Purpose

This branch integrates the existing Horror Story Director, offline TTS Voice Engine, and Audio Synchronization Engine into one reproducible long-form episode command.

It currently targets one English pilot first. The pilot has an 18-scene original screenplay, 36 separately synthesized narration/dialogue utterances, measured utterance durations, one continuous WAV master, sentence-level SRT, and a word-timing manifest with an explicit alignment quality gate.

## Run locally

Download the reviewed Piper Joe model, its matching JSON config, and its exact MODEL_CARD into `models/`. Then install:

```bash
python -m pip install piper-tts==1.9.0 faster-whisper==1.1.1 imageio-ffmpeg==0.6.0 requests==2.32.3
```

Run:

```bash
python -m clipping_factory.episode_pipeline \
  --candidate examples/pilot_candidate.json \
  --language en \
  --voices config/voice_models.example.json \
  --output-dir out/episode-en \
  --seed pilot-2026-12-29 \
  --ffmpeg-bin "$(python -c 'import imageio_ffmpeg; print(imageio_ffmpeg.get_ffmpeg_exe())')" \
  --whisper-model tiny
```

The candidate fixture is metadata-only. The workflow never downloads source footage, and the script generator uses broad genre/style inspiration rather than copying source dialogue, characters, scenes, shot order or distinctive plot.

## Output structure

- `screenplay.json`: 18-scene screenplay and visual direction.
- `voice/segments/`: individual TTS WAV files.
- `voice/voice_manifest.json`: model/licence attribution, measured segment durations and speaker metadata.
- `voice/subtitles.srt`: utterance-level captions.
- `audio/voice_master.wav`: continuous mono 24 kHz PCM audio.
- `audio/subtitles.srt`: final sentence/dialogue captions.
- `audio/word_cues.json`: accepted ASR word timestamps or clearly labelled estimated fallback.
- `audio/audio_sync_manifest.json`: measured segment timeline and alignment decision.
- `episode_manifest.json`: consolidated scene/audio timeline and QA status.

The pipeline refuses to pass the episode if any scene is missing narration or dialogue, if scene/audio IDs do not line up, or if measured voice duration is outside 240–300 seconds.

## Pilot workflow and limits

GitHub Actions runs a real CPU-only TTS + audio synchronization pilot. It downloads only the approved English Piper voice assets, synthesizes the full episode, assembles the master WAV, and runs Faster-Whisper `tiny` for word timestamps. It uploads diagnostic artifacts even if the duration or alignment gate fails, so timing issues can be inspected without claiming success.

This is an audio pilot, not a finished video:
- no 3D rendering or MP4 is produced by this branch;
- no music, ambience, impacts or designed sound effects are mixed yet;
- no facial/lip-sync animation is connected;
- English is the first full-length pilot; the other three languages still require their own full-length synthesis and timing benchmarks;
- Whisper word timestamps are ASR-derived estimates, not phoneme-level alignment. Mismatched transcripts are rejected and fall back to estimated word cues.

## Cost and safety boundaries

No paid TTS API, hosted render provider, GPU service, or subscription is added. GitHub Actions uses standard CPU runners and remains subject to free-plan quotas, execution limits, and model download availability. The source clip is not downloaded or reused. No publishing is performed. Work remains on `experiment/full-episode-audio-pipeline-v1`; `main` is untouched.

## Verified full-length English audio pilot

GitHub Actions run [#63](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52444064559) completed successfully:
- Regression suite: 91 tests passed.
- Real CPU-only TTS: 18 scenes and 36 utterance WAVs.
- Continuous master audio: 241.305 seconds (4:01.305), mono 24 kHz PCM.
- Faster-Whisper tiny accepted word timestamps with transcript similarity 0.9048.
- 659 word cues and 36 sentence/dialogue subtitle cues.
- Source footage was not downloaded or reused.
- Artifact: `nightmare-factory-full-episode-audio-pilot`, 15.6 MB, retained for seven days.

This is a full-length audio episode with its screenplay and scene visual directions. It is not yet a video: no 3D frames, animation, music/SFX mix, or MP4 were generated.
