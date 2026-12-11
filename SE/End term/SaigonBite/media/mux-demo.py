"""Mux recorded Playwright WebM video with exact-aligned narration into SaigonBite_Demo.mp4."""
import json
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
RAW = HERE / "raw"
AUDIO = RAW / "audio"
OUT = HERE / "SaigonBite_Demo.mp4"

timeline = json.loads((RAW / "timeline.json").read_text(encoding="utf-8"))
segments = {s["id"]: s for s in json.loads((AUDIO / "segments.json").read_text(encoding="utf-8"))}

webm_path = RAW / timeline["video"]
assert webm_path.exists(), f"Missing {webm_path}"

inputs = ["-i", str(webm_path)]
filter_parts = []
mix_labels = []

for idx, beat in enumerate(timeline["timeline"], start=1):
    seg = segments[beat["id"]]
    audio_path = Path(seg["file"])
    if not audio_path.is_absolute():
        audio_path = AUDIO / audio_path
    assert audio_path.exists(), f"Missing beat audio: {audio_path}"
    inputs.extend(["-i", str(audio_path)])
    delay = max(0, int(beat["startMs"]))
    filter_parts.append(f"[{idx}:a]adelay={delay}|{delay}[a{idx}]")
    mix_labels.append(f"[a{idx}]")

filter_complex = ";".join(filter_parts) + f";{''.join(mix_labels)}amix=inputs={len(mix_labels)}:normalize=0[aout]"

cmd = [
    "ffmpeg", "-y",
    *inputs,
    "-filter_complex", filter_complex,
    "-map", "0:v:0",
    "-map", "[aout]",
    "-c:v", "libx264", "-preset", "medium", "-crf", "22", "-pix_fmt", "yuv420p",
    "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
    "-movflags", "+faststart",
    str(OUT),
]
print("Running:", " ".join(cmd[:8]), "... ->", OUT)
subprocess.run(cmd, check=True)
print("Done:", OUT, OUT.stat().st_size, "bytes")
