#!/usr/bin/env python3
"""Generate a procedural horror sound bed and timed SFX using pinned open-source engines."""
from __future__ import annotations
import argparse, json, os, subprocess, sys, time
from pathlib import Path

def run(cmd, cwd=None, env=None):
    subprocess.run(cmd, cwd=cwd, env=env, check=True)

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--duration",type=float,default=60.0)
    parser.add_argument("--output-dir",default="output/audio")
    parser.add_argument("--glorb-dir",default="vendor/audio/glorb")
    parser.add_argument("--sfxforge-dir",default="vendor/audio/sfxforge")
    args=parser.parse_args()
    started=time.perf_counter()
    out=Path(args.output_dir); out.mkdir(parents=True,exist_ok=True)
    glorb=Path(args.glorb_dir).resolve()
    sfx=Path(args.sfxforge_dir).resolve()
    run([sys.executable,str(glorb/"generate.py"),"--mode","horror","--duration",str(args.duration),
         "--quality","standard","--energy","24","--brightness","23","--chaos","58",
         "--seed","281228","--output-dir",str(out.resolve())])
    bed=out/"Glorb_horror.wav"
    if not bed.exists() or bed.stat().st_size<10000: raise RuntimeError("GLORB did not create a valid horror bed")
    effects=[]
    env=os.environ.copy()
    env["PYTHONPATH"]=str(sfx)+os.pathsep+env.get("PYTHONPATH","")
    specs=[
      ("footstep",101,"wood",38.0,0.68),
      ("footstep",102,"wood",40.0,0.68),
      ("footstep",103,"wood",42.0,0.72),
      ("impact",211,"dirt",18.0,0.75),
      ("impact",212,"metal",55.0,0.95),
    ]
    for index,(kind,seed,surface,when,gain) in enumerate(specs,1):
        wav=out/f"sfx_{index}.wav"
        run([sys.executable,"-m","sfxforge","render","--kind",kind,"--seed",str(seed),
             "--surface",surface,"--sample-rate","44100","--output",str(wav.resolve())],
            cwd=sfx,env=env)
        effects.append((wav,when,gain))
    inputs=["-i",str(bed.resolve())]
    filters=["[0:a]volume=0.24,afade=t=in:st=0:d=1.2,afade=t=out:st="+str(max(0,args.duration-4)) + ":d=4[bed]"]
    labels=["[bed]"]
    for i,(wav,when,gain) in enumerate(effects,1):
        inputs += ["-i",str(wav.resolve())]
        delay=int(when*1000)
        filters.append(f"[{i}:a]adelay={delay}|{delay},volume={gain}[s{i}]")
        labels.append(f"[s{i}]")
    filters.append("".join(labels)+f"amix=inputs={len(labels)}:duration=first:dropout_transition=0,alimiter=limit=0.88[mix]")
    mix=out/"horror_audio_mix.wav"
    run(["ffmpeg","-y",*inputs,"-filter_complex",";".join(filters),"-map","[mix]",
         "-t",str(args.duration),"-ar","44100","-ac","2","-c:a","pcm_s16le",str(mix.resolve())])
    elapsed=round(time.perf_counter()-started,3)
    print(json.dumps({"audio_seconds":elapsed,"music_engine":"GLORB","sfx_engine":"SFX Forge",
                      "duration_seconds":args.duration,"effects":len(effects),"mix":str(mix)},indent=2))
if __name__=="__main__": main()
