import json
from pathlib import Path

import pytest

from clipping_factory import episode_pipeline as pipeline


def candidate_data():
    return {
        "url": "https://www.tiktok.com/@larpniverse/video/7707635922652630285",
        "title": "While they are out partying",
        "creator": "Larpniverse",
        "handle": "larpniverse",
        "description": "Metadata-only inspiration reference. No footage or story content is reused.",
        "views": 0,
        "published_at": "",
        "source_platform": "tiktok",
    }


def screenplay(language="en"):
    scenes = []
    for index in range(1, 19):
        scene_id = f"{language}-scene-{index:02d}"
        scenes.append({
            "scene_id": scene_id,
            "scene_number": index,
            "act": "opening",
            "start": (index - 1) * 14,
            "end": index * 14,
            "estimated_duration_seconds": 14,
            "timing_source": "estimated_from_script_words",
            "narration": f"Narration {index}.",
            "dialogue": [{"speaker": "Daniel", "text": f"Dialogue {index}."}],
            "spoken_word_count": 4,
            "visual_prompt": "Blocky 3D horror scene",
            "camera": "wide",
            "camera_motion": "slow push",
            "character_action": "Walks forward",
            "emotion": "worried",
            "environment_action": "Lights flicker",
            "lighting": "cold blue",
            "sound_cues": ["ambience"],
            "continuity_id": "main",
            "character_lock": "Daniel avatar lock",
        })
    return {
        "title": "The Quiet Hall",
        "source_url": candidate_data()["url"],
        "variation_seed": "test",
        "inspiration_credit": "Inspired by @larpniverse",
        "language": language,
        "format": "youtube_longform_16_9",
        "target_duration_seconds": 270,
        "estimated_duration_seconds": 252,
        "spoken_word_count": 72,
        "words_per_second": 2.4,
        "timing_mode": "estimated_until_real_voice_recording",
        "scene_count": 18,
        "motif": "psychological_mystery",
        "originality_note": "Original story; do not copy source.",
        "scenes": scenes,
    }


def fake_stages(monkeypatch, duration=270.0, alignment=True):
    script = screenplay()

    monkeypatch.setattr(pipeline, "build_screenplay", lambda *a, **k: script)
    monkeypatch.setattr(pipeline, "validate_screenplay", lambda value: [])

    def synthesize(value, config, output_dir, pause_ms=220):
        root = Path(output_dir)
        root.mkdir(parents=True, exist_ok=True)
        (root / "voice_manifest.json").write_text("{}", encoding="utf-8")
        return {"segment_count": 36, "measured_audio_duration_seconds": duration}

    def synchronize(manifest, output_dir, **kwargs):
        root = Path(output_dir)
        root.mkdir(parents=True, exist_ok=True)
        segments = []
        cursor = 0.0
        for scene in script["scenes"]:
            segments.append({
                "scene_id": scene["scene_id"], "kind": "narration",
                "text": scene["narration"], "start": round(cursor, 3),
                "end": round(cursor + 6, 3),
            })
            cursor += 6.22
            segments.append({
                "scene_id": scene["scene_id"], "kind": "dialogue",
                "text": scene["dialogue"][0]["text"], "start": round(cursor, 3),
                "end": round(cursor + 7, 3),
            })
            cursor += 7.22
        return {
            "segments": segments,
            "measured_audio_duration_seconds": duration,
            "word_alignment_accepted": alignment,
            "word_timing_source": "faster_whisper_word_timestamps" if alignment else "estimated",
            "transcript_similarity": 0.99 if alignment else 0.2,
            "alignment_warning": None if alignment else "transcript mismatch",
        }

    monkeypatch.setattr(pipeline, "synthesize_screenplay", synthesize)
    monkeypatch.setattr(pipeline, "synchronize_voice", synchronize)


def test_integrates_18_scenes_and_36_audio_segments(monkeypatch, tmp_path):
    fake_stages(monkeypatch)
    result = pipeline.run_episode_pipeline(
        candidate_data(), "en", {}, tmp_path / "episode"
    )
    assert result["scene_count"] == 18
    assert result["audio_segment_count"] == 36
    assert result["measured_duration_in_target_range"] is True
    assert result["inspiration_credit"] == "Inspired by @larpniverse"
    assert result["source_footage_downloaded"] is False
    assert result["video_rendered"] is False
    assert all(scene["timing_source"] == "measured_from_tts_audio" for scene in result["scenes"])
    assert all(scene["measured_end"] > scene["measured_start"] for scene in result["scenes"])
    assert (tmp_path / "episode" / "episode_manifest.json").is_file()
    assert (tmp_path / "episode" / "screenplay.json").is_file()


def test_refuses_missing_scene_audio(monkeypatch, tmp_path):
    fake_stages(monkeypatch)

    def broken_sync(manifest, output_dir, **kwargs):
        return {
            "segments": [],
            "measured_audio_duration_seconds": 270,
            "word_alignment_accepted": False,
            "word_timing_source": "estimated",
            "transcript_similarity": 0.1,
            "alignment_warning": "mismatch",
        }

    monkeypatch.setattr(pipeline, "synchronize_voice", broken_sync)
    with pytest.raises(ValueError, match="must have narration and dialogue"):
        pipeline.run_episode_pipeline(candidate_data(), "en", {}, tmp_path / "bad")


def test_requires_actual_4_to_5_minute_audio_by_default(monkeypatch, tmp_path):
    fake_stages(monkeypatch, duration=215.0)
    with pytest.raises(ValueError, match="target is 240-300s"):
        pipeline.run_episode_pipeline(candidate_data(), "en", {}, tmp_path / "short")


def test_can_keep_diagnostic_manifest_when_duration_is_outside_target(monkeypatch, tmp_path):
    fake_stages(monkeypatch, duration=215.0)
    result = pipeline.run_episode_pipeline(
        candidate_data(), "en", {}, tmp_path / "diagnostic",
        require_target_duration=False,
    )
    assert result["measured_duration_in_target_range"] is False
    assert result["warnings"]


def test_rejects_unsupported_candidate_before_writing(monkeypatch, tmp_path):
    fake_stages(monkeypatch)
    bad = candidate_data()
    bad["url"] = "http://example.com/not-allowed"
    with pytest.raises(ValueError, match="HTTPS URL"):
        pipeline.run_episode_pipeline(bad, "en", {}, tmp_path / "invalid")
    assert not (tmp_path / "invalid").exists()
