# LibTV 集成契约（libtv-integration）

> 用于阶段 3。把阶段 2 的 JSON 映射为 LibTV MCP 工具调用。所有工具名/参数来自当前会话已加载的 LibTV MCP，**执行前以实时 schema 为准**；本文件只固化"调用顺序 + 约束 + 坑"，不固化模型 id。

## 工具与能力映射（已确认可用）

| 用途 | 工具 | 关键点 |
|------|------|--------|
| 建项目 | `mcp__libtv__create_project` | 需 `name` + `idempotencyKey`；返回 `projectContext`（后续调用都带上） |
| 查可用能力 | `mcp__libtv__get_capabilities` | 不确定哪些模块可用时先查 |
| 诊断/额度 | `mcp__libtv__doctor` | 看 `executionAdmission`（能否 run=true）与额度；**生成前必查** |
| 找模型 | `mcp__libtv__search_models` | `action=search`（按能力）或 `recommend-video`（推荐视频模型）；返回 `modelId/modelKey` 与能力枚举 |
| 读模型参数契约 | `mcp__libtv__get_model` | 传入 `model`（展示名/modelKey），返回 `inputContract.parameterSchemas`（可创控制项 + Web 默认值）。**参数只能从这里取** |
| 建分镜表 | `mcp__libtv__create_script_v2` | `rows[]` 每镜必填 `durationSeconds`(1–15)、`plotDescription`、`dialogue`、`shotSize`、`emotion`、`lightingAndAtmosphere`、`audioEffects`、`characters[]`、`sceneAssetIds[]`；`assets` 登记角色/场景/道具 |
| 建节点(资产) | `mcp__libtv__create_node` | `nodeType`=text/image/video/audio/script/video-clip；先建**角色/场景图**作资产，再被引用 |
| 生成视频 | `mcp__libtv__generate_video` | `run=true` 才扣费；`prompt` 里用 `{{Node <nodeId>}}` 引用已连接素材；`startFrameNode` 做首帧动画；`params` 只放 `inputContract` 里的创制项 |
| 提交(图像/音频) | `mcp__libtv__generation_submit` | `kind`=image/audio/video；`request.params.count` 精确设数量，默认 1，不要多抽 |
| 验收 | `mcp__libtv__inspect_media` / `read_node` | 校验角色/服装一致性（校验器只查引用与参数，**不**验收视觉一致性，需人工/验收工具看） |
| 结果卡 | `mcp__libtv__show_generation_result` | 用户要看结果时开卡；完成响应自带 result 卡则不必重复开 |

## 标准生成顺序（幂等、可重试）

1. `doctor` — 确认 `executionAdmission.canvasRun=true` 且有额度；否则先告知用户。
2. `create_project`（`idempotencyKey` 固定，重试返回同项目）。
3. 资产先行：`search_models`(image) → `get_model` → `create_node`(image, run=true) 生成**角色三视图/场景**，拿到 `nodeId`。
4. `create_script_v2` — 把分镜表写进画布，`assets` 登记角色/场景/道具。
5. 逐镜 `generate_video`：
   - `prompt` 里角色/场景用 `{{Node <nodeId>}}` 精确引用（nodeId 取自上一步返回，不要手算 Image/Mixed 序号）。
   - `startFrameNode` 指定首帧图（若该镜要"首帧动画"）。
   - `params` 只含 `get_model` 返回的创制项；省略项走 Web 默认。
   - `idempotencyKey` 固定；**结果未知时不要换 key 重发**（防重复扣费）。
6. `inspect_media` 逐镜验收；不过关 → 回阶段 2 改 prompt/参数，而不是重抽。
7. 全部通过 → `show_generation_result`（按需）交付。

## 参数契约要点（来自实时 schema）

- `generate_video.params`：创制控制项，键与取值**必须**来自 `get_model.inputContract.parameterSchemas`。不要复制后端 schema 快照，不要拍脑袋给最高档。
- `create_script_v2.rows`：`durationSeconds` 严格 1–15；整表内容 ≤ 1 MiB；`maxItems` 100 镜。
- `referenceImageNodes/referenceVideoNodes/referenceAudioNodes`：填**真实存在**的节点 ID 或精确名称；光在 prompt 里提 ID 不等于建立连接。
- 模型字段：`model` 传 `search_models`/`get_model` 返回的 `modelId/modelKey`（或无歧义展示名），原样复用，不要拼内部 id。

## 常见坑

- 臆造模型 id / 参数 → 写入前被拒。先 `search_models`+`get_model`。
- 忘带 `idempotencyKey` 或结果未知就换 key 重发 → 重复扣费。固定 key 恢复。
- prompt 里只写"主持人={{Node x}}"没连边 → 引用无效。用 reference 参数建边。
- 把视觉一致性交给校验器 → 它只查引用与参数。务必 `inspect_media` 看画面。
- 单镜 >15s → 拆成多镜再拼接（编辑合成走 LibTV 时间线/`edit_video_selection`）。
- 额度不足仍 run=true → 先 `doctor`，不足就停下告知，不要硬跑；`insufficient_credits` 是 `retryable=false`，**禁止同 key 或新 key 重试**。
- 生成被拒后重复 `create_node` → 节点名已存在/key 冲突。先 `read_node` 判断是否空壳（无 task、无图），是则 `update_node` 在已有节点上重触发 + 新 key，不要重建。
- `startFrameNode` 与 `left` 同时传 → 互斥报错；`{{Node id}}` 引用需连边才解析。统一用 `left` 连边 + prompt 里 `{{Node id}}` 引用，不要混用 `startFrameNode`。
- `mj-niji8` 的 `count` 只允许 4（MJ 每次固定出 4 张），传 1 会报 `params.count must be a positive integer allowed`；按 `get_model` 的 `inputContract` 取值，不要臆造。
