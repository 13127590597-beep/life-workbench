# 视频脚本与分镜（video-script-storyboard）

> 阶段 2 产物。两层：上层"可复用创作模板"，下层"本次实例分镜"。

## A. 可复用创作模板（以后可再套）
- 母题：
- 钩子机制：
- 结构骨架（段落功能）：
- 人设反差轴：
- 节奏曲线（情绪：蓄-冲-爆-收）：
- 爆点机制：
- CTA 机制：
- 适用垂类 / 平台 / 受众：

## B. 本次实例
- 标题（工作名）：
- 时长：`{{target_duration}}`s ｜ 画幅：9:16 ｜ 平台：`{{target_platform}}`
- 分镜数 ≈ target_duration / 平均镜长

## C. 分镜表（逐镜，对齐 LibTV `create_script_v2.rows`）

| 镜# | 景别 shotSize | 时长 durationSeconds(1-15) | 画面描述 plotDescription | 对白 dialogue | 情绪 emotion | 光与氛围 lightingAndAtmosphere | 音效 audioEffects | 出场角色 characters | 场景 sceneAssetIds |
|----|----|----|----|----|----|----|----|----|----|
| 1 | 特写 | 3 | （写画面，不写原台词） | （原创对白） | 悬念 | 冷光夜景 | 低频嗡鸣 | 主角A | 场景S1 |
| 2 | 中景 | 4 | … | … | 铺垫 | … | … | 主角A,配角B | 场景S1 |
| … | … | … | … | … | … | … | … | … | … |

> 填写规则：对白全部原创；画面描述用"景别+主体+动作+情绪"；时长严格 1–15s；合计≈目标时长；爆点镜与 CTA 镜单独标注。

## D. 衔接说明
- 本分镜表 C 区 → 直接生成 `assets/libtv-prompt-params.json`（每行一镜）。
- 角色/场景列 → 先建 LibTV 图资产，再被 `{{Node <id>}}` 引用。
