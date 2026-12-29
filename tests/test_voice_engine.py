import json
import wave
from pathlib import Path

import pytest

from clipping_factory.voice_engine import synthesize_screenplay


def screenplay(language="en"):
    return {
        "title": "The Quiet Hall",
        "language": language,
        "source_url": "https://www.youtube.com/watch?v=example",
        "inspiration_credit": "Inspired by @example",
        "estimated_duration_seconds": 260,
        "scenes": [
            {
                "scene_id": "en-scene-01",
                "narration": "The corridor was empty.",
                "dialogue": [{"speaker": "Daniel", "text": "I heard something."}],
            },
            {
                "scene_id": "en-scene-02",
                "narration": "Then the lights went out.",
                "dialogue": [],
            },
        ],
    }


def setup_voice(tmp_path, language="en", status="approved"):
    model = tmp_path / f"{language}.onnx"
    card = tmp_path / f"{language}.MODEL_CARD"
    model.write_bytes(b"test model placeholder")
    card.write_text("Dataset license: CC0", encoding="utf-8")
    config = {
        "languages": {
            language: {
                "narrator": {
                    "provider": "piper",
                    "model_path": str(model),
                    "model_card": str(card),
                    "commercial_status": status,
                    "dataset_license": "CC0",
                    "license_reviewed": True,
                    "rights_reference_url": "https://example.com/rights",
                    "attribution": "",
                },
                "dialogue": {
                    "provider": "piper",
                    "model_path": str(model),
                    "model_card": str(card),
                    "commercial_status": status,
                    "dataset_license": "CC0",
                    "license_reviewed": True,
                    "rights_reference_url": "https://example.com/rights",
                    "attribution": "",
                },
            }
        }
    }
    return config


def fake_piper(monkeypatch, seconds=1.0, sample_rate=22050):
    calls = []

    def run(command, input, text, capture_output, check):
        calls.append((command, input))
        output = Path(command[command.index("--output_file") + 1])
        with wave.open(str(output), "wb") as wav:
            wav.setnchannels(1)
            wav.setsampwidth(2)
            wav.setframerate(sample_rate)
            wav.writeframes(b"\x00\x00" * int(seconds * sample_rate))
        class Result:
            returncode = 0
            stdout = ""
            stderr = ""
        return Result()

    monkeypatch.setattr("clipping_factory.voice_engine.subprocess.run", run)
    return calls


def test_synthesizes_each_utterance_and_measures_wav(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)
    calls = fake_piper(monkeypatch, seconds=1.25)
    output = tmp_path / "voice-output"

    result = synthesize_screenplay(screenplay(), config, output, pause_ms=100)

    assert len(calls) == 3
    assert result["segment_count"] == 3
    assert result["measured_audio_duration_seconds"] == 3.95
    assert result["timing_mode"] == "utterance_durations_measured_word_boundaries_estimated"
    assert result["segments"][0]["measured_duration_seconds"] == 1.25
    assert result["segments"][0]["sample_rate_hz"] == 22050
    assert (output / "voice_manifest.json").is_file()
    assert (output / "subtitles.srt").read_text(encoding="utf-8").count("-->") == 3
    cues = json.loads((output / "word_cues.json").read_text(encoding="utf-8"))
    assert cues["timing_source"] == "estimated_within_measured_utterances"
    assert all(cue["timing_source"].startswith("estimated") for cue in cues["cues"])
    assert "Daniel:" not in [cue["word"] for cue in cues["cues"]]
    assert "Daniel: I heard something." in (output / "subtitles.srt").read_text(encoding="utf-8")


def test_unapproved_voice_is_blocked_before_synthesis(monkeypatch, tmp_path):
    config = setup_voice(tmp_path, status="unverified")
    calls = fake_piper(monkeypatch)
    with pytest.raises(ValueError, match="not approved"):
        synthesize_screenplay(screenplay(), config, tmp_path / "out")
    assert calls == []


def test_restricted_hindi_voice_is_blocked(monkeypatch, tmp_path):
    config = setup_voice(tmp_path, language="hi", status="restricted")
    calls = fake_piper(monkeypatch)
    with pytest.raises(ValueError, match="not approved"):
        synthesize_screenplay(screenplay("hi"), config, tmp_path / "out")
    assert calls == []


def test_missing_model_card_is_blocked(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)
    Path(config["languages"]["en"]["narrator"]["model_card"]).unlink()
    with pytest.raises(FileNotFoundError):
        synthesize_screenplay(screenplay(), config, tmp_path / "out")


