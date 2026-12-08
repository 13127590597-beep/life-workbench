#!/usr/bin/env python3
"""把字幕 + BGM 烧进成片，输出可直接发布的成品。零 LibTV 算力。

用法：
  python scripts/burn_subs_bgm.py <input_video> <output_video> <bgm> [--subs <subs.json>] [--font <fontfile>] [--duration SEC]

依赖：Pillow（字幕渲染）、ffmpeg（在 WinGet Links 或 PATH）。
不传 --subs 时用脚本内 SUBS 常量；传 --subs 时读取 JSON（支持 speaker 说话人标签，格式见 subs-v2.json）。
"""
import os
import sys
import subprocess
import tempfile
import argparse

from PIL import Image, ImageDraw, ImageFont

# ffmpeg 路径（本机 WinGet 安装）
FFMPEG = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Links/ffmpeg.exe"
if not os.path.exists(FFMPEG):
    FFMPEG = "ffmpeg"

W, H = 816, 1456
FPS = 24

# 字幕表：(起始秒, 结束秒, 文本, 样式)  样式: hook / normal / cta
SUBS = [
    (0.0, 1.0,  "末班车 · 规则怪谈", "hook"),
    (1.0, 4.0,  "车上明明只有6个人", "normal"),
    (4.0, 7.0,  "司机却盯着最后一排", "normal"),
    (7.0, 10.0, "嘴角扯了一下", "normal"),
    (10.0, 14.0, "座椅陷了下去", "normal"),
    (14.0, 17.0, "你……也看见我了？", "normal"),
    (17.0, 20.33, "关注看下一集 · 你敢坐末班车吗？", "cta"),
]

COLORS = {
    "hook":   ((255, 214, 90), (0, 0, 0)),      # 金色字 + 黑描边
    "white":  ((255, 255, 255), (0, 0, 0)),     # 白字 + 黑描边（角色台词）
    "normal": ((255, 255, 255), (0, 0, 0)),     # 兼容旧值
    "gold":   ((255, 224, 130), (0, 0, 0)),     # 暖金字（CTA）
    "cta":    ((255, 224, 130), (0, 0, 0)),     # 兼容旧值
}


def font_for(style, path):
    size = {"hook": 92, "white": 62, "normal": 62, "gold": 58, "cta": 58}[style]
    return ImageFont.truetype(path, size)


def render_png(text, style, font_path, out_path, speaker=None):
    """渲染一条字幕为全透明 PNG（仅文字区域不透明），整帧尺寸 W×H。"""
    img = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw = ImageDraw.Draw(img)
    font = font_for(style, font_path)
    fill, stroke = COLORS[style]

    # 说话人标签（小字，暖金）
    if speaker:
        sfont = ImageFont.truetype(font_path, 34)
        stag = "【" + speaker + "】"
        sx, sy = (W - draw.textlength(stag, font=sfont)) / 2, int(H * 0.72) - 175
        for dx, dy in [(-3, 0), (3, 0), (0, -3), (0, 3)]:
            draw.text((sx + dx, sy + dy), stag, font=sfont, fill=(0, 0, 0, 255))
        draw.text((sx, sy), stag, font=sfont, fill=(255, 214, 90, 255))

    # 自动换行（按像素宽度）
    max_w = W - 80
    lines = []
    cur = ""
    for ch in text:
        test = cur + ch
        if draw.textlength(test, font=font) > max_w and cur:
            lines.append(cur)
            cur = ch
        else:
            cur = test
    if cur:
        lines.append(cur)

    line_h = font.size + 16
    total_h = line_h * len(lines)
    # 放在画面下方 1/3 处（竖屏字幕区）
    y0 = int(H * 0.72) - total_h // 2

    for i, line in enumerate(lines):
        tw = draw.textlength(line, font=font)
        x = (W - tw) / 2
        y = y0 + i * line_h
        # 描边（4 方向）
        sw = 6
        for dx, dy in [(-sw, 0), (sw, 0), (0, -sw), (0, sw), (-sw, -sw), (sw, sw), (-sw, sw), (sw, -sw)]:
            draw.text((x + dx, y + dy), line, font=font, fill=(*stroke, 255))
        draw.text((x, y), line, font=font, fill=(*fill, 255))

    img.save(out_path)


def run(cmd, check=True):
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    if check and r.returncode != 0:
        print("CMD FAILED:", " ".join(cmd))
        print(r.stderr[-2000:])
        sys.exit(1)
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output")
    ap.add_argument("bgm")
    ap.add_argument("--font", default=r"C:/Windows/Fonts/simhei.ttf")
    ap.add_argument("--subs", default=None, help="字幕 JSON（含 speaker/display/t0/t1/text）")
    ap.add_argument("--duration", type=float, default=20.33)
    args = ap.parse_args()

    tmp = tempfile.mkdtemp(prefix="subs_")
    print("tmp:", tmp)

    # 1) 渲染所有字幕 PNG
    import json
    if args.subs:
        with open(args.subs, encoding="utf-8") as fh:
            data = json.load(fh)
        subs = [(d["t0"], d["t1"], d["text"], d.get("display", "normal"), d.get("speaker")) for d in data["subs"]]
    else:
        subs = [(t0, t1, text, style, None) for (t0, t1, text, style) in SUBS]
    pngs = []
    for idx, (t0, t1, text, style, speaker) in enumerate(subs):
        p = os.path.join(tmp, f"sub_{idx:02d}.png")
        render_png(text, style, args.font, p, speaker)
        pngs.append((t0, t1, p))

    # 2) 构建 ffmpeg filter_complex：逐条 overlay，用 enable='between(t,t0,t1)' 控时
    filt = []
    inputs = ["-i", args.input]
    for t0, t1, p in pngs:
        inputs += ["-i", p]
    # 音频输入（BGM）放最后
    inputs += ["-stream_loop", "-1", "-i", args.bgm]

    n_img = len(pngs)
    bgm_idx = n_img + 1  # 输入索引：0=video, 1..n=imgs, n+1=bgm
    cur = "0:v"
    for i, (t0, t1, p) in enumerate(pngs, start=1):
        nxt = f"s{i}"
        filt.append(f"[{cur}][{i}:v]overlay=0:0:enable='between(t,{t0},{t1})':format=auto[{nxt}]")
        cur = nxt
    # 视频规整 + BGM 裁剪 + 音量压低(-12dB) + 淡入淡出
    fade_out_start = max(args.duration - 1.3, 0.1)
    filt.append(f"[{cur}]format=yuv420p,setsar=1[vout]")
    filt.append(f"[{bgm_idx}:a]atrim=0:{args.duration},asetpts=PTS-STARTPTS,volume=0.25,afade=t=in:st=0:d=0.5,afade=t=out:st={fade_out_start}:d=1.3[aout]")
    fc = ";".join(filt)

    cmd = [FFMPEG, "-y"] + inputs + [
        "-filter_complex", fc,
        "-map", "[vout]", "-map", "[aout]",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k", "-shortest",
        "-movflags", "+faststart", args.output,
    ]
    print("burning...")
    run(cmd)

    # 3) 验证
    r = run([FFMPEG, "-i", args.output], check=False)
    for line in r.stderr.splitlines():
        if "Duration" in line or "Stream" in line:
            print(line.strip())
    print("DONE:", args.output, os.path.getsize(args.output), "bytes")


if __name__ == "__main__":
    main()
