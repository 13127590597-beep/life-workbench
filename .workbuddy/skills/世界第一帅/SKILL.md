---
name: shi-jie-di-yi-shuai
description: 当用户提供爆款视频链接/文案/画面，要求"拆解爆款并二创"、"把热点做成可执行的短视频方案"、"用 LibTV 生成 AI 漫剧/短视频成片"时，触发本技能。端到端编排：拆解 → 二创方案 → LibTV 生成，保留爆款底层逻辑但不照搬，强调原创、合规、可执行。
agent_created: true
---

# 世界第一帅 — 爆款短视频 / AI 漫剧 端到端二创引擎

## 定位

把一个"参考爆款"变成一条"可被 LibTV 一键生成成片"的原创短视频/AI 漫剧生产线。

五阶段闭环（+ 全程编排层）：
1. **拆解**：从链接/文案/画面里抽取可复用的"底层逻辑"（不是搬运内容）。
2. **二创**：把逻辑套到用户定位，产出结构化方案、脚本分镜、AI 漫剧设定、LibTV 提示词。
3. **生成**：把方案映射为 LibTV 真实 MCP 工具调用，出片。
4. **自检严审**：成片交付前跑 `self_check.py`（18 项硬失败/软警告）+ 四维严审打分（开篇钩子/剧情反转/叙事节奏/画面质感），不达标就返工，不带着问题交付（见阶段 4）。
5. **复盘迭代**：成片交付后自动复盘，把有效经验与坑固化回 skill，让下一次更快更稳（见阶段 5）。

**编排层（全程）**：`references/orchestration.md` 定义一键调度全套本地 Skill 的顺序、技能路由表、3 个用户确认闸门、失败处理。默认全自动执行，只在角色图定稿/成品确认/GitHub token 三处停下问人。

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

### 阶段 4 · 自检与四维严审（输入：合成后的成片 → 输出：自检报告 + 严审打分）
- **触发**：每条视频交付前**强制执行**，不通过不得交付。读 `assets/review-checklist.md`。
- **自检**：`python scripts/self_check.py <project_dir> --platform douyin --json <report>`。18 项检查：硬失败（成片可解码/竖屏9:16/时长/音轨/字幕时间轴/违禁词/AI标注）必须全 PASS；软警告（钩子≤3s/台词≤15字/对白覆盖≥60%/反转点/结尾引导/画质）有 WARN 就按提示优化。
- **四维严审**：按 `assets/review-checklist.md` 对开篇钩子(≥8)/剧情反转(≥7)/叙事节奏(≥8)/画面质感(≥7)逐项打分。任一维不达标 → 输出"根因→规避规则→检查项"三件套，并入阶段 5 复盘 + 质量门。
- **抖音适配**：`target_platform=抖音` 时，先读 `references/douyin-traffic-rules.md`（2026 收藏为王 + 7天慢推流 + AI 强制标注 + 违禁词），按新权重设计结尾 CTA（收藏/追更 > 点赞）。
- **衔接**：FAIL 或任一维不达标 → 回阶段 2/3 修，不带着问题交付；全通过才进阶段 5。

### 阶段 5 · 复盘迭代（输入：本次完整执行 → 输出：Obsidian 复盘笔记 + skill 更新 + 周检日志）
- **触发**：每条完整视频交付后自动执行；用户说「复盘/记下这个坑/下次别这样」时随时补记。读 `references/retrospective-workflow.md`。
- 四步法 K-D-F-L：**Keep 保留**（有效的做法）+ **Drop 剔除**（低效/错误做法）+ **Fix 修正**（每个问题的根因→规避规则→检查项三件套）+ **Land 落地**（写回 skill 哪个文件）。
- 产物（三层缺一不可）：
  1. **Obsidian 复盘笔记**：按 `assets/retrospective-note-template.md` 生成，写入 Obsidian 库 `05-Skills 技能/复盘迭代/YYYY-MM-DD-主题.md`，8 个字段齐全，带 YAML frontmatter 便于检索。
  2. **skill 本体更新**：通用规则写回 `SKILL.md` 质量门或对应 `references/*.md`（一次性细节只留 Obsidian 笔记）。坑分级：P0 机制坑（失败/扣费/违规）必进质量门；P1 效率坑进 reference；P2 体验坑留笔记。
  3. **周检日志**：摘要按格式追加到 `assets/weekly-optimization-log.md`，GitHub workflow 每周自动复检。
- **版本管理**：交付后跑 `python scripts/sync_to_github.py <repo> output/<slug> --slug <slug> --skill-dir .workbuddy/skills/世界第一帅`，把原始素材/分镜/工程包/成片/成交片同步到 GitHub（Contents API，token 从 `GH_TOKEN` 环境变量读，中文路径自动编码，大小相同跳过）。
- **衔接**：Fix 产出的检查项**必须并入下方「质量门」**，在下一次出片前强制执行——这是"同一个错误不犯第二次"的关键。
- **Done 条件**：见 `references/retrospective-workflow.md` 第六节。

## 输出模板清单（assets/）

