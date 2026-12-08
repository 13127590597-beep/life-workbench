#!/usr/bin/env python3
"""
build_libtv_payload.py
把"填好的分镜表"转成可直接喂给 LibTV MCP 的载荷：
  1) create_script_v2 的 rows（分镜表）
  2) 每镜 generate_video 的参数骨架（prompt 含 {{Node <id>}} 引用占位）

设计原则：
- 确定性、可重复执行、不联网。只生成"载荷"，不调用 LibTV MCP（调用由 Agent 执行）。
- 模型 id / params 键值不臆造：留 <MODEL_xxx> 与 inputContract 占位，执行前由
  search_models + get_model 填实（见 references/libtv-integration.md）。
- nodeId 在执行 create_node 后拿到，用 --node-map 传入做替换。

用法：
  python build_libtv_payload.py storyboard.json --slug my-drama --out libtv_payload.json
  python build_libtv_payload.py storyboard.json --node-map char_A=abc123,scene_S1=def456

输入 storyboard.json 结构（与 assets/video-script-storyboard-template.md C 区对齐）：
{
  "slug": "my-drama",
  "platform": "douyin",
  "duration_seconds": 30,
  "aspect_ratio": "9:16",
  "assets": {
     "characters": [{"id":"char_A","name":"角色A","imagePrompt":"...外貌..."}],
     "scenes":     [{"id":"scene_S1","name":"场景S1","imagePrompt":"...视觉..."}]
  },
  "shots": [
     {"index":1,"shotSize":"特写","durationSeconds":3,
      "plotDescription":"...画面...","dialogue":"...原创对白...",
      "emotion":"悬念","lightingAndAtmosphere":"冷光夜景",
      "audioEffects":"低频嗡鸣","characters":["char_A"],"sceneAssetIds":["scene_S1"]}
  ]
}
"""
import argparse
import json
import sys


def build_script_rows(storyboard):
    """生成 create_script_v2 的 rows 与 assets。"""
    rows = []
    for s in storyboard["shots"]:
        duration = int(s.get("durationSeconds", 3))
        if not (1 <= duration <= 15):
            raise ValueError(
                f"镜#{s.get('index')} durationSeconds={duration} 超出 LibTV 范围 1-15s，请拆分"
            )
        rows.append(
            {
                "durationSeconds": duration,
                "plotDescription": s.get("plotDescription", ""),
                "dialogue": s.get("dialogue", ""),
                "shotSize": s.get("shotSize", ""),
                "emotion": s.get("emotion", ""),
                "lightingAndAtmosphere": s.get("lightingAndAtmosphere", ""),
                "audioEffects": s.get("audioEffects", ""),
                "characters": [
                    {"characterName": c} for c in s.get("characters", [])
                ],
                "sceneAssetIds": list(s.get("sceneAssetIds", [])),
            }
        )
    assets = {
        "characters": [
            {"id": c["id"], "name": c.get("name", c["id"])}
            for c in storyboard.get("assets", {}).get("characters", [])
        ],
        "scenes": [
            {"id": sc["id"], "name": sc.get("name", sc["id"])}
            for sc in storyboard.get("assets", {}).get("scenes", [])
        ],
    }
    return rows, assets


def build_video_params(storyboard, node_map):
    """生成每镜 generate_video 参数骨架（含 {{Node}} 引用）。"""
    slug = storyboard.get("slug", "wss")
    out = []
    for s in storyboard["shots"]:
        idx = s.get("index", 0)
        char_refs = []
        for c in s.get("characters", []):
            nid = node_map.get(c, f"<NODE:{c}>")
            char_refs.append(nid)
        scene_refs = []
        for sc in s.get("sceneAssetIds", []):
            nid = node_map.get(sc, f"<NODE:{sc}>")
            scene_refs.append(nid)

        ref_lines = []
        for c, nid in zip(s.get("characters", []), char_refs):
            ref_lines.append(f"{c}={{Node {nid}}}")
        for sc, nid in zip(s.get("sceneAssetIds", []), scene_refs):
            ref_lines.append(f"场景{sc}={{Node {nid}}}")
        prompt = (
            f"{s.get('plotDescription','')}；" + "；".join(ref_lines) + "；" +
            f"{s.get('emotion','')} {s.get('lightingAndAtmosphere','')}".strip()
        )

        out.append(
            {
                "nodeType": "video",
                "name": f"shot_{idx:02d}",
                "model": "<VIDEO_MODEL_from_search_models>",
                "intent": "generate",
                "durationSeconds": s.get("durationSeconds"),
                "prompt": prompt,
                "referenceImageNodes": char_refs + scene_refs,
                "params": {
                    "aspectRatio": storyboard.get("aspect_ratio", "9:16"),
                    "resolution": "<from_get_model_inputContract>",
                },
                "idempotencyKey": f"wss-{slug}-shot-{idx:02d}",
                "_note": "model 与 params 键值执行前由 search_models + get_model(inputContract) 填实；nodeId 用 create_node 返回替换",
            }
        )
    return out


def main():
    p = argparse.ArgumentParser()
    p.add_argument("storyboard", help="填好的分镜表 JSON")
    p.add_argument("--out", default="libtv_payload.json")
    p.add_argument("--node-map", default="", help="char_A=nodeId,scene_S1=nodeId")
    args = p.parse_args()

    sb = json.load(open(args.storyboard, encoding="utf-8"))
    node_map = {}
    if args.node_map:
        for kv in args.node_map.split(","):
            if "=" in kv:
                k, v = kv.split("=", 1)
                node_map[k.strip()] = v.strip()

    rows, assets = build_script_rows(sb)
    video_params = build_video_params(sb, node_map)

    payload = {
        "create_script_v2": {
            "name": sb.get("slug", "wss"),
            "rows": rows,
            "assets": assets,
            "idempotencyKey": f"wss-{sb.get('slug','wss')}-script",
        },
        "generate_video_per_shot": video_params,
        "assets_image_nodes_to_create_first": [
            {"nodeType": "image", "name": c["id"], "id": c["id"],
             "prompt": c.get("imagePrompt", ""),
             "model": "<IMAGE_MODEL_from_search_models>",
             "params": {"count": 1},
             "idempotencyKey": f"wss-{sb.get('slug','wss')}-asset-{c['id']}"}
            for c in sb.get("assets", {}).get("characters", [])
            + sb.get("assets", {}).get("scenes", [])
        ],
        "execution_order": [
            "doctor", "create_project",
            "create_node(image assets)", "create_script_v2",
            "generate_video(逐镜)", "inspect_media", "show_generation_result(按需)"
        ],
    }

    out_path = args.out
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    print(f"[OK] wrote {out_path}: {len(rows)} shots, {len(video_params)} video params")
    print("下一步：Agent 按 execution_order 调 LibTV MCP，model/params 由 search_models+get_model 填实。")


if __name__ == "__main__":
    sys.exit(main())
