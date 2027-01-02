"""Create a narrated horror short with continuous, procedural cinematic sound design."""
import argparse
import os
import asyncio
import json
import math
import random
import struct
import subprocess
import wave
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS = 540, 960, 24
SAMPLE_RATE = 22050
SCENE_SECONDS = 10
VOICE_MAP = {
    "en": "en-US-GuyNeural",
    "it": "it-IT-DiegoNeural",
    "de": "de-DE-ConradNeural",
    "hi": "hi-IN-MadhurNeural",
}
# Exact locale matching is intentional: never fall back to an English voice.
VOICE_LOCALES = {"en": "en-US", "it": "it-IT", "de": "de-DE", "hi": "hi-IN"}


def run_command(command):
    subprocess.run(command, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def subtitle_timestamp(seconds):
    millis = int(round(seconds * 1000))
    hours, millis = divmod(millis, 3600000)
    minutes, millis = divmod(millis, 60000)
    secs, millis = divmod(millis, 1000)
    return f"{hours:02}:{minutes:02}:{secs:02},{millis:03}"


def build_srt(scenes):
    lines = []
    for index, scene in enumerate(scenes, 1):
        lines.extend([
            str(index),
            f"{subtitle_timestamp(scene['start'])} --> {subtitle_timestamp(scene['end'])}",
            scene["narration"],
            "",
        ])
    return "\n".join(lines)


def build_captions(scenes, voice_seconds, words_per_caption=4):
    """Split each narration into short captions timed along its voice track."""
    captions = []
    for scene, seconds in zip(scenes, voice_seconds):
        words = scene["narration"].split()
        chunks = [" ".join(words[i:i + words_per_caption])
                  for i in range(0, len(words), words_per_caption)]
        total = sum(len(chunk) for chunk in chunks)
        span = min(seconds, scene["end"] - scene["start"] - 0.3)
        start = scene["start"]
        for chunk in chunks:
            end = start + span * len(chunk) / total
            captions.append({"start": start, "end": end, "narration": chunk})
            start = end
    return captions


def media_seconds(path):
    result = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", str(path)],
        check=True, capture_output=True, text=True)
    return float(result.stdout)


def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for path in [
        Path("/usr/share/fonts/truetype/dejavu") / name,
        Path("/usr/share/fonts/truetype/liberation2") / name,
    ]:
        if path.exists():
            return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()


