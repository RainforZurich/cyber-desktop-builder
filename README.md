# Cyber Desktop Builder

一套在 Windows 上搭建赛博桌面的复现包：AI 生成的霓虹雨动态壁纸、实时系统监控面板、底部 Dock，以及一只会跟着 WorkBuddy 状态变化的赛博桌宠。

全部在本地运行，数据不上传。

## 效果

- 动态壁纸，赛博城市 + 霓虹雨，GPU 占用从 97% 优化到 29%
- 右上角监控面板，CPU / 内存 / GPU / 显存 / 网速 / 磁盘 / 最近应用
- 底部 Dock，常用应用随手打开
- 桌宠猫，异色瞳、电路纹、耳机、霓虹键盘鼠标，能同步 AI 工作状态

## 仓库里有什么

| 路径 | 说明 |
|---|---|
| `SKILL.md` | 给 WorkBuddy 用的技能说明，说「帮我搭一套赛博桌面」即可触发 |
| `references/ARTICLE.md` | 完整改造过程与组件清单 |
| `references/PITFALLS.md` | 十几个实际踩过的坑及解法 |
| `scripts/collector.py` | GPU 与前台应用采集，推给 Rainmeter |
| `scripts/make-cyber-cat.py` | 通过 KuroCat MCP 捏出赛博猫 |
| `scripts/run_watchdog_hidden.py` | 无窗口启动 watchdog |
| `scripts/watchdog_collector.ps1` | 计划任务用的守护脚本 |
| `assets/wallpaper/index.html` | Canvas 霓虹雨动效源码 |
| `assets/wallpaper/bg.jpg.b64` | AI 生成的城市底图，base64 文本版 |
| `tools/restore_wallpaper.py` | 把上面的 base64 还原成 `bg.jpg` |
| `cyber-desktop-builder.zip.b64` | 完整目录的打包版，base64 文本 |
| `tools/restore_zip.py` | 把上面的 base64 还原成完整 zip |

## 怎么用

1. 把本仓库放到 `~/.workbuddy/skills/cyber-desktop-builder/`
2. 先跑一次 `python tools/restore_wallpaper.py`，还原壁纸底图 `assets/wallpaper/bg.jpg`
3. 想要现成压缩包的话，跑 `python tools/restore_zip.py` 还原 `cyber-desktop-builder.zip`
4. 在 WorkBuddy 中说「帮我搭一套赛博桌面」
5. 或者手动跑 `scripts/` 里的脚本，配合下面这些软件

## 依赖与致谢

| 用途 | 项目 |
|---|---|
| 动态壁纸引擎 | [Lively Wallpaper](https://github.com/rocksdanister/lively)（开源免费） |
| 壁纸渲染 | Microsoft Edge WebView2 Runtime |
| 监控面板 | [Rainmeter](https://www.rainmeter.net/)（开源免费） |
| 底部 Dock | CedroModernDock（DeviantArt，免费） |
| 桌宠本体 | [KuroCat](https://github.com/qianyiai/KuroCat) v5.1.3，Tauri 2 + Rust（开源免费，内置 MCP） |
| 系统数据 | `nvidia-smi` + Windows Win32 API |
| 状态联动 | WorkBuddy Hooks → KuroCat 本地 MCP |

桌宠部分是在 KuroCat 基础上改的，原项目在这里：https://github.com/qianyiai/KuroCat

## 注意事项

- 仅适用于 Windows x64。
- 改桌宠源码前请先备份 `KuroCat.exe`，包内脚本不能替代你自己的判断。
- 本项目只是个人学习与桌面个性化实践，使用时请遵守各依赖项目的许可协议。
- 壁纸底图是 AI 生成的，你可以换成自己的图片。
