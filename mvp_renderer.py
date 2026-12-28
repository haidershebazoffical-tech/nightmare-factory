"""Fast, single-language MVP: a short narrated horror video without Blender."""
import argparse
import asyncio
import json
import subprocess
from pathlib import Path

import edge_tts
from PIL import Image, ImageDraw, ImageFont

from video_renderer import VOICE_MAP, create_soundscape
from nightmare_audio import build_word_srt, create_sfx_track

WIDTH, HEIGHT = 540, 960
DURATION = 30
SCENES = [
    {
        "narration": "Alle tre di notte, Marta sentì bussare alla porta. Tre colpi lenti. Ma viveva al dodicesimo piano.",
        "visual": "door",
    },
    {
        "narration": "Guardò dallo spioncino. Nel corridoio non c'era nessuno. Poi il telefono vibrò: Non aprire. Sono già dentro.",
        "visual": "phone",
    },
    {
        "narration": "Marta si voltò lentamente. La porta dell'armadio era aperta. E dall'oscurità, qualcuno bussò ancora.",
        "visual": "closet",
    },
]


def font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    candidates = [
        Path("/usr/share/fonts/truetype/dejavu") / name,
        Path("/usr/share/fonts/truetype/liberation2") / name,
    ]
    for candidate in candidates:
        if candidate.exists():
            return ImageFont.truetype(str(candidate), size)
    return ImageFont.load_default()


def draw_frame(kind, destination):
    """Draw a deliberately graphic, high-contrast horror storyboard frame."""
    image = Image.new("RGB", (WIDTH, HEIGHT), (5, 7, 13))
    draw = ImageDraw.Draw(image)
    # Dim wall and floor planes.
    draw.rectangle((0, 0, WIDTH, 720), fill=(13, 17, 27))
    draw.polygon([(0, 720), (WIDTH, 720), (WIDTH, HEIGHT), (0, HEIGHT)], fill=(20, 19, 24))
    # Narrow cold light from the hallway.
    draw.polygon([(185, 90), (355, 90), (470, 720), (70, 720)], fill=(26, 34, 48))
    if kind == "door":
        draw.rectangle((155, 150, 385, 735), fill=(48, 37, 34), outline=(115, 91, 77), width=8)
        draw.rectangle((180, 180, 360, 700), outline=(82, 65, 57), width=5)
        draw.ellipse((340, 435, 365, 460), fill=(190, 155, 105))
        draw.text((40, 70), "03:00", font=font(54, True), fill=(205, 211, 221))
    elif kind == "phone":
        draw.rounded_rectangle((125, 210, 415, 700), radius=38, fill=(2, 4, 8), outline=(130, 145, 165), width=7)
        draw.rounded_rectangle((150, 250, 390, 650), radius=18, fill=(16, 29, 42))
        draw.text((180, 320), "MESSAGGIO", font=font(20, True), fill=(150, 185, 205))
        draw.text((178, 385), "NON", font=font(46, True), fill=(230, 65, 65))
        draw.text((178, 445), "APRIRE.", font=font(46, True), fill=(230, 65, 65))
        draw.text((178, 525), "SONO GIA' DENTRO.", font=font(17, True), fill=(225, 225, 230))
    else:
        draw.rectangle((120, 155, 420, 745), fill=(3, 4, 8), outline=(85, 75, 70), width=9)
        draw.rectangle((145, 180, 395, 720), fill=(7, 8, 13))
        # Two barely visible eyes inside the closet.
        draw.ellipse((215, 370, 245, 390), fill=(210, 205, 185))
        draw.ellipse((300, 370, 330, 390), fill=(210, 205, 185))
        draw.polygon([(195, 735), (220, 480), (325, 480), (365, 735)], fill=(1, 2, 5))
    # Reserve a dedicated caption panel so subtitles never cover the scene artwork.
    draw.rectangle((0, 780, WIDTH, HEIGHT), fill=(2, 3, 7))
    draw.line((28, 780, WIDTH - 28, 780), fill=(48, 52, 62), width=2)
    image.save(destination)


async def synthesize(text, voice, destination):
    await edge_tts.Communicate(text, voice, rate="+3%").save(str(destination))


