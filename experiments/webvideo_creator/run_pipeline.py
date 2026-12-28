#!/usr/bin/env python3
"""Run video and procedural audio generation concurrently, then mux without re-encoding video."""
from __future__ import annotations
import argparse, json, re, subprocess, sys, time
from pathlib import Path

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--duration-ms",type=int,default=60000)
    p.add_argument("--width",type=int,default=720)
    p.add_argument("--height",type=int,default=1280)
    p.add_argument("--fps",type=int,default=30)
    p.add_argument("--output",default="../../output/videos/webvideo_creator_benchmark.mp4")
    p.add_argument("--audio-dir",default="../../output/audio")
    a=p.parse_args()
    out=Path(a.output).resolve(); out.parent.mkdir(parents=True,exist_ok=True)
    silent=out.with_name(out.stem+"_silent.mp4")
    audio_dir=Path(a.audio_dir).resolve(); audio_dir.mkdir(parents=True,exist_ok=True)
    root=Path(__file__).resolve().parent
    audio_cmd=[sys.executable,str(root/"build_audio.py"),"--duration",str(a.duration_ms/1000),
               "--output-dir",str(audio_dir),"--glorb-dir","vendor/audio/glorb","--sfxforge-dir","vendor/audio/sfxforge"]
    video_cmd=["node",str(root/"render_benchmark.mjs"),"--duration",str(a.duration_ms),
               "--width",str(a.width),"--height",str(a.height),"--fps",str(a.fps),"--output",str(silent)]
    started=time.perf_counter()
    audio=subprocess.Popen(audio_cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    render_started=time.perf_counter()
    video=subprocess.run(video_cmd,cwd=root,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    render_seconds=round(time.perf_counter()-render_started,3)
    audio_out,_=audio.communicate()
    print("=== VIDEO RENDER LOG ===",flush=True); print(video.stdout,flush=True)
    print("=== AUDIO GENERATION LOG ===",flush=True); print(audio_out,flush=True)
    if video.returncode: raise SystemExit(f"Video render failed with exit {video.returncode}")
    if audio.returncode: raise SystemExit(f"Audio generation failed with exit {audio.returncode}")
    audio_json=re.findall(r'"audio_seconds"\\s*:\\s*([0-9.]+)',audio_out)
    audio_seconds=float(audio_json[-1]) if audio_json else None
    mix=audio_dir/"horror_audio_mix.wav"
    mux_started=time.perf_counter()
    subprocess.run(["ffmpeg","-y","-i",str(silent),"-i",str(mix),"-map","0:v:0","-map","1:a:0",
        "-c:v","copy","-c:a","aac","-b:a","160k","-shortest","-movflags","+faststart",str(out)],check=True)
    mux_seconds=round(time.perf_counter()-mux_started,3)
    total=round(time.perf_counter()-started,3)
    report={"duration_seconds":a.duration_ms/1000,"resolution":f"{a.width}x{a.height}","fps":a.fps,
            "render_seconds":render_seconds,"audio_generation_seconds":audio_seconds,"mux_seconds":mux_seconds,
            "total_pipeline_seconds":total,"within_60_second_target":total<=60,
            "video_engine":"WebVideoCreator + Three.js","music_engine":"GLORB","sfx_engine":"SFX Forge",
            "final_video":str(out)}
    report_path=out.with_suffix(".benchmark.json")
    report_path.write_text(json.dumps(report,indent=2),encoding="utf-8")
    print("=== PIPELINE BENCHMARK ===",flush=True); print(json.dumps(report,indent=2),flush=True)
if __name__=="__main__": main()
