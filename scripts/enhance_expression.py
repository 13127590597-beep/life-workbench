#!/usr/bin/env python3
"""零积分表情增强：用 cv2 对已有视频做局部面部/光影处理。
不重跑 LibTV，不改角色设定，只强化情绪表现。

效果：
  镜1(0-4s)   暖灯呼吸 + 缓慢推镜
  镜2(4-8s)   司机嘴角微上扬(warp) + 眼神转冷 + 台词期光影闪烁
  镜3(8-13s)  林小满眼神高光 + 幽蓝氛围呼吸 + 推镜
  镜4(13-20s) 冷色调渐暗 + 结尾定格悬念

用法: python scripts/enhance_expression.py <input.mp4> <output.mp4>
"""
import cv2, numpy as np, sys, os, subprocess

FF = r"C:/Users/Administrator/AppData/Local/Microsoft/WinGet/Links/ffmpeg"

W, H = 816, 1456


def smoothstep(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def pulse(t, t0, t1, peak=1.0):
    """在 t0-t1 区间内 0->peak->0 的平滑钟形。"""
    if t < t0 or t > t1:
        return 0.0
    return peak * smoothstep((t - t0) / (t1 - t0)) * smoothstep((t1 - t) / (t1 - t0))


def radial_glow(h, w, cx, cy, rx, ry):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    return np.exp(-(((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2) * 1.6)[..., None]


def warp_mouth(frame, t):
    """司机嘴角微上扬：ROI 内 remap，嘴角两端上移 + 轻微横向拉伸。"""
    amp = pulse(t, 5.4, 7.8, 1.0)
    if amp < 0.02:
        return frame
    # 司机面部约 x 33%-67%, y 25%-42%；嘴部 y≈38%-43%
    x0, x1 = int(W * 0.44), int(W * 0.59)
    y0, y1 = int(H * 0.375), int(H * 0.435)
    roi = frame[y0:y1, x0:x1]
    rh, rw = roi.shape[:2]
    yy, xx = np.mgrid[0:rh, 0:rw].astype(np.float32)
    cx = rw / 2.0
    # 嘴角两端上移更多，中间微微下拉 → 单侧暗示式笑意
    edge = np.abs(xx - cx) / (rw / 2.0)
    dy = -4.5 * amp * (edge ** 2) + 0.8 * amp * (1 - edge)
    map_x = cx + (xx - cx) * (1 + 0.06 * amp)
    map_y = yy + dy
    warped = cv2.remap(roi, map_x, map_y, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    frame[y0:y1, x0:x1] = warped
    return frame


def cold_eyes(frame, t):
    """司机眼神转冷：眼部区域轻微降亮 + 冷色偏移。"""
    amp = pulse(t, 5.4, 7.8, 1.0)
    if amp < 0.02:
        return frame
    x0, x1 = int(W * 0.37), int(W * 0.64)
    y0, y1 = int(H * 0.30), int(H * 0.355)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    roi *= (1 - 0.14 * amp)
    roi[..., 2] *= (1 + 0.06 * amp)  # 蓝通道微增
    roi[..., 0] *= (1 - 0.05 * amp)  # 红通道微降
    frame[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)
    return frame


def eye_highlight(frame, t):
    """林小满惊恐眼神高光：双眼区域加径向暖光。"""
    amp = pulse(t, 8.4, 12.8, 1.0)
    if amp < 0.02:
        return frame
    x0, x1 = int(W * 0.40), int(W * 0.62)
    y0, y1 = int(H * 0.235), int(H * 0.305)
    roi = frame[y0:y1, x0:x1].astype(np.float32)
    rh, rw = roi.shape[:2]
    # 两只眼：画面中约 x=46% 和 x=57%
    for fx in (0.28, 0.72):
        g = radial_glow(rh, rw, rw * fx, rh * 0.45, rw * 0.16, rh * 0.30)
        roi += g * 30 * amp
    frame[y0:y1, x0:x1] = np.clip(roi, 0, 255).astype(np.uint8)
    return frame


def ghost_blue(frame, t):
    """幽蓝氛围呼吸：screen 混合，强度随时间起伏。"""
    amp = 0.05 + 0.11 * (0.5 + 0.5 * np.sin((t - 8.0) * 1.8)) if 8.0 <= t <= 13.0 else 0.0
    if amp < 0.01:
        return frame
    blue = np.zeros_like(frame)
    blue[..., 0] = 20
    blue[..., 1] = 55
    blue[..., 2] = 110
    a = frame.astype(np.float32) / 255.0
    b = blue.astype(np.float32) / 255.0
    out = 1 - (1 - a) * (1 - b * amp)
    frame[:] = np.clip(out * 255, 0, 255).astype(np.uint8)
    return frame


def push_in(frame, z):
    """中心推镜。"""
    if abs(z - 1.0) < 1e-4:
        return frame
    nw, nh = int(W * z), int(H * z)
    big = cv2.resize(frame, (nw, nh), interpolation=cv2.INTER_LINEAR)
    x0 = (nw - W) // 2
    y0 = (nh - H) // 2
    return big[y0:y0 + H, x0:x0 + W]


def heartbeat_light(frame, t):
    """冲突段心跳光影：亮度脉冲。"""
    if not (5.4 <= t <= 12.8):
        return frame
    phase = ((t - 5.4) % 1.25) / 1.25
    amp = 0.07 * np.exp(-phase * 6)
    frame[:] = np.clip(frame.astype(np.float32) * (1 + amp), 0, 255).astype(np.uint8)
    return frame


def main(src, dst):
    cap = cv2.VideoCapture(src)
    fps = cap.get(cv2.CAP_PROP_FPS) or 24
    n = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    # 直接把原始 BGR 帧通过管道喂给 ffmpeg，绕开 cv2 编码器缺失问题
    cmd = [FF, "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}",
           "-r", f"{fps:.2f}", "-i", "-", "-c:v", "libx264", "-preset", "fast",
           "-pix_fmt", "yuv420p", "-r", f"{fps:.2f}", "-an", dst]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
                            stderr=subprocess.DEVNULL)
    print(f"frames={n} fps={fps} size={W}x{H}")
    for i in range(n):
        ok, f = cap.read()
        if not ok:
            break
        t = i / fps
        # 统一尺寸
        if f.shape[1] != W or f.shape[0] != H:
            f = cv2.resize(f, (W, H))
        # 分镜情绪增强
        if 4.0 <= t < 8.0:
            f = warp_mouth(f, t)
            f = cold_eyes(f, t)
            f = push_in(f, 1.0 + 0.025 * smoothstep((t - 4) / 4))
        elif 8.0 <= t < 13.0:
            f = eye_highlight(f, t)
            f = ghost_blue(f, t)
            f = push_in(f, 1.0 + 0.035 * smoothstep((t - 8) / 5))
        elif 0.0 <= t < 4.0:
            f = heartbeat_light(f, t)
            # 暖灯呼吸：轻微亮度起伏
            f[:] = np.clip(f.astype(np.float32) * (1 + 0.03 * np.sin(t * 2.2)), 0, 255).astype(np.uint8)
        elif 13.0 <= t:
            # 结尾渐暗，强化悬念
            k = 1 - 0.18 * smoothstep((t - 13) / 7.3)
            f[:] = np.clip(f.astype(np.float32) * k, 0, 255).astype(np.uint8)
        f = heartbeat_light(f, t)
        proc.stdin.write(f.tobytes())
    cap.release()
    proc.stdin.close()
    proc.wait()
    print("done:", dst, os.path.getsize(dst), "bytes")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
