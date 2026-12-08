# 全自动编排与自检（世界第一帅 · 编排层）

> 目标：一条爆款素材进来，全自动调度本地全套 Skill → 出片 → 自检 → 严审 → GitHub 版本管理 → 复盘迭代。
> 人只在 3 个"确认闸门"介入：①定稿角色图 ②确认成品 ③给 GitHub token。
> 其余环节自主执行，不反复问用户。

## 一、技能路由表（本地已装，按阶段调度）

| 阶段 | 主 Skill | 辅助 Skill / 工具 | 触发条件 |
|------|----------|-------------------|----------|
| 0 合规 | 世界第一帅（本 skill） | — | 永远第一 |
| 1 拆解 | `viral-video-teardown-remake` + 本 skill `viral-deconstruction.md` | `WebSearch`（抖音链接抓取失败补信息） | 有参考爆款 |
| 2 二创 | 本 skill（拆解→脚本/分镜/角色卡/对白） | `ai-manga-drama-production-kit`（大纲+分镜+提示词补全） | 漫剧/短剧 |
| 3 生图生视频 | 本 skill + LibTV MCP | `libtv-integration.md` 工具契约 | 出图/出片 |
| 4 配音 | `gen_dubbing.py`（edge-tts） | `libtv` 声音库（仅用户明确要且愿花积分） | 对白需开口 |
| 5 表情增强 | `enhance_expression.py`（cv2，零积分） | — | 要情绪但省积分 |
| 6 合成 | `burn_subs_bgm.py` + `mix_dubbing.py` | `jianying-editor`（需精修时） | 出可发布成品 |
| 7 自检 | `self_check.py` | `review-checklist.md` 四维严审 | 成品出来后**强制** |
| 8 版本管理 | `sync_to_github.py` | GitHub 连接器（只读查询用） | 每次出片后同步 |
| 9 复盘 | 本 skill 阶段 4 | `obsidian`（写笔记） | 交付后自动 |
| 全程 | `douyin-traffic-rules.md` | `douyin-open-cli`（发布后查数据） | target_platform=抖音 |

## 二、一键调度顺序（全自动，遇闸门才停）

```
输入 → [0 合规] → [1 拆解] → [2 二创] → [3 LibTV生图生视频]
  → ⛔闸门A: 角色图定稿（用户挑图）
  → [4 配音] → [5 表情增强] → [6 合成] → [7 自检+四维严审]
  → ⛔闸门B: 用户看成品确认
  → [8 GitHub同步] → [9 复盘写Obsidian+周检日志] → 交付
```

**规则**：
- 闸门 A/B 之外不提问；信息缺失按 `references/` 默认约定执行，并在交付时说明假设。
- 每阶段产物落盘到 `output/<slug>/`，文件名固定，下一阶段只读上一阶段产物。
- 任何阶段硬失败 → 记入 `weekly-optimization-log.md` 并停在该阶段，不带着错误往下跑。

## 三、自检门（self_check.py，硬失败/软警告）

### 硬失败（FAIL，必须修复才能交付）
| 检查项 | 阈值 | 依据 |
|--------|------|------|
| 成片文件存在且可解码 | ffprobe 通过 | 基础 |
| 画幅 9:16（抖音/快手/视频号） | 宽高比 ≈ 0.5625 | 平台规则 |
| 时长 ≥ 5s 且 ≤ 平台上限 | 抖音短剧建议 15–60s | 抖音规则 |
| 单镜 LibTV 时长 | 1–15s | LibTV 契约 |
| 音轨存在（配音或 BGM） | 有 Audio stream | 成片完整性 |
| 字幕文件存在且 t0<t1 | 全部通过 | 不会烧出空字幕 |
| 违规词扫描 | 命中违禁词表则 FAIL | 抖音红线 |
| AI 生成内容标注提醒 | 文案含"AI生成"提示 | 2026 强制标注 |

### 软警告（WARN，提示但不阻断）
| 检查项 | 阈值 | 依据 |
|--------|------|------|
| 开篇钩子 ≤ 3s | 第一句字幕 t0 ≤ 3.0 | 黄金3秒 |
| 台词平均长度 ≤ 15 字 | 超 20% 句子警告 | 爆款台词纪律 |
| 对白覆盖率 | 有 speaker 的镜头 ≥ 60% | 人物不说话检测 |
| 反转/冲突点存在 | 至少 1 处 | 剧情钩子 |
| 收藏/复访引导 | 结尾含引导句 | 2026 权重 |
| 视频码率/分辨率 | ≥ 720p | 画质底线 |

## 四、四维严审（review-checklist.md，逐项打分 0-10）

| 维度 | 审查点 | 达标线 |
|------|--------|--------|
| 开篇钩子 | 前3秒是否丢冲突/痛点；是否痛点反问+价值预告 | ≥ 8 |
| 剧情反转 | 是否有预期违背；反转是否服务情绪曲线 | ≥ 7 |
| 叙事节奏 | 四拍结构（冲突→顶矛盾→给回报→高潮切断）；每 15s 一个信息点 | ≥ 8 |
| 画面质感 | 角色一致性；光影/色调统一；无穿帮；竖屏构图 | ≥ 7 |

任一维 < 达标线 → 输出「根因 → 规避规则 → 检查项」三件套，并入阶段 4 复盘 + 质量门。

## 五、GitHub 版本管理（sync_to_github.py）

**同步范围**：`output/<slug>/` 下全部原始素材图、分镜 JSON、对白/字幕 JSON、配音音频、工程脚本、成片 mp4，以及 `.workbuddy/skills/世界第一帅/` 全量。

**规则**：
- token 只从环境变量 `GH_TOKEN` 读，**不落盘、不进 git config、不写日志**。
- 中文路径逐段 URL 编码（`urllib.parse.quote(safe="")`），避免 404。
- Contents API 逐文件 PUT（fine-grained token 的 tree API 会被 403）。
- 先 GET 比对大小，相同则跳过，避免重复 commit。
- commit message 统一 `chore(artifacts): sync <slug> <timestamp>`。
- workflow 文件需 token 含 workflows 写权限，否则跳过并 WARN。

## 六、失败处理

- LibTV `insufficient_credits` → 停，告知用户充值，不可用本地伪造图冒充。
- edge-tts 网络失败 → 重试 1 次；仍失败则用系统 TTS 或纯字幕兜底，标 WARN。
- GitHub API 403 → 检查 token 权限（Contents/workflows），提示用户补权限，不重复盲推。
- cv2/ffmpeg 编码失败 → 脚本已用 raw pipe 兜底；仍失败则回退到无增强版本。
