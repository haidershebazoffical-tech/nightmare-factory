"""Stop the pipeline when a finished video has an obvious technical problem."""
import json
import re
import subprocess
import sys


def run(*command):
    return subprocess.run(command, capture_output=True, text=True, check=True)


def check(path):
    info = json.loads(run("ffprobe", "-v", "error", "-show_streams", "-show_format",
                          "-of", "json", path).stdout)
    problems = []
    kinds = {stream["codec_type"] for stream in info["streams"]}
    if not {"video", "audio"} <= kinds:
        return ["manca il video o l'audio"]
    duration = float(info["format"]["duration"])
    if not 58 <= duration <= 62:
        problems.append(f"durata sbagliata: {duration:.1f} s")
    log = run("ffmpeg", "-hide_banner", "-nostats", "-i", path,
              "-vf", "blackdetect=d=3:pix_th=0.04", "-af", "ebur128", "-f", "null", "-").stderr
    loudness = float(re.findall(r"I:\s+(-?[\d.]+) LUFS", log)[-1])
    if not -19 <= loudness <= -10:
        problems.append(f"volume fuori misura: {loudness} LUFS")
    black = sum(float(value) for value in re.findall(r"black_duration:([\d.]+)", log))
    if black > 6:
        problems.append(f"schermo nero per {black:.0f} s")
    return problems


if __name__ == "__main__":
    found = check(sys.argv[1])
    print("\n".join(found) or "Controllo superato.")
    sys.exit(1 if found else 0)
