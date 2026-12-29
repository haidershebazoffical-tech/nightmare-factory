# Voice Engine v1

## Scope

`clipping_factory/voice_engine.py` is an offline, license-gated Piper and Kokoro adapter. It reads a Horror Story Director screenplay and generates a separate WAV for each narration/dialogue utterance. It then measures every WAV duration, creates a sentence-level SRT subtitle file, and exports word-level cue estimates.

It does **not** yet mix all utterances into a single final soundtrack, perform forced word alignment, generate music/SFX, or render/publish a video.

## Install

On a machine with Python 3.11+ and the Piper CLI installed:

```bash
python -m pip install piper-tts kokoro==0.9.4
```

For Piper, download the voice model, matching `.onnx.json`, and exact `MODEL_CARD`. For Kokoro Hindi, install `espeak-ng` and download the official Kokoro-82M README/model card used by the config. Keep each rights document beside the model assets. Do not rely on a voice name alone: licenses and training lineage can change.

Copy `config/voice_models.example.json` to a private local config and update model paths. Do not commit large model weights. Then run:

```bash
python -m clipping_factory.voice_engine \
  --screenplay output/episode-en.json \
  --voices config/voice_models.json \
  --output-dir output/episode-en-voice
```

## Current voice selection and rights

The example config uses these Piper models, whose full dataset lineage appears on Piper's published commercial-use list:

| Language | Voice model | Dataset license | Status |
|---|---|---|---|
| English | `en_US-joe-medium` | CC0 | Approved example |
| German | `de_DE-thorsten-medium` | CC0 | Approved example |
| Italian | `it_IT-serena-medium` | CC BY 4.0 | Approved example; attribution retained |
| Hindi | `Kokoro-82M hm_omega` | Apache 2.0 | Experimental; quality needs human review |

Piper's engine is GPL-3.0-or-later, while each voice model has its own dataset license and training lineage. The engine license and voice license are separate. The model card and the project's commercial-use list must be checked for each model. The Italian voice's dataset attribution is stored in each generated voice manifest.

The Piper commercial-use list currently excludes `hi_IN-rohan-medium` because its IIT Madras dataset license imposes restrictions on customers. The example therefore uses Kokoro-82M for Hindi instead: its model card states Apache-2.0 and the official voice catalogue includes Hindi voices. The listed Hindi voices have a low quality grade (C) and limited training duration, so this is a technical smoke-test candidate, not an approved production voice until a human listens to and accepts its quality. Language support alone is not a commercial-use grant.

## Timing

- Each utterance's WAV duration is measured from its sample count and sample rate.
- `subtitles.srt` uses those measured utterance boundaries. Captions are sentence/utterance-level, not word-by-word.
- `word_cues.json` divides each utterance duration proportionally across words. These timestamps are estimates, not forced alignment.
- The manifest compares actual measured duration against the 240–300 second target and warns when it misses.
- A later forced-alignment stage is required for truly word-synchronized subtitles.

## Voice assignment

Each language config has a `narrator` voice and a `dialogue` fallback. Dialogue can instead define `speakers` as a map from exact speaker name to a voice configuration, plus a `default` entry. This allows different character voices when separate cleared models are available.

Each configured voice must include:
- Local `.onnx` model and matching `MODEL_CARD`.
- `commercial_status: approved`.
- `license_reviewed: true` and an allowed dataset license (CC0, CC-BY-4.0, Apache-2.0, or Public Domain).
- An HTTPS rights reference.
- Attribution text when the dataset license is CC-BY-4.0.

The engine checks that the configured license text appears in the supplied model card. This is a technical safeguard, not legal advice or a substitute for checking the complete training chain and source terms.

## Validation boundary

Unit tests use a mocked Piper process that writes valid WAV files. They validate file handling, duration measurement, subtitle generation, path safety, and license gates. They do not prove that a neural voice has been downloaded, that the chosen voice sounds good, or that a full four-language episode has been synthesized. The current example intentionally blocks Hindi.

No paid API, subscription, or cloud TTS service is introduced. Model downloads and local CPU rendering still consume bandwidth, disk space, and compute.


## Real TTS smoke test

The existing GitHub Actions workflow includes a `voice-smoke` job on this isolated branch. It installs CPU-only PyTorch (no CUDA toolkit), downloads the three Piper voices above and the Kokoro-82M model card, then synthesizes two utterances in each of the four languages. The Kokoro adapter disables Hugging Face telemetry and pins the model repository ID. WAVs are uploaded as the `voice-engine-v1-real-tts-smoke` artifact. The unit-test job separately uses a mocked Piper/Kokoro runtime to validate edge cases quickly.
