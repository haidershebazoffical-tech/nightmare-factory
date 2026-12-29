import json
import wave
from pathlib import Path

import pytest

from clipping_factory.audio_sync import synchronize_voice


def write_wav(path: Path, seconds: float, rate: int = 22050):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(b"\x00\x00" * int(seconds * rate))


def make_voice_manifest(root: Path):
    segment_dir = root / "segments"
    write_wav(segment_dir / "one.wav", 1.0, 22050)
    write_wav(segment_dir / "two.wav", 2.0, 24000)
    manifest = {
        "title": "Audio sync test",
        "language": "en",
        "pause_ms": 200,
        "segments": [
            {"scene_id": "scene-01", "kind": "narration", "text": "The hallway is empty.",
             "audio_file": "segments/one.wav", "start": 0.0, "end": 1.0},
            {"scene_id": "scene-02", "kind": "dialogue", "speaker": "Daniel",
             "text": "Stay here.", "audio_file": "segments/two.wav", "start": 1.2, "end": 3.2},
        ],
    }
    (root / "voice_manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    (root / "subtitles.srt").write_text(
        "1\n00:00:00,000 --> 00:00:01,000\nThe hallway is empty.\n\n"
        "2\n00:00:01,200 --> 00:00:03,200\nDaniel: Stay here.\n",
        encoding="utf-8",
    )
    (root / "word_cues.json").write_text(json.dumps({
        "cues": [
            {"word": "The", "start": 0.0, "end": 0.2, "timing_source": "estimated"},
            {"word": "Stay", "start": 1.2, "end": 1.5, "timing_source": "estimated"},
        ]
    }), encoding="utf-8")
    return root / "voice_manifest.json"


def fake_ffmpeg(monkeypatch, seconds=3.2):
    calls = []

    def run(command, capture_output, text, check):
        calls.append(command)
        output = Path(command[-1])
        write_wav(output, seconds, 24000)

    monkeypatch.setattr("clipping_factory.audio_sync.subprocess.run", run)
    return calls


def test_assembles_master_track_and_accepts_word_alignment(monkeypatch, tmp_path):
    manifest = make_voice_manifest(tmp_path / "voice")
    calls = fake_ffmpeg(monkeypatch, seconds=3.2)

    def fake_aligner(audio, expected_text, language, model_size):
        assert audio.name == "voice_master.wav"
        assert expected_text == "The hallway is empty. Stay here."
        assert language == "en"
        assert model_size == "tiny"
        return {
            "accepted": True, "transcript_similarity": 0.98,
            "recognized_text": expected_text, "reason": None,
            "words": [{"word": " The", "start": 0.0, "end": 0.2,
                       "probability": 0.99, "timing_source": "faster_whisper_word_timestamps"}],
        }

    output = tmp_path / "synced"
    result = synchronize_voice(manifest, output, aligner=fake_aligner)

    assert len(calls) == 1
    assert "-filter_complex" in calls[0]
    assert "concat=n=3" in calls[0][calls[0].index("-filter_complex") + 1]
    assert result["measured_audio_duration_seconds"] == 3.2
    assert result["word_alignment_accepted"] is True
    assert result["word_timing_source"] == "faster_whisper_word_timestamps"
    assert (output / "voice_master.wav").is_file()
    assert (output / "subtitles.srt").is_file()
    assert (output / "audio_sync_manifest.json").is_file()


def test_transcript_mismatch_falls_back_to_estimated_word_cues(monkeypatch, tmp_path):
    manifest = make_voice_manifest(tmp_path / "voice")
    fake_ffmpeg(monkeypatch, seconds=3.2)

    def fake_aligner(*args):
        return {
            "accepted": False, "transcript_similarity": 0.2,
            "recognized_text": "unrelated words", "reason": "transcript_mismatch_or_no_word_timestamps",
            "words": [],
        }

    result = synchronize_voice(manifest, tmp_path / "out", aligner=fake_aligner)
    assert result["word_alignment_accepted"] is False
    assert result["word_timing_source"] == "estimated_proportional_within_measured_utterances"
    assert len(result["word_cues"]) == 2



def test_hindi_transliteration_normalizes_devanagari_and_latin_asr():
    import difflib
    from clipping_factory.audio_sync import _normalize

    expected = "गलियारा खाली है मुझे दरवाज़े के पीछे कुछ सुनाई दिया यहीं रुको"
    recognized = "Galiara Kali hai muji dharwaze ke piche kuch sonai dya Jahi ru kova"
    similarity = difflib.SequenceMatcher(
        None, _normalize(expected, "hi"), _normalize(recognized, "hi")
    ).ratio()
    assert similarity >= 0.82


def test_hindi_asr_timings_map_back_to_devanagari_words():
    from clipping_factory.audio_sync import _map_hindi_word_cues

    expected_words = "गलियारा खाली है मुझे दरवाज़े के पीछे कुछ सुनाई दिया यहीं रुको".split()
    expected = [
        {"word": word, "start": i * 0.4, "end": i * 0.4 + 0.3, "timing_source": "estimated"}
        for i, word in enumerate(expected_words)
    ]
    recognized_words = "Galiara Kali hai muji dharwaze ke piche kuch sonai dya Jahi ru kova".split()
    recognized = [
        {"word": word, "start": i * 0.35, "end": i * 0.35 + 0.25, "probability": 0.9}
        for i, word in enumerate(recognized_words)
    ]

    mapped = _map_hindi_word_cues(expected, recognized)

    assert mapped is not None
    assert [cue["word"] for cue in mapped] == expected_words
    assert all(cue["timing_source"] == "faster_whisper_hindi_transliterated_word_timestamps" for cue in mapped)
    assert mapped[-1]["end"] > recognized[-2]["end"]


def test_skip_word_alignment_uses_estimates(monkeypatch, tmp_path):
    manifest = make_voice_manifest(tmp_path / "voice")
    fake_ffmpeg(monkeypatch, seconds=3.2)
    result = synchronize_voice(manifest, tmp_path / "out", align_words=False)
    assert result["alignment_warning"] == "word_alignment_disabled"
    assert result["word_alignment_accepted"] is False


def test_manifest_path_traversal_is_rejected(monkeypatch, tmp_path):
    manifest = make_voice_manifest(tmp_path / "voice")
    data = json.loads(manifest.read_text(encoding="utf-8"))
    data["segments"][0]["audio_file"] = "../../outside.wav"
    manifest.write_text(json.dumps(data), encoding="utf-8")
    fake_ffmpeg(monkeypatch, seconds=3.2)
    with pytest.raises(ValueError, match="escapes"):
        synchronize_voice(manifest, tmp_path / "out", align_words=False)


def test_wrong_master_duration_is_rejected(monkeypatch, tmp_path):
    manifest = make_voice_manifest(tmp_path / "voice")
    fake_ffmpeg(monkeypatch, seconds=9.0)
    with pytest.raises(RuntimeError, match="duration mismatch"):
        synchronize_voice(manifest, tmp_path / "out", align_words=False)

