---
name: cyber-desktop-builder
description: Build or reproduce a cyberpunk Windows desktop stack (animated Lively wallpaper, Rainmeter system monitor, KuroCat cyber pet with MCP hooks). This skill should be used when a user wants to create, replicate, or debug a similar desktop setup, reduce wallpaper GPU usage, fix Rainmeter live-data refresh, silently run background collectors, or customize KuroCat skins/keyboard/mouse. Includes hard-won fixes for common Windows pitfalls.
agent_created: true
---

# Cyber Desktop Builder

## Overview

Build and reproduce a four-layer cyberpunk Windows desktop:

1. **Visuals** — Lively Wallpaper animated canvas, Rainmeter monitor panel, CedroModernDock, KuroCat desktop pet
2. **Data** — Python collector (nvidia-smi + Win32 EnumWindows) pushed into Rainmeter
3. **Integration** — WorkBuddy hooks → KuroCat local MCP for live agent status
4. **Tuning** — disable heavy background services, keep transparency/animation

Everything runs locally without internet after setup. Use this skill for setup, replication, optimization and troubleshooting of this stack.

## Decision guide

| User intent | Go to |
|---|---|
| "Set up this cyber desktop from scratch" | ## Setup workflow |
| "Wallpaper eats too much GPU" | ## Wallpaper optimization |
| "Rainmeter values frozen / panel not updating" | ## Rainmeter live data |
| "Black/blue console windows keep flashing" | ## Silent background processes |
| "Customize the cat / neon keyboard / mouse" | ## KuroCat customization |
| "Cat doesn't react to my AI work" | ## WorkBuddy hook integration |
| "Something is broken" | ## Pitfall reference |

## Setup workflow

Follow in order. Confirm each layer before moving on.

