# 赛博桌面踩坑全集

按"现象 → 原因 → 解法"整理，来自实际部署过程。这些是最容易重复踩的坑。

---

## 1. Rainmeter 数据显示一次就 freezes

- **现象**：GPU / 前台应用数值停在皮肤加载那一刻，数据文件明明在更新
- **原因**：WebParser 读 `file://` 只在皮肤加载时读一次；`!UpdateMeasure`、`FinishAction` 都不会重新读本地文件
- **解法**：彻底放弃 WebParser，改成 Python 主动推变量：
  `rainmeter.exe !SetVariable <name> <value> <config>`
- **附带坑**：bang 必须拆成独立参数传给 `subprocess.run([...])`。拼成一个字符串会弹 "Unable to parse command line arguments"，并生成几十个僵尸 Rainmeter 进程

## 2. 桌面黑框不停闪

- **现象**：每秒闪一个黑色控制台窗口
- **原因**：后台采集器用 `python.exe` 跑，且它 spawn 的 `nvidia-smi`、`Rainmeter.exe` 每次调用都闪窗
- **解法**：
  - 主进程用 `pythonw.exe`（无窗口版本）
  - 每个 `subprocess.run` 加 `creationflags=0x08000000`（CREATE_NO_WINDOW）
- **通用规则**：后台 Python 脚本必须同时用 pythonw + CREATE_NO_WINDOW

## 3. 桌面蓝框每 2 分钟闪一次

- **现象**：蓝色 PowerShell 窗口一闪而过，周期性出现
- **原因**：计划任务用 `powershell.exe -WindowStyle Hidden`，但交互式登录下这个参数不生效
- **解法**：用 `scripts/run_watchdog_hidden.py`，由 pythonw 拉起 PowerShell 并加 CREATE_NO_WINDOW，把任务的启动命令换成它
- **验证方法**：用 Win32 EnumWindows 嗅探器抓 `ConsoleWindowClass` 窗口及 PID，看是哪个任务触发的
- **附带坑**：VBScript/wscript 启动器可能被安全策略当 LOLBin 拦截；`schtasks.exe` 可能在命令黑名单，改用 PowerShell `Start-ScheduledTask`

## 4. 计划任务里读不到窗口标题

- **现象**：`Get-Process.MainWindowTitle` 在计划任务上下文恒为 0 个窗口
- **原因**：任务上下文看不到交互桌面
- **解法**：改用 Python `ctypes` 的 `EnumWindows` + `GetWindowThreadProcessId`，按进程创建时间排序取最新的真实应用窗口

## 5. Rainmeter ini 中文乱码

- **现象**：`°`、`·` 显示成乱码 CJK
- **原因**：该 Rainmeter 构建按 ANSI 读 ini，UTF-8 BOM 也无效
- **解法**：整个 ini 只用 ASCII 字符（例如 `C` 代替 `°C`）

## 6. GPU 折线图看着像一直满载

- **现象**：GPU 明明 19%，折线却顶到最高
- **原因**：Calc measure 没设量程，Line meter 自动把最大值顶满
- **解法**：给 measure 加 `MinValue=0` / `MaxValue=100`
- **附带认知**：GPU 占用率（`utilization.gpu`）和显存占用（`memory.used/total`）是两个独立指标，不能用显存比例去质疑 GPU 占用率

## 7. Rust 编译卡死 30 分钟

- **现象**：编译停在 `as.exe`，进程 25 分钟只用了 0.015 秒 CPU，线程挂起
- **原因**：Git Bash 的管道 `| tail` 让汇编器句柄死锁
- **解法**：改用 PowerShell 原生环境，输出重定向到日志文件（`*> build.log`），不用管道

## 8. 编译出的 exe 启动失败（0xC0000135）

- **现象**：新编译的 GNU 版 exe 双击没反应，退出码 `0xC0000135`
- **原因**：GNU 编译版需要外部 `WebView2Loader.dll`，MSVC 版是内嵌的
- **解法**：从 cargo 缓存里找到 x64 版 `WebView2Loader.dll`，复制到 exe 同目录

## 9. 改了键盘但飘出的气泡还是白的

- **现象**：键帽已霓虹，但打字时飘出的方块还是白色
- **原因**：KuroCat 里键盘外观有三套独立绘制代码——静态键帽（`drawKeyboard`）、动态按键（`drawSingleKey`）、飘出气泡（`drawKeyBubbles`）；头顶状态气泡还是 DOM/CSS（`.agent-bubble`）
- **解法**：四处都要改（`catEngine.ts` 三处 + `style.css` 一处）

## 10. 皮肤接口改不了静态配色

- **现象**：`cat-schema.json` 没有键帽/鼠标外壳的颜色字段
- **原因**：这些颜色硬编码在源码里，皮肤接口只管"按下瞬间"的高亮色
- **解法**：改源码重编译；先确认是否真的值得——如果只是想要动态高亮，用皮肤 `accentColor` / `accentSideColor` 字段即可

## 11. 桌宠会话结束就退出

- **现象**：AI 会话结束后，工具启动的猫进程被一起清理
- **原因**：运行环境会把工具启动的子进程锁在会话里，普通启动方式都挡不住回收
- **解法**：把 KuroCat 快捷方式放进 Windows 启动文件夹 + 打开应用内自启开关，彻底自治。不要依赖 AI 会话保持进程在线

## 12. LATEST APP 显示 None

- **现象**：面板 LATEST APP 恒为 `None`
- **原因**：采集器任务（`RunningAppsCollector`）静默停止（State=Ready），变量推送中断
- **解法**：加 watchdog 计划任务，每 2 分钟检查状态，非 Running 就 `Start-ScheduledTask`。注意用无窗口启动器包装（见坑 3）

## 13. Hook 里的 `python` 解析到商店占位符（exit 49）

- **现象**：WorkBuddy hook 从不执行
- **原因**：HookExecutor 用 PortableGit bash，PATH 下 `python` 解析到 WindowsApps 商店占位符
- **解法**：hook 命令里用 WorkBuddy 自带 Python 的绝对路径；或用 curl 直连本地 HTTP 端点，零依赖

## 14. 长命令期间猫提前回 idle

- **现象**：跑 1–2 分钟的长命令时，猫中途变回空闲
- **原因**：working 状态默认 TTL 只有 45 秒，长命令期间没有新事件
- **解法**：写一个 injector，给长生命周期事件（PreToolUse/UserPromptSubmit/PermissionRequest/Notification）注入 `ttlMs=300000`；终止类事件（Stop/StopFailure/SessionEnd）保持默认短展示
