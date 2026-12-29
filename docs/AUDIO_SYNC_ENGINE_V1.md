# Audio Synchronization Engine v1

## Scope

`clipping_factory/audio_sync.py` turns the separate measured TTS WAV utterances from Voice Engine v1 into one continuous mono 24 kHz PCM WAV. It preserves the configured pauses, copies the utterance-level SRT, writes a synchronized segment timeline, and attempts word-level timestamps with Faster-Whisper.

## Run

Install FFmpeg and the optional aligner:

```bash
python -m pip install faster-whisper==1.1.1
python -m clipping_factory.audio_sync \
  --voice-manifest output/episode-en-voice/voice_manifest.json \
  --output-dir output/episode-en-synced
```

For a fast assembly-only pass without downloading a speech model:

```bash
python -m clipping_factory.audio_sync \
  --voice-manifest output/episode-en-voice/voice_manifest.json \
  --output-dir output/episode-en-synced \
  --skip-word-alignment
```

## Outputs

- `voice_master.wav`: all utterances concatenated in screenplay order, normalized to mono 24 kHz PCM, with the configured inter-utterance pauses.
- `subtitles.srt`: sentence/dialogue captions from Voice Engine v1, retaining measured utterance boundaries.
- `word_cues.json`: word timestamps from Faster-Whisper when its recognized transcript sufficiently matches the screenplay; otherwise the prior proportional estimates are retained.
- `audio_sync_manifest.json`: exact measured segment timeline, audio duration, transcript similarity, alignment decision and warnings.

## Alignment policy

Faster-Whisper can emit word-level timestamps using its word-timestamp option on CPU with INT8. The implementation uses the multilingual `tiny` model by default, language-constrained decoding, and a conservative transcript similarity gate (0.82). If the recognized text diverges from the expected spoken script or no usable word timestamps are returned, the engine refuses to label the output as aligned and falls back to the existing estimates.

These are ASR-derived word timestamps, not phoneme-level forced alignment or ground-truth lip-sync. Human review remains necessary, especially for names, Hindi pronunciation, dramatic pauses and expressive delivery. The small model is chosen for free CPU feasibility; quality and runtime must be benchmarked on full 4–5 minute episodes before production.

## Verification

- Unit tests mock FFmpeg and the aligner to test timeline construction, transcript-match acceptance, fallback behavior, path traversal protection and duration mismatch rejection.
- The branch's GitHub Actions smoke job synthesizes two utterances in each of Italian, English, German and Hindi, assembles a real WAV master for each, and runs Faster-Whisper word timestamp extraction on CPU. It uploads source segments and synchronized outputs as a short-retention artifact.
- This smoke test is not a full episode render and does not establish that the Hindi voice is production-quality.

## Cost and project boundaries

No paid API, subscription, GPU runner, or hosted TTS service is added. GitHub Actions standard CPU time and model downloads are subject to free-plan quotas and availability. Work remains on `experiment/audio-sync-engine-v1`; `main` is not changed or merged.

## Verified smoke run

GitHub Actions run [#60](https://github.com/haidershebazoffical-tech/nightmare-factory/actions/runs/52443072357) completed successfully. The regression job passed 86 tests. The real CPU smoke job synthesized and assembled four master WAVs:

| Language | Master duration | Whisper word alignment |
|---|---:|---|
| English | 5.154 s | Accepted; transcript similarity 1.00 |
| German | 4.434 s | Accepted; transcript similarity 1.00 |
| Italian | 4.249 s | Accepted; transcript similarity 1.00 |
| Hindi | 7.245 s | Safely rejected; fallback to proportional estimates |

The Hindi voice synthesized and assembled correctly, but Whisper tiny returned a Latin transliteration that did not match the Devanagari script, so the similarity gate correctly rejected its word alignment. Hindi word timings in this run remain estimates; do not describe them as synchronized. All four master WAVs were verified as mono 24 kHz PCM. The artifact contains the source utterance WAVs, master tracks, SRT and alignment manifests; it expires after seven days.
