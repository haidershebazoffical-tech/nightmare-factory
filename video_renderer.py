"""Create a 60-second narrated horror short using Blender-rendered 3D scenes."""
import argparse, asyncio, json, subprocess
from pathlib import Path
import edge_tts
from PIL import Image, ImageDraw, ImageFont

WIDTH, HEIGHT, FPS = 540, 960, 25
VOICE_MAP = {"en":"en-US-GuyNeural","it":"it-IT-DiegoNeural","de":"de-DE-ConradNeural","hi":"hi-IN-MadhurNeural"}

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
        lines.extend([str(index), f"{subtitle_timestamp(scene['start'])} --> {subtitle_timestamp(scene['end'])}", scene["narration"], ""])
    return "\n".join(lines)

def _font(size, bold=False):
    name = "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"
    for path in [Path("/usr/share/fonts/truetype/dejavu")/name, Path("/usr/share/fonts/truetype/liberation2")/name]:
        if path.exists(): return ImageFont.truetype(str(path), size)
    return ImageFont.load_default()

def draw_scene(scene, index, destination):
    image = Image.new("RGB", (WIDTH, HEIGHT), (8,10,18))
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        shade = int(10 + 20*y/HEIGHT)
        draw.line((0,y,WIDTH,y), fill=(shade//2,shade//2,shade))
    draw.rectangle((45,115,245,390), fill=(12,24,42), outline=(55,68,87), width=5)
    draw.line((145,118,145,388), fill=(45,57,75), width=4)
    draw.line((48,250,242,250), fill=(45,57,75), width=4)
    draw.ellipse((75,145,135,205), fill=(175,190,202))
    draw.rectangle((0,700,WIDTH,HEIGHT), fill=(17,18,26))
    draw.line((0,700,WIDTH,700), fill=(65,59,60), width=3)
    draw.rectangle((65,590,475,735), fill=(48,35,32), outline=(91,67,57), width=5)
    draw.rectangle((85,735,110,825), fill=(35,28,27))
    draw.rectangle((425,735,450,825), fill=(35,28,27))
    draw.ellipse((205,365,345,515), fill=(164,125,103))
    draw.pieslice((198,345,352,490),180,360,fill=(20,19,23))
    draw.rounded_rectangle((160,485,390,790),radius=75,fill=(43,48,58),outline=(76,80,90),width=4)
    draw.ellipse((245,425,260,440),fill=(12,12,15))
    draw.ellipse((292,425,307,440),fill=(12,12,15))
    draw.arc((255,445,300,480),15,165,fill=(55,30,30),width=3)
    if index >= 3:
        sx = 360 if index < 5 else 315
        draw.ellipse((sx,260,sx+150,490),fill=(3,4,8))
        draw.polygon([(sx+20,430),(sx-20,690),(sx+190,690),(sx+120,430)],fill=(3,4,8))
    draw.rounded_rectangle((355,610,425,735),radius=12,fill=(5,7,12),outline=(130,140,155),width=4)
    draw.rectangle((365,630,415,700),fill=(30,48,62))
    if index == 1: draw.text((369,650),"CALL",font=_font(12,True),fill=(225,225,235))
    elif index >= 4: draw.text((365,650),"BEHIND",font=_font(10,True),fill=(230,65,65))
    draw.rounded_rectangle((350,90,490,150),radius=10,fill=(7,8,12),outline=(75,80,95),width=2)
    draw.text((372,105),"03:00 AM",font=_font(22,True),fill=(220,220,225))
    draw.text((30,875),f"NIGHTMARE FACTORY / SCENE {index+1}",font=_font(15,True),fill=(155,160,175))
    image.save(destination)

async def create_voice(text, voice, destination):
    await edge_tts.Communicate(text, voice).save(str(destination))

def render(language="en", output_root="output"):
    if language not in VOICE_MAP: raise ValueError(f"Unsupported language: {language}")
    root = Path(output_root)
    story_path = root/"stories"/f"story_{language}.json"
    if not story_path.exists(): raise FileNotFoundError(f"Story manifest not found: {story_path}")
    scenes = json.loads(story_path.read_text(encoding="utf-8"))["scenes"]
    if len(scenes) != 6: raise ValueError("The renderer expects exactly six scenes.")
    work = root/"render_work"/language
    work.mkdir(parents=True,exist_ok=True)
    subtitle_path = root/"videos"/f"{language}.srt"
    subtitle_path.parent.mkdir(parents=True,exist_ok=True)
    subtitle_path.write_text(build_srt(scenes),encoding="utf-8")
    clips = []
    for index, scene in enumerate(scenes):
        frame=work/f"scene_{index+1}.png"; frame_pattern=work/f"scene_{index+1}_frame_%04d.png"; first_3d_frame=work/f"scene_{index+1}_frame_0001.png"; voice_file=work/f"voice_{index+1}.mp3"; clip=work/f"clip_{index+1}.mp4"
        asyncio.run(create_voice(scene["narration"],VOICE_MAP[language],voice_file))
        if first_3d_frame.exists():
            run_command(["ffmpeg","-y","-framerate","12","-start_number","1","-i",str(frame_pattern),"-i",str(voice_file),"-map","0:v:0","-map","1:a:0","-vf","scale=540:960:force_original_aspect_ratio=decrease,pad=540:960:(ow-iw)/2:(oh-ih)/2,format=yuv420p","-af","apad","-t","10","-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","24","-c:a","aac","-b:a","128k",str(clip)])
            for rendered_frame in work.glob(f"scene_{index+1}_frame_*.png"):
                rendered_frame.unlink()
        else:
            if not frame.exists():
                draw_scene(scene,index,frame)
            zoom=("scale=720:1280,zoompan=z='min(zoom+0.0007,1.08)':d=250:x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':s=540x960:fps=25,format=yuv420p")
            run_command(["ffmpeg","-y","-loop","1","-i",str(frame),"-i",str(voice_file),"-vf",zoom,"-af","apad","-t","10","-r",str(FPS),"-c:v","libx264","-preset","veryfast","-crf","24","-c:a","aac","-b:a","128k",str(clip)])
        clips.append(clip)
    concat=work/"concat.txt"
    concat.write_text("".join(f"file '{p.resolve()}'\n" for p in clips),encoding="utf-8")
    final_path=root/"videos"/f"nightmare_factory_{language}.mp4"
    sub_path=str(subtitle_path.resolve()).replace("\\","\\\\").replace(":","\\:")
    run_command(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-vf",f"subtitles='{sub_path}':force_style='FontName=DejaVu Sans,FontSize=22,Outline=2,Alignment=2,MarginV=65'","-c:v","libx264","-preset","veryfast","-crf","23","-c:a","aac","-b:a","128k","-movflags","+faststart",str(final_path)])
    return final_path

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--language",choices=VOICE_MAP,default="en")
    parser.add_argument("--output",default="output")
    args=parser.parse_args()
    print(f"Video ready: {render(args.language,args.output)}")

if __name__ == "__main__": main()
