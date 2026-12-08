#!/usr/bin/env python3
"""把 4 段镜头拼成一条完整悬疑短片（本地 ffmpeg，零 LibTV 积分）。
- 片头 1s「末班车 / 规则怪谈」 + 4 镜硬切 + 片尾 1.5s「关注看下一集 / 你敢坐末班车吗？」
- 统一 816x1456 / 24fps / H.264，重编码可发布
用法: python build_final_video.py <videos_dir> <out_dir>
"""
import subprocess, sys, os

FONT = r"C:/Windows/Fonts/simhei.ttf"

def run(cmd):
    print(">", " ".join(c if isinstance(c,str) else c for c in cmd)[:160])
    r = subprocess.run(cmd, encoding="utf-8")
    if r.returncode != 0:
        raise SystemExit(f"ffmpeg failed: {cmd}")

def main():
    vdir, outdir = sys.argv[1], sys.argv[2]
    os.makedirs(outdir, exist_ok=True)
    W, H, FS = "816", "1456", 24
    shots = ["shot1_hook.mp4", "shot2_driver.mp4", "shot3_ghost.mp4", "shot4_cta.mp4"]

    # 片头
    intro = os.path.join(outdir, "n_intro.mp4")
    fi = os.path.join(outdir, "fi_intro.txt")
    with open(fi, "w", encoding="utf-8") as f:
        f.write(
            f"color=c=black:s={W}x{H}:d=1:r={FS} [base];\n"
            f"[base]drawtext=fontfile='{FONT}':text='末班车':fontcolor=white:fontsize=100:"
            f"x=(w-text_w)/2:y=(h/2-80)[t1];\n"
            f"[t1]drawtext=fontfile='{FONT}':text='规则怪谈':fontcolor=0xffcc00:fontsize=72:"
            f"x=(w-text_w)/2:y=(h/2+60)[t2];\n"
            f"[t2]format=yuv420p[out]\n"
        )
        # lavfi 滤镜图：用 -filter_complex 时 color 是源，不能带 [base] 标签作源
    run(["ffmpeg","-y","-f","lavfi","-i","color=c=black:s=816x1456:d=1:r=24",
         "-filter_complex",
         f"drawtext=fontfile='{FONT}':text='末班车':fontcolor=white:fontsize=100:x=(w-text_w)/2:y=(h/2-80),"
         f"drawtext=fontfile='{FONT}':text='规则怪谈':fontcolor=0xffcc00:fontsize=72:x=(w-text_w)/2:y=(h/2+60),"
         f"format=yuv420p",
         "-c:v","libx264","-pix_fmt","yuv420p","-r",str(FS),intro])

    # 片尾
    outro = os.path.join(outdir, "n_outro.mp4")
    run(["ffmpeg","-y","-f","lavfi","-i","color=c=black:s=816x1456:d=1.5:r=24",
         "-filter_complex",
         f"drawtext=fontfile='{FONT}':text='关注看下一集':fontcolor=white:fontsize=76:x=(w-text_w)/2:y=(h/2-50),"
         f"drawtext=fontfile='{FONT}':text='你敢坐末班车吗？':fontcolor=0xff4444:fontsize=58:x=(w-text_w)/2:y=(h/2+55),"
         f"format=yuv420p",
         "-c:v","libx264","-pix_fmt","yuv420p","-r",str(FS),outro])

    order = [intro]
    for i, s in enumerate(shots, 1):
        p = os.path.join(vdir, s)
        if not os.path.exists(p):
            raise SystemExit(f"missing shot: {p}")
        out = os.path.join(outdir, f"n_shot{i}.mp4")
        run(["ffmpeg","-y","-i",p,"-an",
             "-vf",f"scale={W}:{H},fps={FS},format=yuv420p",
             "-c:v","libx264","-pix_fmt","yuv420p","-r",str(FS),out])
        order.append(out)
    order.append(outro)

    concat = os.path.join(outdir, "concat.txt")
    with open(concat, "w", encoding="utf-8") as f:
        for p in order:
            f.write(f"file '{os.path.abspath(p)}'\n")
    final = os.path.join(outdir, "last-bus-yanxi_final.mp4")
    run(["ffmpeg","-y","-f","concat","-i",concat,"-c:v","libx264","-pix_fmt","yuv420p",
         "-r",str(FS),"-movflags","+faststart",final])
    print("DONE:", final)

if __name__ == "__main__":
    main()
