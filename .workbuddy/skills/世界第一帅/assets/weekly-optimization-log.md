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
