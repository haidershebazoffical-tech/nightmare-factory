"""Thin adapters for the vendored PurffleShorts sound-effects and caption-timing modules.

Nightmare Factory keeps ownership of its stories, narration, visuals and Blender renderer.
Only deterministic SFX synthesis and word-caption timing are reused here.
"""
from pathlib import Path

from vendor.purffle_shorts.purffle_shorts import sfx
from vendor.purffle_shorts.purffle_shorts.timing import (
    Word,
    caption_chunks,
    estimate_timings,
    srt as render_srt,
    tokenize,
)


def create_sfx_track(
    destination,
    duration,
    scene_starts,
    extra_events=None,
    volume=0.55,
    seed=20261228,
):
    """Create a deterministic, royalty-free effects-only WAV track."""
    starts = [float(value) for value in scene_starts if float(value) > 0]
    events = sfx.events_for(scene_starts=starts, hook=True)
    events.extend(extra_events or [])
    return sfx.track(
        events,
        float(duration),
        Path(destination),
        volume=float(volume),
        seed=seed,
    )


def build_word_srt(scenes, language="en", max_words=4, max_chars=34):
    """Build short word-timed captions, preserving each scene's global timeline."""
    chunks = []
    for scene in scenes:
        start = float(scene["start"])
        end = float(scene["end"])
        duration = max(0.1, end - start)
        tokens = tokenize(scene["narration"], language)
        words = estimate_timings(tokens, duration, lead=0.08, tail=0.12)
        shifted = [
            Word(word.text, word.start + start, word.end + start, word.speaker)
            for word in words
        ]
        chunks.extend(
            caption_chunks(
                shifted,
                max_words=max_words,
                max_chars=max_chars,
                total=end,
            )
        )
    return render_srt(chunks)
