---
name: shi-jie-di-yi-shuai
description: 当用户提供爆款视频链接/文案/画面，要求"拆解爆款并二创"、"把热点做成可执行的短视频方案"、"用 LibTV 生成 AI 漫剧/短视频成片"时，触发本技能。端到端编排：拆解 → 二创方案 → LibTV 生成，保留爆款底层逻辑但不照搬，强调原创、合规、可执行。
agent_created: true
---

# 世界第一帅 — 爆款短视频 / AI 漫剧 端到端二创引擎

## 定位

把一个"参考爆款"变成一条"可被 LibTV 一键生成成片"的原创短视频/AI 漫剧生产线。

三阶段闭环：
1. **拆解**：从链接/文案/画面里抽取可复用的"底层逻辑"（不是搬运内容）。
2. **二创**：把逻辑套到用户定位，产出结构化方案、脚本分镜、AI 漫剧设定、LibTV 提示词。
3. **生成**：把方案映射为 LibTV 真实 MCP 工具调用，出片。

## 何时触发

- 用户给出爆款视频（链接/文案/画面描述）+ 账号定位 + 目标平台，要求"学它做一条原创"。
- 用户已有方案，只要"给我 LibTV 能用的提示词和参数"。
- 用户要"做 AI 漫剧/动态漫画/竖屏短剧"，需要角色、场景、对白、分镜、成片。

## 输入字段（向用户收集，缺失才问，不要一次问太多）

| 字段 | 必填 | 说明 |
|------|------|------|
| `reference_url` | 否 | 爆款链接。无法直接抓取时，让用户补 `reference_copy`/`reference_shots` |
| `reference_copy` | 否 | 原文案/口播稿/字幕 |
| `reference_shots` | 否 | 画面描述：按时间轴列镜头（景别、动作、转场、配乐点） |
| `account_positioning` | 是 | 账号定位（垂类、人设、调性、变现方式） |
| `target_platform` | 是 | 目标平台（抖音/快手/视频号/YouTube/B 站…），决定竖屏 9:16、时长、节奏 |
| `target_audience` | 是 | 目标受众（年龄、圈层、痛点） |
| `target_duration` | 是 | 期望时长（秒）。LibTV 单镜头 1–15s，需拆分镜 |
| `style_ref` | 否 | 风格参考（参考视频/图片，走 LibTV 全能参考） |

## 工作流（按序执行，逐环节标注 输入→输出→衔接）

### 阶段 0 · 合规与原创新契约（贯穿全程）
- **输入**：参考素材 + 用户定位。
- **输出**：合规红线确认（不抄台词、不用他人肖像/IP、不做违规带货/医疗/金融承诺、不侵权）。
- **衔接**：二创所有"复用"只复用的是**结构、节奏、钩子机制、情绪曲线**，不复用文字与画面。在脚本里显式写出"爆点机制"而非"爆点台词"。

### 阶段 1 · 拆解（输入：参考素材 → 输出：拆解报告）
- 读 `references/viral-deconstruction.md`，按 8 维框架逐维填。
- 产物：填好 `assets/deconstruction-report-template.md`（选题、钩子、节奏、叙事结构、人物设定、镜头语言、爆点元素、互动引导）。
- **衔接**：拆解报告的"可复用底层逻辑"区，是阶段 2 的二创输入；"不可复用区"被阶段 0 拦截。

### 阶段 2 · 二创（输入：拆解报告 + 用户定位 → 输出：方案 + 脚本分镜 + 漫剧设定 + LibTV 提示词）
- 按 `account_positioning`/`target_platform`/`target_audience` 重写内容，套回阶段 1 的结构骨架。
- 产物（一次全出，互相引用）：
  1. **可复用创作模板**：把这次的结构抽象成"以后可再套"的模板（见 `assets/video-script-storyboard-template.md` 的"模板层"）。
  2. **视频脚本与分镜**：逐镜头（景别/时长/动作/对白/转场/情绪）。
  3. **AI 漫剧设定**：角色卡（外貌/性格/口癖/人设弧光）、场景卡、对白（`assets/ai-manga-drama-setup-template.md`）。
  4. **LibTV 提示词与参数**：每个镜头一段可投喂给 LibTV 的 prompt + 参数建议（`assets/libtv-prompt-params.json` 结构）。
- **衔接**：阶段 2 的 JSON 是阶段 3 的唯一输入，保证"方案→生成"零手工翻译。

### 阶段 3 · LibTV 生成（输入：阶段 2 JSON → 输出：成片）
- 读 `references/libtv-integration.md`（真实 MCP 工具契约与坑）。
- 顺序：`create_project` → 角色/场景先 `create_node`(image) 定资产 → `create_script_v2`(分镜表) → 逐镜 `generate_video`（带 `{{Node <id>}}` 引用素材）→ `inspect_media` 验收。
- **硬约束**：模型 id/参数只能来自 `search_models`/`get_model` 的 `inputContract`，**禁止臆造**；单镜 1–15s；带 idempotencyKey 防重复扣费。
- **衔接**：验收不过（角色漂移/服装不一致/节奏偏）→ 回阶段 2 调 prompt/参数，而非重抽卡。

## 输出模板清单（assets/）

- `deconstruction-report-template.md` — 8 维拆解 + 可复用/不可复用区
- `video-script-storyboard-template.md` — 脚本 + 分镜表 + 创作模板层
- `ai-manga-drama-setup-template.md` — 角色/场景/对白设定
- `libtv-prompt-params.json` — 逐镜 prompt 与参数骨架（含模型占位、引用占位）
- `weekly-optimization-log.md` — 周检优化记录（配合 GitHub workflow 持续迭代）

## 脚本（scripts/）

- `build_libtv_payload.py`：把填好的分镜表 → 生成 `create_script_v2` 的 `rows` 与每镜 `generate_video` 参数骨架，输出可直接喂给 MCP 的 JSON。确定性、可重复执行。

## 参考（references/）

- `viral-deconstruction.md` — 8 维拆解框架、爆点机制库、节奏模型
- `libtv-integration.md` — LibTV MCP 工具调用顺序、参数契约、常见坑

## 质量门（每次出片前自检）

- [ ] 台词与画面全部原创，仅复用机制（阶段 0 通过）
- [ ] 8 维拆解每维都有结论（阶段 1 完成）
- [ ] 分镜时长 1–15s 且合计≈目标时长（阶段 2）
- [ ] 每镜 LibTV prompt 含角色/场景引用占位（阶段 3 前）
- [ ] 模型与参数来源已标注（阶段 3）

## 持续迭代（GitHub 周检）

`.github/workflows/skill-qa.yml` 每周对 SKILL.md + 模板 + 脚本做静态校验（结构、YAML、命名、尖括号），把结果追加到 `assets/weekly-optimization-log.md`。每次使用后发现新坑，按该 log 的格式追加一条"观察 + 改进项"，下周 workflow 自动复检。
