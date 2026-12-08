#!/usr/bin/env python3
"""用 edge-tts 批量生成对白配音（零 LibTV 积分）。
音色按角色性格分配，语速/音调/音量按情绪调整。
输出：音频文件 + durations.json（供字幕时间轴对齐）。
用法：python scripts/gen_dubbing.py <outdir>
"""
import asyncio, json, os, sys
import edge_tts

# 角色音色：name -> (voice, rate, pitch, volume)
VOICES = {
    "林小满": ("zh-CN-XiaoxiaoNeural", "-8%", "+8Hz", "+0%"),
    "司机":   ("zh-CN-YunjianNeural", "-18%", "-18Hz", "-8%"),
    "虚影":   ("zh-CN-XiaoyiNeural",  "-25%", "-32Hz", "-15%"),
}

LINES = [
    ("01_lin_intro",  "林小满", "如果听到这段……我已经不在车上了"),
    ("02_driver",     "司机",   "上车的……报个数"),
    ("03_lin_six",    "林小满", "……六"),
    ("04_ghost",      "虚影",   "你……看见我了"),
    ("05_lin_dont",   "林小满", "别挂……它还在"),
    ("06_lin_cta",    "林小满", "下一班，你敢坐吗？"),
]


async def main(outdir):
    os.makedirs(outdir, exist_ok=True)
    results = []
    for key, speaker, text in LINES:
        voice, rate, pitch, volume = VOICES[speaker]
        path = os.path.join(outdir, key + ".mp3")
        comm = edge_tts.Communicate(text, voice, rate=rate, pitch=pitch, volume=volume)
        await comm.save(path)
        results.append({"key": key, "speaker": speaker, "text": text,
                        "voice": voice, "rate": rate, "pitch": pitch, "file": path})
        print("OK", key, speaker, os.path.getsize(path), "bytes")
    with open(os.path.join(outdir, "lines.json"), "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "output/last-bus-yanxi/audio"))
