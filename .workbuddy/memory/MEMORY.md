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
- **GitHub 已推送完成（2026-12-09）**：远端 `13127590597-beep/life-workbench`，main 分支 force push 成功（本地完整历史覆盖远端 API 提交）。远端 32 文件含 17 个 skill 文件 + workflow。workflow state=active，定时周检已生效。
  - 推送要点：本机 git 协议时通时不通（代理 502/直连超时），API 可通；fine-grained PAT 需勾「目录(Contents)=读写 + 工作流程(Workflows)=读写」，缺 workflow scope 时 GitHub 拒绝写 .github/workflows/*（git 和 API 都拒绝）。
  - 手动 dispatch 返回 403（token 缺 Actions 权限），但**定时触发用 GitHub 内置 token 不受影响**，周检照常跑。
  - token 只在命令内存用环境变量注入，不写 .git/config、不落盘；用完已清理临时推送脚本。
