# 周检优化日志（weekly-optimization-log）

> 配合 `.github/workflows/skill-qa.yml` 持续迭代。workflow 每周一 09:00（Asia/Shanghai）自动跑静态校验并把结果追加到本文件"自动校验"区；每次实跑发现新坑，手动追加"改进项"。

## 格式约定
每条记录：
```
## {{YYYY-MM-DD}}  {{主题}}
- 观察：{{现象/失败/偏差}}
- 根因：{{为什么}}
- 改进项：{{改哪个文件哪一段，怎么改}}
- 状态：pending / done
```

## 自动校验（workflow 写入）
<!-- workflow skill-qa.yml 在此追加：时间、校验项结果、是否通过 -->

## 改进项（手动）

## 2026-12-08  LibTV 算力不足（非会员额度耗尽）
- 观察：`create_node`（末班司机/第7乘客·虚影，run=true）返回 `generation_rejected`，`code=COMMERCIAL_BLOCKED`、`blockType=insufficient_credits`、`retryable=false`；节点已创建但无 task、未出图。
- 根因：账户为「非会员」`accountLevel=0`、`effective=false`（doctor.identity），免费算力已用完；同会话早期「林小满·角色」4 张（task 20261208152803466822091 SUCCEEDED）是剩余额度耗尽前的最后一批。
- 改进项：
  - `references/libtv-integration.md` 阶段 3 前置增加「额度门」：`create_node(run=true)` / `generate_video` 之前先 `doctor`，当 `identity.accounts[].accountLevel==0 且 effective==false` 或剩余额度不足时，提前告知用户需充值/升级会员，不要等到生成被拒。
  - 失败处理规范：`insufficient_credits` 是 `retryable=false`，**禁止**用同 key 或新 key 重试；节点已建（如 i-4BYednLB0S / i-tr9wnwg4IK）属空壳，需充值后重发 generation。
  - 展示兜底：结果卡在移动端不可见时，用 `read_node` 取 `taskResult.images[].previewPath` 可下载 URL → `curl --noproxy` 落地本地 → `present_files`，比 `inspect_media`/`show_generation_result` 更稳。
- 状态：done（已记）

## AUTO-VALIDATION 2026-12-08T16:26:23Z
- static: success
- run: workflow=skill-qa @ refs/heads/main commit=6077c20e88c8869c412ef85a9a5cd1796c9ed9fa

## 2026-12-09  首条端到端复盘（末班公交·林小满）
- 观察：首条完整视频走完四阶段，产出 20.3s 成片；同时暴露 8 个坑（2 个 P0、6 个 P1）+ 6 条有效经验。已生成 Obsidian 复盘笔记 `D:/ObsidianVault/05-Skills 技能/复盘迭代/2026-12-09-末班公交林小满.md`。
- 根因：P0 是「生成前没查额度/参数契约」的机制问题；P1 是工具互斥、失败节点重复建、环境限制、PAT 权限等操作细节未前置。
- 改进项：
  - `SKILL.md` 新增**阶段 4 复盘迭代**（K-D-F-L 四步法），质量门加「读历史复盘检查项」「出片后复盘」两条。
  - 新建 `references/retrospective-workflow.md`（复盘方法论）+ `assets/retrospective-note-template.md`（8 字段笔记模板，带 YAML frontmatter）。
  - `references/libtv-integration.md` 常见坑追加：空壳节点复用 `update_node`、`startFrameNode` 与 `left` 互斥、`mj-niji8` count 只能 4、`insufficient_credits` 禁止重试。
  - GitHub 操作坑：fine-grained PAT 需同时勾 Contents + Workflows 双读写，否则 `.github/workflows/*` git/API 均 403；手动 dispatch 需 Actions 权限（定时触发用内置 token 不受影响）。
- 状态：done（已固化，Obsidian 笔记 + skill 本体 + 周检日志三处落地）

## AUTO-VALIDATION 2026-12-13T02:45:04Z
- static: success
- run: workflow=skill-qa @ refs/heads/main commit=e100d0c495507ee94566ff8626e6bac6afca9196

## AUTO-VALIDATION 2026-12-20T01:44:09Z
- static: success
- run: workflow=skill-qa @ refs/heads/main commit=7578abeae4bb06c5fb5f0d3df6f80fdaf1ac58ce
