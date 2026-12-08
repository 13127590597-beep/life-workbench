#!/usr/bin/env python3
"""交付前自检门：对成片/字幕/工程包做硬失败 + 软警告检查。
用法: python self_check.py <project_dir> [--platform douyin] [--json out.json]

project_dir 约定：
  final/*_READY*.mp4 或 *_FINAL*.mp4   成片
  subs*.json                           字幕（含 subs / t0 / t1 / text / speaker）
  storyboard*.json                     分镜
  characters/                          素材图
返回值：0=全通过 1=有FAIL 2=仅WARN
"""
import os, sys, json, re, glob, subprocess, argparse

FF = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Links/ffmpeg"
FFPROBE = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Links/ffprobe"

BANNED = ["最后3单", "抢完下架", "原价9999", "包过", "包治", "无效退款",
          "国家级", "最高级", "第一品牌", "鬼", "死", "血", "杀"]
SOFT_WORDS = ["点赞", "转发", "扣1"]

results = []
def check(level, item, ok, detail=""):
    results.append({"level": level, "item": item, "ok": bool(ok), "detail": detail})


def probe(path):
    out = subprocess.run([FFPROBE, "-v", "error", "-show_entries",
                          "format=duration:stream=index,codec_type,width,height,bit_rate",
                          "-of", "json", path], capture_output=True, text=True)
    try:
        return json.loads(out.stdout)
    except Exception:
        return {}


def load_subs(d):
    for p in sorted(glob.glob(os.path.join(d, "subs*.json"))):
        try:
            data = json.load(open(p, encoding="utf-8"))
            subs = data.get("subs", data if isinstance(data, list) else [])
            if subs:
                return p, subs
        except Exception:
            pass
    return None, []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project_dir")
    ap.add_argument("--platform", default="douyin")
    ap.add_argument("--json", default=None)
    args = ap.parse_args()
    d = args.project_dir

    # 1) 成片存在且可解码
    vids = [v for v in glob.glob(os.path.join(d, "final", "*.mp4"))
            if ("READY" in v or "FINAL" in v) and "enhanced" not in v and "v3_subs" not in v]
    # 优先 FINAL-v3 > READY-v2 > READY，按修改时间取最新
    vids.sort(key=os.path.getmtime)
    check("FAIL", "成片存在", len(vids) > 0, str(vids[-1]) if vids else "无 READY/FINAL mp4")
    if not vids:
        return emit(args)
    v = vids[-1]
    info = probe(v)
    streams = info.get("streams", [])
    vs = [s for s in streams if s.get("codec_type") == "video"]
    au = [s for s in streams if s.get("codec_type") == "audio"]
    dur = float(info.get("format", {}).get("duration", 0))
    check("FAIL", "视频流可解码", len(vs) > 0)

    # 2) 画幅 9:16
    if vs:
        w, h = vs[0].get("width", 0), vs[0].get("height", 0)
        ratio = w / h if h else 0
        check("FAIL", "竖屏9:16", abs(ratio - 9/16) < 0.02, f"{w}x{h} ratio={ratio:.3f}")
        check("WARN", "分辨率≥720p", h >= 720, f"{w}x{h}")

    # 3) 时长
    check("FAIL", "时长≥5s", dur >= 5, f"{dur:.2f}s")
    check("WARN", "时长≤60s(抖音短剧)", dur <= 60, f"{dur:.2f}s")

    # 4) 音轨
    check("FAIL", "音轨存在", len(au) > 0, f"audio streams={len(au)}")

    # 5) 字幕结构
    spath, subs = load_subs(d)
    check("FAIL", "字幕文件存在", bool(spath), spath or "无 subs*.json")
    bad_t = [s for s in subs if float(s.get("t0", 0)) >= float(s.get("t1", 0))]
    check("FAIL", "字幕时间轴有效", len(bad_t) == 0, f"bad={len(bad_t)}")

    # 6) 违禁词（字幕全文）
    all_text = " ".join(str(s.get("text", "")) for s in subs)
    hits = [w for w in BANNED if w in all_text]
    check("FAIL", "违禁词扫描", len(hits) == 0, f"命中={hits}" if hits else "clean")

    # 7) AI 标注提醒（发布包）
    packs = glob.glob(os.path.join(d, "publish-pack*.md"))
    pack_txt = "".join(open(p, encoding="utf-8").read() for p in packs)
    check("WARN", "AI生成标注提醒", "AI生成" in pack_txt or "AI 生成" in pack_txt,
          "publish-pack 需含 AI 生成声明")

    # 8) 钩子 ≤3s
    first = min((float(s.get("t0", 99)) for s in subs), default=99)
    check("WARN", "开篇钩子≤3s", first <= 3.0, f"first t0={first}")

    # 9) 台词密度
    lines = [str(s.get("text", "")) for s in subs if s.get("speaker")]
    if lines:
        avg = sum(len(x) for x in lines) / len(lines)
        over = sum(1 for x in lines if len(x) > 15)
        check("WARN", "台词均长≤15字", avg <= 15, f"avg={avg:.1f}")
        check("WARN", "长句占比<20%", over / len(lines) < 0.2, f"over={over}/{len(lines)}")
        check("WARN", "对白覆盖率≥60%", len(lines) / max(len(subs), 1) >= 0.6,
              f"{len(lines)}/{len(subs)}")
    else:
        check("WARN", "对白覆盖率≥60%", False, "无 speaker 字段")

    # 10) 反转/冲突 + CTA 引导
    check("WARN", "反转/冲突点存在", any(k in all_text for k in ["？", "!", "！", "看见", "还在", "敢"]),
          "检查是否有预期违背句")
    cta = [s for s in subs if float(s.get("t0", 0)) >= dur * 0.7]  # 结尾30%窗口
    cta_text = " ".join(str(s.get("text", "")) for s in cta)
    ok_cta = any(k in cta_text for k in ["关注", "收藏", "下一集", "下一班", "敢", "反复"])
    check("WARN", "结尾收藏/追更引导", ok_cta, cta_text[:60])

    # 11) 素材齐全
    chars = glob.glob(os.path.join(d, "characters", "*.png"))
    check("WARN", "素材图≥4张", len(chars) >= 4, f"{len(chars)} png")

    return emit(args)


def emit(args):
    n_fail = sum(1 for r in results if r["level"] == "FAIL" and not r["ok"])
    n_warn = sum(1 for r in results if r["level"] == "WARN" and not r["ok"])
    print(f"\n=== SELF CHECK: {len(results)} checks | FAIL={n_fail} WARN={n_warn} ===")
    for r in results:
        icon = "PASS" if r["ok"] else ("FAIL" if r["level"] == "FAIL" else "WARN")
        print(f"[{icon}] {r['item']}" + (f"  -- {r['detail']}" if r["detail"] else ""))
    if args.json:
        json.dump({"results": results, "n_fail": n_fail, "n_warn": n_warn},
                  open(args.json, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\n结论: {'不可交付(有FAIL)' if n_fail else ('可交付(有WARN,建议优化)' if n_warn else '全通过')}")
    return 1 if n_fail else (2 if n_warn else 0)


if __name__ == "__main__":
    sys.exit(main())
