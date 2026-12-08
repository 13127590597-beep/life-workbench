# 世界第一帅 — 爆款短视频 / AI 漫剧 二创引擎（GitHub 仓库）

本仓库承载一个可复用的 WorkBuddy skill：**「世界第一帅」**，把
**爆款拆解 → 二次创作方案 → LibTV 生成成片** 串成端到端流水线。

## 仓库结构

```
.github/
  workflows/skill-qa.yml     # 每周自动静态校验 + 优化日志回写
  scripts/quick_validate.py  # 自包含的 skill 结构校验器（CI 离线可用）

.workbuddy/skills/世界第一帅/
  SKILL.md                   # 主编排文件（frontmatter name: shi-jie-di-yi-shuai）
  references/
    viral-deconstruction.md  # 8 维拆解框架 + 爆点机制库 + 节奏模型
    libtv-integration.md     # LibTV MCP 工具契约与调用顺序（真实可执行）
  assets/
    deconstruction-report-template.md
    video-script-storyboard-template.md
    ai-manga-drama-setup-template.md
    libtv-prompt-params.json
    weekly-optimization-log.md   # 周检优化记录（持续迭代）
  scripts/
    build_libtv_payload.py       # 分镜表 → LibTV 载荷（确定性）
  examples/
    sample-storyboard.json       # 填好的示例分镜表
    sample-libtv-payload.json    # 脚本产物（示例 LibTV 载荷）
```

## 使用

1. 让 WorkBuddy 加载「世界第一帅」skill（本仓库为 project skill，`.workbuddy/skills/` 下）。
2. 提供：参考爆款（链接/文案/画面）+ 账号定位 + 目标平台 + 目标受众 + 期望时长。
3. 按 SKILL.md 三阶段执行：拆解报告 → 二创方案（脚本分镜 + 漫剧设定 + LibTV 提示词）→ LibTV 生成。

## 持续迭代（GitHub 周检）

- 触发：`schedule` 每周日 01:00 UTC（北京 09:00）+ 手动 `workflow_dispatch`。
- 做什么：定位 skill → 静态校验（frontmatter/命名/结构/尖括号）→ 结构校验器 → `build_libtv_payload.py` smoke test → 结果追加到 `assets/weekly-optimization-log.md` 并自动回写。
- 人工迭代：每次实跑发现新坑，按 log 顶部"格式约定"手动追加"观察/根因/改进项"，下周 workflow 复检。

## 推送启用周检

```bash
git remote add origin https://github.com/<user>/<repo>.git
git push -u origin main
```
推送后 GitHub 自动执行 `skill-qa` 周检；也可在仓库 Actions 页手动 dispatch。

## 合规与原创声明

本 skill 只复用参考爆款的**底层机制**（结构/节奏/钩子/情绪曲线/爆点机制/CTA 机制），
**不复用**台词、画面、角色肖像、BGM 等具体表达；生成前需通过阶段 0 合规红线自检。
LibTV 模型与参数在执行时由实时 MCP schema 决定，不臆造。
