# MEMORY.md - 长期项目记忆

## 仓库定位
- 本仓库（D:/2026-12-08-10-11-44）承载可复用 WorkBuddy skill「世界第一帅」（frontmatter name: shi-jie-di-yi-shuai），
  主题：爆款短视频/AI漫剧 拆解 → 二创方案 → LibTV 生成成片，端到端流水线。
- skill 目录：.workbuddy/skills/世界第一帅/（SKILL.md + references/ + assets/ + scripts/ + examples/）。
- 关键约定：
  - 二创只复用"底层机制"（结构/节奏/钩子/情绪曲线/爆点/CTA），不复用台词/画面/角色肖像/BGM；阶段 0 有合规红线自检。
  - LibTV 调用必须按 references/libtv-integration.md 顺序：doctor→create_project→create_node(图资产)→create_script_v2→generate_video(逐镜, {{Node <id>}} 引用)→inspect_media→show_generation_result；模型与 params 只能来自 search_models+get_model(inputContract)，禁止臆造；单镜 1–15s；idempotencyKey 固定防重复扣费。
  - scripts/build_libtv_payload.py 把填好的分镜表确定性转成 LibTV 载荷（create_script_v2 rows + 每镜 generate_video 参数骨架），可重复执行不联网。
- GitHub 周检：.github/workflows/skill-qa.yml 每周日 01:00 UTC（北京 09:00）自动静态校验+smoke test，结果追加到 assets/weekly-optimization-log.md 并自动回写；人工新坑也按该 log 顶部格式追加。
- 本地已提交：fc9fe72（skill 全部）、fb14444（.gitattributes 行尾 LF）。尚未 push 到远端（无 remote），需 git remote add origin <url> && git push -u origin main 后 GitHub 才会自动跑周检。