- `deconstruction-report-template.md` — 8 维拆解 + 可复用/不可复用区
- `video-script-storyboard-template.md` — 脚本 + 分镜表 + 创作模板层
- `ai-manga-drama-setup-template.md` — 角色/场景/对白设定
- `libtv-prompt-params.json` — 逐镜 prompt 与参数骨架（含模型占位、引用占位）
- `weekly-optimization-log.md` — 周检优化记录（配合 GitHub workflow 持续迭代）
- `retrospective-note-template.md` — 复盘笔记模板（8 字段 + YAML frontmatter，写入 Obsidian）
- `review-checklist.md` — 四维严审清单（开篇钩子/剧情反转/叙事节奏/画面质感逐项打分 + 三件套模板）

## 脚本（scripts/）

- `build_libtv_payload.py`：把填好的分镜表 → 生成 `create_script_v2` 的 `rows` 与每镜 `generate_video` 参数骨架，输出可直接喂给 MCP 的 JSON。确定性、可重复执行。
- `burn_subs_bgm.py`：把字幕 + BGM 烧进成片，输出可直接发布的成品。用 Pillow 渲染中文字幕为透明 PNG 再 ffmpeg overlay（**绕开 ffmpeg drawtext 中文字体崩溃**），BGM 支持裁剪/音量/淡入淡出。依赖 Pillow + ffmpeg，零 LibTV 算力。用法见脚本头部注释。
- `gen_dubbing.py`：edge-tts 批量生成角色配音（三角色专属音色/语速/音调/音量），**零 LibTV 积分**。依赖 edge-tts（联网免费）。
- `enhance_expression.py`：cv2 逐帧局部表情增强（嘴角 warp / 眼神高光 / 幽蓝氛围 / 推镜 / 光影呼吸），**零积分**。注意：cv2 VideoWriter 在部分 Windows 环境不可用，脚本用 raw BGR pipe 直喂 ffmpeg。仅能做到氛围级增强，骨骼级表情仍需重跑视频。
- `mix_dubbing.py`：按 `atempo` + `adelay` 把配音对齐时间轴混入成片，BGM 自动让路（amix）。零积分。
- `self_check.py`：交付前自检门，18 项检查（硬失败/软警告），输出 JSON 报告。含抖音违禁词扫描、AI 标注提醒、钩子/台词密度/对白覆盖检测。
- `sync_to_github.py`：把原始素材/分镜/工程包/成片批量同步到 GitHub（Contents API，token 从 `GH_TOKEN` 读不落盘，中文路径自动编码，大小相同跳过，支持 `--dry-run`）。

## 参考（references/）

- `viral-deconstruction.md` — 8 维拆解框架、爆点机制库、节奏模型
- `libtv-integration.md` — LibTV MCP 工具调用顺序、参数契约、常见坑
- `retrospective-workflow.md` — 阶段 5 复盘迭代：四步法 K-D-F-L、三层落地、坑分级、防重复机制
- `orchestration.md` — 全自动编排层：技能路由表、一键调度顺序、3 个确认闸门、自检门、失败处理
- `douyin-traffic-rules.md` — 抖音 2026 流量规则：收藏为王权重、7天慢推流、黄金3秒、AI 标注红线、违禁词表

## 质量门（每次出片前自检）

- [ ] 台词与画面全部原创，仅复用机制（阶段 0 通过）
- [ ] 8 维拆解每维都有结论（阶段 1 完成）
- [ ] 分镜时长 1–15s 且合计≈目标时长（阶段 2）
- [ ] 每镜 LibTV prompt 含角色/场景引用占位（阶段 3 前）
- [ ] 模型与参数来源已标注（阶段 3）
- [ ] 已读 Obsidian 历史复盘笔记的「下次执行检查项」（阶段 1 前，防止重复犯错）
- [ ] **`self_check.py` 18 项全通过（FAIL=0），四维严审各维达标**（阶段 4，硬门槛）
- [ ] 抖音平台：已按 2026 规则设计结尾收藏/追更 CTA，发布包含「AI生成」标注提醒（阶段 4）
- [ ] 素材/分镜/工程包/成片已同步 GitHub（阶段 5）
- [ ] 成片交付后已执行阶段 5 复盘，坑已分级并写回（阶段 5）

## 持续迭代（GitHub 周检 + Obsidian 复盘）

**三条腿走路**：
0. **GitHub 版本管理（每条视频）**：阶段 5 用 `sync_to_github.py` 把该视频的全部原始素材、分镜、工程脚本、配音、成片同步到仓库，做到"一切产物可追溯、可回滚"。
1. **GitHub 周检（自动）**：`.github/workflows/skill-qa.yml` 每周对 SKILL.md + 模板 + 脚本做静态校验（结构、YAML、命名、尖括号），把结果追加到 `assets/weekly-optimization-log.md`。每次使用后发现新坑，按该 log 的格式追加一条"观察 + 改进项"，下周 workflow 自动复检。
2. **Obsidian 复盘（每条视频）**：每完成一条完整视频，按阶段 4 生成结构化复盘笔记，存入 Obsidian 库 `05-Skills 技能/复盘迭代/`，并把通用规则固化回本 skill。下次开工前先扫历史检查项，实现"发现→记录→固化→自动复检→防重犯"的完整闭环。
