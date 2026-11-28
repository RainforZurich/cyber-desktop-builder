#!/usr/bin/env python3
"""在原生黑猫基础上捏一只赛博小猫，通过 KuroCat 本地 MCP 热更新。"""
import json
import urllib.request

URL = "http://127.0.0.1:27420/mcp"


def call(name, args):
    payload = {
        "jsonrpc": "2.0", "id": 1, "method": "tools/call",
        "params": {"name": name, "arguments": args},
    }
    req = urllib.request.Request(
        URL, data=json.dumps(payload, ensure_ascii=False).encode("utf-8"),
        headers={"Content-Type": "application/json",
                 "Accept": "application/json, text/event-stream"},
        method="POST")
    raw = urllib.request.urlopen(req, timeout=8).read().decode("utf-8", "ignore")
    if raw.lstrip().startswith(("event:", "data:")):
        for line in raw.splitlines():
            if line.startswith("data:"):
                raw = line[5:].strip()
                break
    body = json.loads(raw)
    text = "".join(c.get("text", "") for c in body.get("result", {}).get("content", [])
                   if c.get("type") == "text")
    return not body.get("result", {}).get("isError"), text


CYBER = {
    "id": "cyber-kuro",
    "name": "赛博小猫",
    "emoji": "🐈‍⬛",
    "pattern": "solid",

    # 黑猫底色：保留纯黑轮廓，往冷蓝紫偏一点，和赛博壁纸同色温
    "furColor": "#0d101c",
    "furSecondaryColor": "#171126",
    "armColor": "#101322",
    "pawColor": "#121526",
    "tailColor": "#0d101c",
    "earOuterColor": "#0d101c",
    "earInnerColor": "#3b1d54",
    "earTipColor": "#ff2bd6",
    "earTuftColor": "#00f0ff",
    "tailTipColor": "#00f0ff",
    "outlineColor": "#241443",
    "legLineColor": "rgba(0, 240, 255, 0.34)",
    "armCreaseColor": "rgba(255, 43, 214, 0.34)",
    "whiskerColor": "rgba(0, 240, 255, 0.70)",

    # 霓虹异色瞳：左青右品红，竖瞳 + 眼线发光
    "eyeColorTop": "#00e5ff",
    "eyeColorBottom": "#00f0ff",
    "rightEyeColorTop": "#ff2bd6",
    "rightEyeColorBottom": "#ff5ce0",
    "eyeRimColor": "#00f0ff",
    "eyeCatchlight": True,
    "pupilShape": "slit",
    "pupilScale": 1.05,
    "eyeScale": 1.12,
    "eyeAspect": 0.94,
    "eyeTilt": 0.08,
    "eyeSpacing": 1.04,
    "squintColor": "#00f0ff",
    "squintGlowColor": "rgba(0, 240, 255, 0.72)",

    # 脸型和耳朵沿用猫的原始轮廓，只微微加宽加尖
    "faceShape": "round",
    "jawSquareness": 0.16,
    "headWidth": 1.04,
    "earShape": "cat",
    "earScale": 1.10,
    "earTilt": 0.06,

    "noseColor": "#ff2bd6",
    "noseShape": "small",
    "mouthColor": "rgba(0, 240, 255, 0.78)",
    "mouthShape": "w",
    "eyebrowStyle": "soft",
    "eyebrowColor": "rgba(0, 240, 255, 0.58)",
    "blushColor": "rgba(255, 43, 214, 0.55)",
    "blushAlways": True,

    # 按键高亮：青 + 品红，敲键盘时像霓虹灯在闪
    "accentColor": "#00f0ff",
    "accentSideColor": "#ff2bd6",

    # 电路纹路：额头天线、脸颊接口、胸口电路、前臂灯带
    "spots": [
        {"part": "head", "x": 0.0, "y": -0.56, "rx": 4, "ry": 13,
         "color": "#00f0ff", "opacity": 0.92},
        {"part": "head", "x": -0.66, "y": 0.08, "rx": 9, "ry": 4,
         "color": "#ff2bd6", "opacity": 0.88},
        {"part": "head", "x": 0.66, "y": 0.08, "rx": 9, "ry": 4,
         "color": "#00f0ff", "opacity": 0.88},
        {"part": "head", "x": -0.34, "y": -0.38, "rx": 7, "ry": 3,
         "color": "#ff2bd6", "opacity": 0.7},
        {"part": "head", "x": 0.34, "y": -0.38, "rx": 7, "ry": 3,
         "color": "#00f0ff", "opacity": 0.7},
        {"part": "body", "x": 0.0, "y": -0.42, "rx": 20, "ry": 4,
         "color": "#00f0ff", "opacity": 0.72},
        {"part": "body", "x": 0.0, "y": -0.20, "rx": 11, "ry": 6,
         "color": "#ff2bd6", "opacity": 0.58},
        {"part": "leftArm", "x": 0.58, "y": 0.0, "rx": 9, "ry": 4,
         "color": "#00f0ff", "opacity": 0.82},
        {"part": "rightArm", "x": 0.58, "y": 0.0, "rx": 9, "ry": 4,
         "color": "#ff2bd6", "opacity": 0.82},
    ],
}


def main():
    ok, msg = call("upsert_cat", {"cat": CYBER, "activate": True})
    print("捏猫:", "成功" if ok else "失败", msg[:500])
    if not ok:
        return 1
    ok, msg = call("update_settings", {
        "headphoneMode": "on",     # 强制戴上霓虹耳机
        "collarColor": "blue",     # 项圈选蓝，最接近赛博青
        "keyboardLayout": "65",    # 保留紧凑键盘
        "keyboardOrientation": "cat",
    })
    print("配件:", "成功" if ok else "失败", msg[:500])
    ok, msg = call("trigger_action", {
        "action": "happy", "sound": True, "source": "WorkBuddy",
        "text": "赛博小猫上线！",
    })
    print("打招呼:", "成功" if ok else "失败", msg[:300])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
