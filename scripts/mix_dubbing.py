#!/usr/bin/env python3
"""把 edge-tts 配音按时间轴混入已烧字幕+BGM的成片（零 LibTV 积分）。
用法: python scripts/mix_dubbing.py <video_with_subs> <audio_dir> <output>
"""
import os, sys, subprocess

FF = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Links/ffmpeg"
# (文件, 延迟毫秒, atempo)
TRACKS = [
    ("01_lin_intro.mp3", 1200, 1.32),
    ("02_driver.mp3",    4200, 1.20),
    ("03_lin_six.mp3",   7000, 1.15),
    ("04_ghost.mp3",     8300, 1.00),
    ("05_lin_dont.mp3", 13200, 1.00),
    ("06_lin_cta.mp3",  15600, 1.00),
]


def main(video, adir, out):
    cmd = [FF, "-y", "-i", video]
    for name, _, _ in TRACKS:
        cmd += ["-i", os.path.join(adir, name)]
    parts = ["[0:a]volume=0.42[bgm]"]  # BGM 压低给对白让路
    labels = ["[bgm]"]
    for i, (name, delay, tempo) in enumerate(TRACKS, 1):
        label = f"[a{i}]"
        parts.append(
            f"[{i}:a]atempo={tempo},adelay={delay}|{delay},volume=1.0{label}"
        )
        labels.append(label)
    parts.append("".join(labels) + f"amix=inputs={len(labels)}:duration=first:normalize=0[aout]")
    cmd += ["-filter_complex", ";".join(parts), "-map", "0:v", "-map", "[aout]",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-shortest", out]
    print("mixing...")
    subprocess.run(cmd, check=True)
    print("done:", out, os.path.getsize(out), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