1. **Install runtimes**: Lively Wallpaper, Rainmeter, KuroCat v5.1.3, Edge WebView2 Runtime, Python 3.13. KuroCat and Lively share WebView2 — install once.
2. **Wallpaper**: copy `assets/wallpaper/index.html` + `bg.jpg` into a Lively wallpaper folder, set via `Lively.exe setwp --file <path>`. Verify GPU load with nvidia-smi.
3. **Monitor panel**: install NeonMonitor skin (ini + background). Attach `scripts/collector.py` to logon via pythonw.exe. Skin ini MUST stay ASCII-only.
4. **Watchdog**: wrap watchdog powershell scripts with `scripts/run_watchdog_hidden.py` (see ## Silent background processes). Schedule every 2 minutes.
5. **Cyber cat**: start KuroCat, then run `python scripts/make-cyber-cat.py` (uses local MCP at 127.0.0.1:27420).
6. **Optional source rebuild**: for hardcoded keyboard/mouse/bubble colors, patch `src/catEngine.ts` + `src/style.css`, rebuild with Tauri GNU target (see ## KuroCat customization).
7. **Optional hooks**: configure WorkBuddy settings.json hooks to POST status to KuroCat `/hook`.

Bundled files: `scripts/` holds collector, launcher, watchdog, cat skin script; `assets/wallpaper/` holds the wallpaper source; `references/` has the full article and pitfall catalog.

## Wallpaper optimization

Animated canvas GPU cost comes from the render loop. Apply in this order until GPU load is acceptable:

1. Cap frame rate: `var FRAME_MS = 1000 / 20;` (20fps). Preserve animation speed with a time accumulator `tAcc`.
2. Render internally at reduced resolution and let CSS upscale:
   ```js
   DPR = Math.min(window.devicePixelRatio || 1, 1.5) * 0.75;
   ctx.imageSmoothingQuality = 'low';
   ```
3. Reduce particle counts (rain far/near, fog layers, glows) while keeping the signature neon groups.
4. Always re-sync edited `index.html` to the Lively library copy, then reload the wallpaper.

Observed result on a GTX 1060: 97% → 42–47% (30fps) → 33% (20fps) → 29% (0.75× render), temperature 72℃ → 62–64℃.

## Rainmeter live data

**Never use WebParser for frequently changing local files** — it reads `file://` only once at skin load and does not re-fetch on `!UpdateMeasure`.

Correct pattern — push variables from Python:

```python
subprocess.run(
    [RAINMETER_EXE, "!SetVariable", var, str(value), "NeonMonitor\\NeonMonitor"],
    capture_output=True, timeout=5, **SUBPROC_FLAGS,
)
```

Critical rules:
- Pass the bang as SEPARATE arguments. A single combined string triggers "Unable to parse command line arguments" popups and spawns dozens of zombie Rainmeter processes.
- Use `DynamicVariables=1` on meters so they redraw when a variable changes; no need for `!UpdateMeter`/`!Redraw`.
- In the skin ini, give Calc measures feeding Line meters explicit `MinValue=0` / `MaxValue=100`, otherwise the graph auto-scales and looks always full.
- Keep the ini ASCII-only if the Rainmeter build reads it as ANSI; `°` etc. become garbled.

## Silent background processes

Use BOTH measures for any periodic background script:

1. Run the main process with `pythonw.exe` (windowless), not `python.exe`.
2. Add `creationflags=0x08000000` (CREATE_NO_WINDOW) to EVERY `subprocess.run`, including `nvidia-smi` and `Rainmeter.exe`.

For scheduled tasks that call PowerShell: `-WindowStyle Hidden` is unreliable under Interactive logon — a blue console flashes each run. Wrap with `scripts/run_watchdog_hidden.py` and point the task action at `pythonw.exe` running that launcher with the .ps1 path as argument.

Notes:
- `wscript.exe` VBScript launchers may be blocked as LOLBin by security policy; use the pythonw launcher instead.
- `schtasks.exe` may be on command blacklists; use PowerShell `Start-ScheduledTask` to trigger tasks manually.
- Diagnose flashes with a Win32 EnumWindows sniffer logging new `ConsoleWindowClass` windows and their PIDs.

## KuroCat customization

### Skin only (no rebuild)

Talk to the local MCP endpoint `http://127.0.0.1:27420/mcp` (JSON-RPC 2.0; responses may be SSE — parse the `data:` line). Read `cat-schema.json` in the KuroCat folder for all fields.

```python
call("upsert_cat", {"cat": CYBER_SKIN_DICT, "activate": True})
call("update_settings", {"headphoneMode": "on", "collarColor": "blue"})
call("trigger_action", {"action": "happy", "text": "..."})
```

Config persists in `%APPDATA%\kuro-cat-pet\cats.json` and `settings.json`.

Colors used for the cyber skin: body `#0d101c`, outline `#241443`, cyan `#00f0ff`, magenta `#ff2bd6`. Circuit patterns are `spots` entries with part/x/y/rx/ry/color/opacity.

### Source rebuild (hardcoded visuals)

Hardcoded visuals live in `src/catEngine.ts` and `src/style.css`. Four separate drawing paths must ALL be patched for a consistent look:
- `drawKeyboard` — static keycaps and chassis
- `drawSingleKey` — animated pressed keys
- `drawKeyBubbles` — floating key bubbles (separate from keycaps!)
- `drawMiniMouse` — mouse body
- `.agent-bubble` in style.css — the DOM-based status bubble above the cat

Rebuild with GNU toolchain when MSVC is unavailable:

```powershell
$env:CARGO_TARGET_X86_64_PC_WINDOWS_GNU_LINKER = "gcc"
$env:RUSTUP_TOOLCHAIN = "stable-x86_64-pc-windows-gnu"
npx tauri build --target x86_64-pc-windows-gnu --no-bundle
```

Pitfalls:
- Do NOT pipe build output through `| tail` in Git Bash — it deadlocks `as.exe` (assembler hangs with ~0 CPU). Redirect to a log file in PowerShell instead.
- GNU build needs external `WebView2Loader.dll` (MSVC build embeds it). Copy an x64 copy from the cargo cache into the exe folder, or the exe fails with exit code `0xC0000135`.
- Back up the original exe before replacing; keep several rollback copies.

## WorkBuddy hook integration

In `~/.workbuddy/settings.json`, register command hooks for `UserPromptSubmit`, `PreToolUse`, `PermissionRequest`, `Notification`, `Stop`, `StopFailure`, `SessionEnd` that POST event JSON to `http://127.0.0.1:27420/agent/event`.

Use a Python injector with the bundled Python absolute path (bare `python` in the hook environment may resolve to a WindowsApps stub and exit 49). Inject `ttlMs=300000` for long-lived events (PreToolUse/UserPromptSubmit/PermissionRequest/Notification) so the cat does not fall back to idle during long commands. Always exit 0 so hooks never block the workflow.

For manual status pushes, use KuroCat MCP tool `set_agent_status` with `status`, `autoType`, `ttlMs`, `text`, and `trigger_action` for happy/pet/angry/curious/sleep/wake/tail_pat.

## Pitfall reference

See `references/PITFALLS.md` for the full catalog (10+ issues with symptom/cause/fix), and `references/ARTICLE.md` for the complete shareable article.

Quick list: WebParser caching; Rainmeter bang arguments; python.exe vs pythonw.exe; CREATE_NO_WINDOW; PowerShell MainWindowTitle invisible in scheduled tasks (use EnumWindows); ANSI ini encoding; Line meter scale; Git Bash pipe deadlock; missing WebView2Loader.dll; three keyboard drawing paths; LOLBin/blacklist blocked commands; cat process dying with session.

## System tuning (safe subset)

Stop + disable `WSearch`, `DiagTrack`, `SysMain`. Remove Edge auto-launch and unused media-server startup entries. Preserve user preferences: keep Windows transparency and animations ON. Never touch business-critical print components (e.g. shop printing agents) or AlibabaProtect without explicit user approval. Restore search with `Set-Service WSearch -StartupType Automatic; Start-Service WSearch`.
