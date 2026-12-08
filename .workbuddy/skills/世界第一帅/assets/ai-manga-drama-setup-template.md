# AI 漫剧设定（ai-manga-drama-setup）

> 阶段 2 产物。角色/场景/对白设定，直接喂给 LibTV 图资产生成。

## 角色卡（每角色一张）
### 角色 A
- 名称（原创）：
- 定位：主角 / 配角
- 外貌（供 LibTV 图 prompt）：年龄/发型/服装/体态/标志性道具
- 性格：
- 口癖 / 语言风格：
- 人设反差轴（外表×内核）：
- 弧光（片内变化）：
- 声音（可选 voiceId）：
> LibTV 用法：先 `create_node`(image) 生成**角色三视图/全身**作资产，拿到 `nodeId`，后续视频镜用 `{{Node <nodeId>}}` 保持一致性。

## 场景卡（每场景一张）
### 场景 S1
- 名称：
- 视觉设定（供 LibTV 图 prompt）：空间/色调/光影/时代/氛围
- 出场角色：
> LibTV 用法：`create_node`(image) 生成场景参考图，登记进 `create_script_v2` 的 `assets.scenes`。

## 对白稿（原创）
- 逐镜对白与分镜表 C 区对齐：
  - 镜1：…
  - 镜2：…
- 台词风格统一、贴合人设口癖，禁止照搬参考原台词。

## 对白 → LibTV 音频（可选）
- 需要配音时：`mcp__libtv__synthesize_speech` 或先 `design_voice`/`register_voice` 得 `voiceId`，再 `save_character` 关联角色。