def render(language="it", output_root="output"):
    if language not in VOICE_MAP:
        raise ValueError(f"Unsupported language: {language}")
    if language != "it":
        raise ValueError("The first MVP is intentionally Italian-only.")
    root = Path(output_root)
    work = root / "mvp_work"
    work.mkdir(parents=True, exist_ok=True)
    videos = root / "videos"
    videos.mkdir(parents=True, exist_ok=True)
    ambience = create_soundscape(work / "mvp_soundscape.wav", duration=DURATION)
    effects = create_sfx_track(
        work / "mvp_purffle_effects.wav",
        duration=DURATION,
        scene_starts=[10, 20],
        extra_events=[(28.5, "hit")],
    )
    clips = []
    subtitle_scenes = []
    for index, scene in enumerate(SCENES):
        start, end = index * 10, (index + 1) * 10
        image = work / f"mvp_scene_{index + 1}.png"
        voice = work / f"mvp_voice_{index + 1}.mp3"
        clip = work / f"mvp_clip_{index + 1}.mp4"
        draw_frame(scene["visual"], image)
        asyncio.run(synthesize(scene["narration"], VOICE_MAP[language], voice))
        audio = (
            "[1:a]atrim=duration=10,volume=0.68[ambience];"
            "[2:a]atrim=duration=10,volume=1.0[voice];"
            "[3:a]volume=0.30[sfx];"
            "[ambience][voice][sfx]amix=inputs=3:duration=longest:dropout_transition=0,"
            "alimiter=limit=0.92[a]"
        )
        subprocess.run([
            "ffmpeg", "-y", "-loop", "1", "-i", str(image),
            "-ss", str(start), "-t", "10", "-i", str(ambience),
            "-i", str(voice), "-ss", str(start), "-t", "10", "-i", str(effects),
            "-filter_complex", audio,
            "-map", "0:v:0", "-map", "[a]",
            "-vf", (
                "scale=720:1280,"
                + (
                    "zoompan=z='1+0.0007*on+0.003*sin(on/18)':d=250:"
                    "x='iw/2-(iw/zoom/2)+3*sin(on/22)':y='ih/2-(ih/zoom/2)':s=540x960:fps=25,"
                    if index == 0 else
                    "zoompan=z='1+0.00045*on+0.010*sin(on/10)':d=250:"
                    "x='iw/2-(iw/zoom/2)+7*sin(on/16)':y='ih/2-(ih/zoom/2)+3*sin(on/21)':s=540x960:fps=25,"
                    if index == 1 else
                    "zoompan=z='1+0.0010*on+0.006*sin(on/8)':d=250:"
                    "x='iw/2-(iw/zoom/2)+5*sin(on/13)':y='ih/2-(ih/zoom/2)':s=540x960:fps=25,"
                )
                + "eq=brightness='0.018*sin(2*PI*t/2.6)',format=yuv420p"
            ),
            "-t", "10", "-r", "25", "-c:v", "libx264", "-preset", "ultrafast",
            "-crf", "25", "-c:a", "aac", "-b:a", "128k", str(clip)
        ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        clips.append(clip)
        subtitle_scenes.append({"start": start, "end": end, "narration": scene["narration"]})

    subtitle = videos / "nightmare_factory_mvp_it.srt"
    subtitle.write_text(build_word_srt(subtitle_scenes, language, max_words=1, max_chars=18), encoding="utf-8")
    concat = work / "concat.txt"
    concat.write_text("".join(f"file '{clip.resolve()}'\n" for clip in clips), encoding="utf-8")
    final = videos / "nightmare_factory_mvp_it.mp4"
    subtitle_filter = str(subtitle.resolve()).replace("\\", "\\\\").replace(":", "\\:")
    subprocess.run([
        "ffmpeg", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
        "-vf", f"subtitles='{subtitle_filter}':force_style='FontName=DejaVu Sans,FontSize=19,Bold=1,Outline=2,Shadow=0,BorderStyle=1,Alignment=2,MarginV=48'",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "24",
        "-c:a", "aac", "-b:a", "128k", "-movflags", "+faststart", str(final)
    ], check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if not final.exists() or final.stat().st_size == 0:
        raise RuntimeError("MVP MP4 was not created.")
    return final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language", default="it")
    parser.add_argument("--output", default="output")
    args = parser.parse_args()
    print(render(args.language, args.output))


if __name__ == "__main__":
    main()
