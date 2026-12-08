# 端到端示例：把一条"悬念反转"爆款做成原创 AI 漫剧短视频

本例演示「世界第一帅」skill 三阶段如何串起来，并展示每个环节的 输入→输出→衔接。
数据文件：`examples/sample-storyboard.json`（分镜表）→ `scripts/build_libtv_payload.py` → `examples/sample-libtv-payload.json`（LibTV 载荷）。

---

## 阶段 0 · 合规契约
- 输入：参考爆款"都市悬疑反转" + 定位"都市奇幻漫剧" + 平台抖音。
- 输出：红线清单——不抄原台词/原角色名/原画面；"电流/怀表/收音机"为原创设定；不做医疗金融承诺。
- 衔接：后续所有"复用"只复用机制。

## 阶段 1 · 拆解（输出：拆解报告）
用 `assets/deconstruction-report-template.md` 填 8 维，关键结论：
- 选题母题：极限/悬疑 + 身份错位（陌生人竟是三十年前当事人）。
- 钩子机制：前 3s 用"收音机杂音人声"制造悬念。
- 节奏曲线：悬念→承接→铺垫→蓄力→爆点→CTA（对应 6 镜）。
- 爆点机制：指针同步反转（视觉奇观）。
- 互动机制：结尾 CTA"下一台，谁开？评论区@我"。
- 衔接：可复用逻辑区 → 阶段 2。

## 阶段 2 · 二创（输出：方案 + 分镜 + 漫剧设定 + LibTV 提示词）
- 套定位重写：主角"阿焰"（飒爽青年女）+ 配角"老周"（老派匠人），夜雨天台 + 老收音机/怀表。
- 产物：
  - `examples/sample-storyboard.json`：6 镜，每镜 3–5s，合计 24s（9:16），对白原创，爆点镜=镜5，CTA 镜=镜6。
  - AI 漫剧设定：角色卡（外貌/口癖/反差轴）+ 场景卡（夜雨天台/收音机特写）+ 对白稿。
  - LibTV 提示词：见 `sample-libtv-payload.json` 的 `generate_video_per_shot`，每镜 `prompt` 含 `{{Node <id>}}` 角色/场景引用占位。
- 衔接：`build_libtv_payload.py` 把分镜表确定性转成 LibTV 载荷。

运行：
```bash
python .workbuddy/skills/世界第一帅/scripts/build_libtv_payload.py \
  examples/sample-storyboard.json \
  --node-map "char_A=node_charA_1,scene_S1=node_sc1_2,scene_S2=node_sc2_3" \
  --out libtv_payload.json
```

## 阶段 3 · LibTV 生成（输出：成片）
按 `references/libtv-integration.md` 顺序执行：
1. `mcp__libtv__doctor`：确认 `executionAdmission.canvasRun=true` + 额度。
2. `mcp__libtv__create_project`：`idempotencyKey=wss-dali-yanhu`。
3. `mcp__libtv__search_models`(image) → `get_model` → `create_node`(image, run=true)：生成角色 A/B 三视图与场景 S1/S2，拿到 `nodeId`。
4. `mcp__libtv__create_script_v2`：载荷里的 `rows`+`assets` 一次写入画布。
5. 逐镜 `mcp__libtv__generate_video`：`prompt` 里 `{{Node <nodeId>}}` 精确引用；`params` 用 `get_model(inputContract)` 的键值；`idempotencyKey` 固定（如 `wss-dali-yanhu-shot-05`）；结果未知不换 key 重发。
6. `mcp__libtv__inspect_media` 逐镜验收角色/服装一致性。
7. 通过 → `mcp__libtv__show_generation_result` 交付。

- 衔接：验收不过 → 回阶段 2 调 prompt/参数，不重抽卡。

## 复用闭环
本次"母题 + 钩子 + 节奏 + 结构 + CTA"沉淀为 `assets/video-script-storyboard-template.md` 的"可复用创作模板"，换垂类/平台时直接套。
新坑按 `assets/weekly-optimization-log.md` 格式追加，GitHub 周检自动复检。