def draw_scene(scene, index, destination):
    image = Image.new("RGB", (WIDTH, HEIGHT), (8, 10, 18))
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        shade = int(10 + 20 * y / HEIGHT)
        draw.line((0, y, WIDTH, y), fill=(shade // 2, shade // 2, shade))
    draw.rectangle((45, 115, 245, 390), fill=(12, 24, 42), outline=(55, 68, 87), width=5)
    draw.line((145, 118, 145, 388), fill=(45, 57, 75), width=4)
    draw.line((48, 250, 242, 250), fill=(45, 57, 75), width=4)
    draw.ellipse((75, 145, 135, 205), fill=(175, 190, 202))
    draw.rectangle((0, 700, WIDTH, HEIGHT), fill=(17, 18, 26))
    draw.line((0, 700, WIDTH, 700), fill=(65, 59, 60), width=3)
    draw.rectangle((65, 590, 475, 735), fill=(48, 35, 32), outline=(91, 67, 57), width=5)
    draw.rectangle((85, 735, 110, 825), fill=(35, 28, 27))
    draw.rectangle((425, 735, 450, 825), fill=(35, 28, 27))
    draw.ellipse((205, 365, 345, 515), fill=(164, 125, 103))
    draw.pieslice((198, 345, 352, 490), 180, 360, fill=(20, 19, 23))
    draw.rounded_rectangle((160, 485, 390, 790), radius=75, fill=(43, 48, 58), outline=(76, 80, 90), width=4)
    draw.ellipse((245, 425, 260, 440), fill=(12, 12, 15))
    draw.ellipse((292, 425, 307, 440), fill=(12, 12, 15))
    draw.arc((255, 445, 300, 480), 15, 165, fill=(55, 30, 30), width=3)
    if index >= 3:
        sx = 360 if index < 5 else 315
        draw.ellipse((sx, 260, sx + 150, 490), fill=(3, 4, 8))
        draw.polygon([(sx + 20, 430), (sx - 20, 690), (sx + 190, 690), (sx + 120, 430)], fill=(3, 4, 8))
    draw.rounded_rectangle((355, 610, 425, 735), radius=12, fill=(5, 7, 12), outline=(130, 140, 155), width=4)
    draw.rectangle((365, 630, 415, 700), fill=(30, 48, 62))
    if index == 1:
        draw.text((369, 650), "CALL", font=_font(12, True), fill=(225, 225, 235))
    elif index >= 4:
        draw.text((365, 650), "BEHIND", font=_font(10, True), fill=(230, 65, 65))
    draw.rounded_rectangle((350, 90, 490, 150), radius=10, fill=(7, 8, 12), outline=(75, 80, 95), width=2)
    draw.text((372, 105), "03:00 AM", font=_font(22, True), fill=(220, 220, 225))
    draw.text((30, 875), f"NIGHTMARE FACTORY / SCENE {index + 1}", font=_font(15, True), fill=(155, 160, 175))
    image.save(destination)


def _tone(samples, start, duration, frequency, amplitude, decay=5.0, phase=0.0):
    first = max(0, int(start * SAMPLE_RATE))
    last = min(len(samples), int((start + duration) * SAMPLE_RATE))
    for pos in range(first, last):
        t = (pos - first) / SAMPLE_RATE
        envelope = math.exp(-decay * t) * min(1.0, t * 35.0)
        samples[pos] += amplitude * envelope * math.sin(2 * math.pi * frequency * t + phase)


def _impact(samples, start, amplitude=0.22):
    _tone(samples, start, 0.75, 58, amplitude, decay=5.5)
    _tone(samples, start, 0.35, 145, amplitude * 0.45, decay=11.0)
    first = max(0, int(start * SAMPLE_RATE))
    last = min(len(samples), int((start + 0.22) * SAMPLE_RATE))
    rng = random.Random(int(start * 1000) + 71)
    for pos in range(first, last):
        t = (pos - first) / SAMPLE_RATE
        samples[pos] += rng.uniform(-1, 1) * amplitude * 0.12 * math.exp(-22 * t)


def _swell(samples, start, duration, make, amplitude, curve=None):
    """Add a generated sound with a fade-in/fade-out (or custom) envelope."""
    first = max(0, int(start * SAMPLE_RATE))
    last = min(len(samples), int((start + duration) * SAMPLE_RATE))
    for pos in range(first, last):
        t = (pos - first) / SAMPLE_RATE
        x = t / duration
        envelope = curve(x) if curve else math.sin(math.pi * x) ** 2
        samples[pos] += amplitude * envelope * make(t)


def _horror_layers(samples, duration):
    """Wind, eerie pad, heartbeat, rising strings and a final jump-scare hit."""
    rng = random.Random(666)
    sine = lambda f, t: math.sin(2 * math.pi * f * t)

    low = 0.0
    for pos in range(len(samples)):
        t = pos / SAMPLE_RATE
        low += 0.035 * (rng.uniform(-1, 1) - low)
        samples[pos] += low * (0.10 + 0.07 * sine(0.11, t))

    # Dissonant minor-second pad that slowly breathes.
    start = 0.0
    while start < duration:
        _swell(samples, start, 8.0,
               lambda t: sine(220, t) + sine(233.1, t) + 0.5 * sine(110.5, t), 0.022)
        start += 6.0

    # Heartbeat that speeds up as the creature approaches.
    beat = 30.0
    while beat < min(duration, 57.5):
        _tone(samples, beat, 0.22, 55, 0.30, decay=14)
        _tone(samples, beat + 0.22, 0.20, 48, 0.22, decay=16)
        beat += max(0.48, 1.15 - (beat - 30.0) * 0.027)

    # Trembling strings, then a riser into the lunge at 58.2 seconds.
    _swell(samples, 40.0, 12.0,
           lambda t: (sine(622, t) + sine(659, t)) * (0.6 + 0.4 * sine(9, t)), 0.035)
    _swell(samples, 54.5, 3.7,
           lambda t: sine(180 + 130 * t, t) + 0.8 * rng.uniform(-1, 1), 0.13,
           curve=lambda x: x ** 3)
    _swell(samples, 58.2, 1.7,
           lambda t: rng.uniform(-1, 1) + sine(740, t) + sine(785, t) + 1.5 * sine(52, t), 0.24,
           curve=lambda x: min(1.0, x * 60) * (1 - x))


def create_soundscape(destination, duration=60):
    """Build a royalty-free synthetic horror bed and timed diegetic sound effects."""
    count = int(duration * SAMPLE_RATE)
    rng = random.Random(20261228)
    samples = [0.0] * count

    # Low, restrained room-tone drone; enough to avoid dead air without masking speech.
    for pos in range(count):
        t = pos / SAMPLE_RATE
        slow_pulse = 0.72 + 0.18 * math.sin(2 * math.pi * 0.075 * t)
        samples[pos] += slow_pulse * (
            0.027 * math.sin(2 * math.pi * 43 * t)
            + 0.014 * math.sin(2 * math.pi * 57.5 * t)
        )
        samples[pos] += rng.uniform(-1, 1) * 0.0018

    # Clock ticks in the opening, phone ringing, digital interference, breath/whispers,
    # approaching footsteps, and a final low-frequency sting.
    for tick in (1.2, 2.2, 3.2, 4.2, 5.2, 6.2, 7.2, 8.2):
        _tone(samples, tick, 0.11, 1450, 0.09, decay=24)
        _tone(samples, tick, 0.08, 920, 0.035, decay=30)

    phone_story = (os.environ.get("STORY") or "daniel") == "daniel"

    for ring in (10.4, 11.35, 12.3, 13.25, 14.2) if phone_story else ():
        _tone(samples, ring, 0.48, 880, 0.11, decay=2.2)
        _tone(samples, ring, 0.48, 1175, 0.075, decay=2.4)

    for glitch in (20.8, 22.1, 23.7, 25.2) if phone_story else ():
        _tone(samples, glitch, 0.24, 190, 0.12, decay=8)
        _tone(samples, glitch, 0.18, 1650, 0.045, decay=12)

    for breath in (31.0, 33.2, 35.6):
        first = int(breath * SAMPLE_RATE)
        last = min(count, int((breath + 0.9) * SAMPLE_RATE))
        for pos in range(first, last):
            t = (pos - first) / SAMPLE_RATE
            envelope = math.sin(math.pi * min(1.0, t / 0.9)) ** 2
            samples[pos] += rng.uniform(-1, 1) * 0.028 * envelope

    for step in (40.4, 42.0, 43.7, 45.5, 47.1):
        _impact(samples, step, 0.12)

    _impact(samples, 51.25, 0.42)
    _tone(samples, 52.0, 1.8, 48, 0.13, decay=1.1)
    _impact(samples, 57.0, 0.34)

    _horror_layers(samples, duration)

    destination.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(destination), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(SAMPLE_RATE)
        frames = bytearray()
        for value in samples:
            clipped = max(-0.92, min(0.92, value))
            frames.extend(struct.pack("<h", int(clipped * 32767)))
        wav.writeframes(frames)
    return destination


async def create_voice(text, voice, destination):
    await edge_tts.Communicate(text, voice, rate="+4%", pitch="-14Hz", volume="+0%").save(str(destination))


def add_music(soundscape, music=Path("music.mp3"), duration=60):
    """Lay a music track, looped if short, under the effects when music.mp3 exists."""
    if not music.exists():
        return soundscape
    mixed = soundscape.with_name("soundscape_with_music.wav")
    run_command([
        "ffmpeg", "-y", "-i", str(soundscape), "-stream_loop", "-1", "-i", str(music),
        "-filter_complex",
        f"[1:a]loudnorm=I=-28:TP=-6,afade=t=out:st={duration - 2}:d=2[m];"
        "[0:a]volume=0.5[fx];[fx][m]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.92",
        "-t", str(duration), "-ar", str(SAMPLE_RATE), "-ac", "1", str(mixed),
    ])
    return mixed


def voice_filter(voice_file):
    """Speed up narration that would overrun its scene, then pad with silence."""
    tempo = max(1.0, media_seconds(voice_file) / (SCENE_SECONDS - 0.3))
    return (f"[2:a]atempo={tempo:.3f},aecho=0.8:0.7:55:0.16,loudnorm=I=-14:TP=-2,aresample=44100,"
            "apad,asplit=2[voice][key];")


def _render_clip(frame_pattern, first_frame, voice_file, soundscape, clip, scene_index):
    start = scene_index * SCENE_SECONDS
    audio_filter = (
        voice_filter(voice_file) +
        "[1:a]volume=0.6[ambience];"
        "[ambience][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[ducked];"
        "[ducked][voice]amix=inputs=2:duration=first:dropout_transition=0,"
        "alimiter=limit=0.92[audio]"
    )
    run_command([
        "ffmpeg", "-y",
        "-framerate", "24", "-start_number", "1", "-i", str(frame_pattern),
        "-ss", str(start), "-t", str(SCENE_SECONDS), "-i", str(soundscape),
        "-i", str(voice_file),
        "-filter_complex", audio_filter,
        "-map", "0:v:0", "-map", "[audio]",
        "-vf", "scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,format=yuv420p",
        "-t", str(SCENE_SECONDS), "-r", str(FPS),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
        "-c:a", "aac", "-b:a", "160k", str(clip),
    ])


def render(language="en", output_root="output"):
    if language not in VOICE_MAP:
        raise ValueError(f"Unsupported language: {language}")
    if not VOICE_MAP[language].startswith(VOICE_LOCALES[language] + "-"):
        raise ValueError(f"Voice locale mismatch for {language}: {VOICE_MAP[language]}")

    root = Path(output_root)
    story_path = root / "stories" / f"story_{language}.json"
    if not story_path.exists():
        raise FileNotFoundError(f"Story manifest not found: {story_path}")
    scenes = json.loads(story_path.read_text(encoding="utf-8"))["scenes"]
    if len(scenes) != 6:
        raise ValueError("The renderer expects exactly six scenes.")

    work = root / "render_work" / language
    work.mkdir(parents=True, exist_ok=True)
    subtitle_path = root / "videos" / f"{language}.srt"
    subtitle_path.parent.mkdir(parents=True, exist_ok=True)

    soundscape = add_music(create_soundscape(work / "horror_soundscape.wav", duration=60))
    clips = []
    for index, scene in enumerate(scenes):
        frame = work / f"scene_{index + 1}.png"
        frame_pattern = work / f"scene_{index + 1}_frame_%04d.png"
        first_3d_frame = work / f"scene_{index + 1}_frame_0001.png"
        voice_file = work / f"voice_{index + 1}.mp3"
        clip = work / f"clip_{index + 1}.mp4"

        asyncio.run(create_voice(scene["narration"], VOICE_MAP[language], voice_file))
        if not first_3d_frame.exists() and os.environ.get("REQUIRE_3D") == "1":
            raise FileNotFoundError(f"Missing 3D frames for scene {index + 1}; refusing static fallback")
        if first_3d_frame.exists():
            _render_clip(frame_pattern, first_3d_frame, voice_file, soundscape, clip, index)
            for rendered_frame in work.glob(f"scene_{index + 1}_frame_*.png"):
                rendered_frame.unlink()
        else:
            if not frame.exists():
                draw_scene(scene, index, frame)
            zoom = "scale=720:1280,zoompan=z='min(zoom+0.0007,1.08)':d=250:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=540x960:fps=25,format=yuv420p"
            audio_filter = (
                voice_filter(voice_file) +
                "[1:a]volume=0.6[ambience];"
                "[ambience][key]sidechaincompress=threshold=0.02:ratio=8:attack=15:release=400[ducked];"
                "[ducked][voice]amix=inputs=2:duration=first:dropout_transition=0,"
                "alimiter=limit=0.92[audio]"
            )
            run_command([
                "ffmpeg", "-y", "-loop", "1", "-i", str(frame),
                "-ss", str(index * SCENE_SECONDS), "-t", str(SCENE_SECONDS), "-i", str(soundscape),
                "-i", str(voice_file), "-filter_complex", audio_filter,
                "-map", "0:v:0", "-map", "[audio]", "-vf", zoom,
                "-t", str(SCENE_SECONDS), "-r", str(FPS),
                "-c:v", "libx264", "-preset", "veryfast", "-crf", "24",
                "-c:a", "aac", "-b:a", "160k", str(clip),
            ])
        clips.append(clip)

    voice_seconds = [media_seconds(work / f"voice_{i}.mp3") for i in range(1, len(scenes) + 1)]
    subtitle_path.write_text(build_srt(build_captions(scenes, voice_seconds)), encoding="utf-8")

    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips), encoding="utf-8")
    final_path = root / "videos" / f"nightmare_factory_{language}.mp4"
    font = "Noto Sans Devanagari" if language == "hi" else "DejaVu Sans"
    sub_path = str(subtitle_path.resolve()).replace("\\", "\\\\").replace(":", "\\:")
    run_command([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vf", f"subtitles='{sub_path}':force_style='FontName={font},FontSize=13,Bold=1,Outline=1.5,Alignment=2,MarginV=55'",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "23",
        "-af", "loudnorm=I=-14:TP=-1.5:LRA=11", "-ar", "44100",
        "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", str(final_path),
    ])
    return final_path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", choices=VOICE_MAP, default="en")
    parser.add_argument("--output", default="output")
    args = parser.parse_args()
    print(f"Video ready: {render(args.language, args.output)}")


if __name__ == "__main__":
    main()