def test_unsafe_scene_id_is_rejected(tmp_path):
    data = screenplay()
    data["scenes"][0]["scene_id"] = "../../escape"
    config = setup_voice(tmp_path)
    with pytest.raises(ValueError, match="unsafe scene id"):
        synthesize_screenplay(data, config, tmp_path / "out")


def test_empty_wav_output_is_rejected(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)

    def no_output(command, input, text, capture_output, check):
        return None

    monkeypatch.setattr("clipping_factory.voice_engine.subprocess.run", no_output)
    with pytest.raises(RuntimeError, match="did not create audio"):
        synthesize_screenplay(screenplay(), config, tmp_path / "out")


def test_zero_pause_is_valid_and_duration_excludes_final_gap(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)
    fake_piper(monkeypatch, seconds=0.5)
    result = synthesize_screenplay(screenplay(), config, tmp_path / "out", pause_ms=0)
    assert result["measured_audio_duration_seconds"] == 1.5


def test_invalid_pause_is_rejected(tmp_path):
    config = setup_voice(tmp_path)
    with pytest.raises(ValueError, match="pause_ms"):
        synthesize_screenplay(screenplay(), config, tmp_path / "out", pause_ms=3000)


def test_model_card_license_must_match_reviewed_configuration(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)
    card = Path(config["languages"]["en"]["narrator"]["model_card"])
    card.write_text("Dataset license: CC-BY-4.0", encoding="utf-8")
    config["languages"]["en"]["narrator"]["dataset_license"] = "CC0"
    fake_piper(monkeypatch)
    with pytest.raises(ValueError, match="does not match"):
        synthesize_screenplay(screenplay(), config, tmp_path / "out")


def test_cc_by_voice_requires_attribution(monkeypatch, tmp_path):
    config = setup_voice(tmp_path)
    card = Path(config["languages"]["en"]["narrator"]["model_card"])
    card.write_text("Dataset license: CC-BY-4.0", encoding="utf-8")
    config["languages"]["en"]["narrator"]["dataset_license"] = "CC-BY-4.0"
    config["languages"]["en"]["narrator"]["attribution"] = ""
    fake_piper(monkeypatch)
    with pytest.raises(ValueError, match="needs attribution"):
        synthesize_screenplay(screenplay(), config, tmp_path / "out")


def test_kokoro_provider_writes_measured_wav_and_reuses_pipeline(monkeypatch, tmp_path):
    import sys
    import types

    model_card = tmp_path / "Kokoro-82M-README.md"
    model_card.write_text("license: apache-2.0", encoding="utf-8")
    initializations = []
    calls = []

    class FakePipeline:
        def __init__(self, lang_code, repo_id):
            initializations.append((lang_code, repo_id))

        def __call__(self, text, voice):
            calls.append((text, voice))
            yield text, "phonemes", [0.1, -0.1] * 12000

    fake_module = types.ModuleType("kokoro")
    fake_module.KPipeline = FakePipeline
    monkeypatch.setitem(sys.modules, "kokoro", fake_module)

    voice = {
        "provider": "kokoro",
        "voice_id": "hm_omega",
        "lang_code": "h",
        "model_card": str(model_card),
        "commercial_status": "approved",
        "dataset_license": "Apache-2.0",
        "license_reviewed": True,
        "rights_reference_url": "https://huggingface.co/hexgrad/Kokoro-82M",
        "attribution": "Kokoro-82M model (Apache-2.0)",
    }
    config = {"languages": {"hi": {"narrator": voice, "dialogue": voice}}}

    result = synthesize_screenplay(screenplay("hi"), config, tmp_path / "kokoro-out")

    assert result["segment_count"] == 3
    assert len(initializations) == 1
    assert initializations == [("h", "hexgrad/Kokoro-82M")]
    assert len(calls) == 3
    assert all(call[1] == "hm_omega" for call in calls)
    assert result["segments"][0]["voice_provider"] == "kokoro"
    assert result["segments"][0]["measured_duration_seconds"] == 1.0


def test_kokoro_without_approved_license_is_blocked(tmp_path):
    card = tmp_path / "Kokoro-82M-README.md"
    card.write_text("license: apache-2.0", encoding="utf-8")
    voice = {
        "provider": "kokoro", "voice_id": "hm_omega", "lang_code": "h",
        "model_card": str(card), "commercial_status": "unverified",
        "dataset_license": "Apache-2.0", "license_reviewed": True,
        "rights_reference_url": "https://huggingface.co/hexgrad/Kokoro-82M",
    }
    config = {"languages": {"hi": {"narrator": voice, "dialogue": voice}}}
    with pytest.raises(ValueError, match="not approved"):
        synthesize_screenplay(screenplay("hi"), config, tmp_path / "blocked")
