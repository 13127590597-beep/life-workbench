#!/usr/bin/env python3
"""把原始素材/分镜/工程包/成片批量同步到 GitHub（Contents API，绕开 git 协议不稳）。

安全约定：
  - token 只从环境变量 GH_TOKEN 读，绝不落盘 / 写 git config / 写日志。
  - 中文路径逐段 URL 编码（safe=""），避免 404。
  - 先 GET 比对 size，相同则跳过，避免重复 commit。
  - 支持 --dry-run 预览要传哪些文件。

用法:
  export GH_TOKEN=github_pat_xxx
  python sync_to_github.py <repo> <project_dir> [--slug name] [--dry-run]
"""
import os, sys, json, base64, argparse, urllib.request, urllib.error, urllib.parse

API = "https://api.github.com"
HEADERS = {
    "Accept": "application/vnd.github+json",
    "Content-Type": "application/json",
    "User-Agent": "world-first-handsome-sync",
}
# 不进仓库的临时/冗余文件
EXCLUDE_DIRS = {"__pycache__", "_probe", "verify_frames", "verify_v2", ".git"}
EXCLUDE_EXT = {".tmp", ".log"}
MAX_SIZE = 100 * 1024 * 1024  # 100MB (GitHub Contents API 上限)

opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))  # 强制直连


def req(token, method, path, data=None):
    h = dict(HEADERS)
    h["Authorization"] = f"Bearer {token}"
    url = API + path
    r = urllib.request.Request(url, data=json.dumps(data).encode() if data else None,
                               headers=h, method=method)
    try:
        with opener.open(r, timeout=120) as resp:
            return json.load(resp)
    except urllib.error.HTTPError as e:
        body = e.read().decode(errors="replace")[:300]
        return {"_error": e.code, "detail": body}
    except Exception as e:
        return {"_error": 0, "detail": str(e)[:200]}


def ep(path):
    return "/".join(urllib.parse.quote(s, safe="") for s in path.split("/"))


def collect(project_dir, skill_dir):
    files = []
    for root, dirs, names in os.walk(project_dir):
        dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
        for n in names:
            if os.path.splitext(n)[1].lower() in EXCLUDE_EXT:
                continue
            p = os.path.join(root, n)
            if os.path.getsize(p) > MAX_SIZE:
                continue
            files.append(p)
    if skill_dir and os.path.isdir(skill_dir):
        for root, dirs, names in os.walk(skill_dir):
            dirs[:] = [d for d in dirs if d not in EXCLUDE_DIRS]
            for n in names:
                if os.path.splitext(n)[1].lower() in EXCLUDE_EXT:
                    continue
                p = os.path.join(root, n)
                files.append(p)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("repo")
    ap.add_argument("project_dir")
    ap.add_argument("--slug", default="output")
    ap.add_argument("--skill-dir", default=None)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    token = os.environ.get("GH_TOKEN")
    if not token and not args.dry_run:
        print("ERROR: 请先 export GH_TOKEN=<token>（不落盘）")
        return 2

    files = collect(args.project_dir, args.skill_dir)
    print(f"collected {len(files)} files")

    todo = []
    for p in files:
        rel = os.path.relpath(p, os.path.dirname(os.path.dirname(args.project_dir))).replace("\\", "/")
        size = os.path.getsize(p)
        if args.dry_run:
            todo.append((p, rel, size, "DRY"))
            continue
        existing = req(token, "GET", f"/repos/{args.repo}/contents/{ep(rel)}?ref=main")
        if isinstance(existing, dict) and existing.get("size") == size and "sha" in existing:
            todo.append((p, rel, size, "SKIP"))
        else:
            todo.append((p, rel, size, "PUT"))

    for p, rel, size, act in todo:
        print(f"  {act:4} {rel:70} {size/1024:8.1f}KB")
        if act != "PUT":
            continue
        content = base64.b64encode(open(p, "rb").read()).decode()
        payload = {
            "message": f"chore(artifacts): sync {args.slug} {os.path.basename(rel)}",
            "content": content,
            "branch": "main",
        }
        existing = req(token, "GET", f"/repos/{args.repo}/contents/{ep(rel)}?ref=main")
        if isinstance(existing, dict) and "sha" in existing:
            payload["sha"] = existing["sha"]
        res = req(token, "PUT", f"/repos/{args.repo}/contents/{ep(rel)}", payload)
        if isinstance(res, dict) and "_error" in res:
            print(f"      !! FAIL {res['_error']}: {res['detail'][:120]}")
        elif ".github/workflows/" in rel:
            print("      (workflow file synced)")

    n_put = sum(1 for _, _, _, a in todo if a == "PUT")
    print(f"\nDONE: {n_put} uploaded, {len(todo)-n_put} skipped/dry")
    return 0


if __name__ == "__main__":
    sys.exit(main())
