"""Collect GPU stats + latest app and push them into the Rainmeter skin.

Rainmeter's command-line bang must be passed as SEPARATE arguments:
    Rainmeter.exe !SetVariable <name> <value> <config>
Passing a single quoted string causes "Unable to parse command line
arguments" popups and spawns duplicate Rainmeter processes.
"""
import ctypes
import os
import shutil
import subprocess
import time
from pathlib import Path
from ctypes import wintypes

# Hide console windows for child processes (nvidia-smi, Rainmeter).
# Without this, each subprocess call flashes a black console window.
CREATE_NO_WINDOW = 0x08000000
SUBPROC_FLAGS = {"creationflags": CREATE_NO_WINDOW}

RM_DATA = Path.home() / "AppData" / "Roaming" / "Rainmeter"
GPU_FILE = str(RM_DATA / "gpu_stats.txt")
APP_FILE = str(RM_DATA / "running_apps.txt")
SMI = shutil.which("nvidia-smi") or r"C://Program Files//NVIDIA Corporation//NVSMI//nvidia-smi.exe"
RM = shutil.which("Rainmeter.exe") or r"C://Program Files//Rainmeter//Rainmeter.exe"
SKIN = "NeonMonitor" + chr(92) + "NeonMonitor"

SKIP = {
    "explorer", "program manager", "powershell", "powershell_ise", "pwsh",
    "conhost", "cmd", "windowsterminal", "openconsole", "windows terminal",
    "rainmeter", "workbuddy", "python", "pythonw", "lively", "lively wallpaper",
    "cedromoderndock", "applicationframehost", "textinputhost", "systemsettings",
    "winstore.app", "runtimebroker", "searchhost", "startmenuexperiencehost",
    "shellexperiencehost", "lockapp", "searchapp", "audiodg", "ctfmon",
    "nvcontainer", "nvidia", "spoolsv", "smartscreen", "securityhealthservice",
}

FRIENDLY = {
    "msedge": "Edge", "chrome": "Chrome", "steam": "Steam",
    "wechat": "WeChat", "weixin": "WeChat", "feishu": "Feishu",
    "dingtalk": "DingTalk", "dingtalklauncher": "DingTalk",
    "baidunetdisk": "Baidu Netdisk", "quark": "Quark", "doubao": "Doubao",
    "kurocat": "KuroCat", "photos": "Photos", "microsoft.photos": "Photos",
    "settings": "Settings", "store": "Store", "notepad": "Notepad",
}

PROCESS_QUERY_LIMITED_INFORMATION = 0x1000
user32 = ctypes.windll.user32
kernel32 = ctypes.windll.kernel32


class FILETIME(ctypes.Structure):
    _fields_ = [
        ("dwLowDateTime", wintypes.DWORD),
        ("dwHighDateTime", wintypes.DWORD),
    ]


def process_info(hwnd):
    pid = wintypes.DWORD()
    user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
    if not pid.value:
        return None
    h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
    if not h:
        return None
    try:
        creation = FILETIME()
        dummy = FILETIME()
        ok = kernel32.GetProcessTimes(
            h, ctypes.byref(creation), ctypes.byref(dummy),
            ctypes.byref(dummy), ctypes.byref(dummy),
        )
        created = ((creation.dwHighDateTime << 32) | creation.dwLowDateTime) if ok else 0
        buf = ctypes.create_unicode_buffer(1024)
        size = wintypes.DWORD(1024)
        ok = kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size))
        raw = os.path.basename(buf.value) if ok else ""
        return os.path.splitext(raw)[0].lower(), created
    finally:
        kernel32.CloseHandle(h)


def latest_app():
    windows = []
    WNDENUMPROC = ctypes.WINFUNCTYPE(wintypes.BOOL, wintypes.HWND, wintypes.LPARAM)

    def callback(hwnd, _):
        if not user32.IsWindowVisible(hwnd):
            return True
        n = user32.GetWindowTextLengthW(hwnd)
        if n <= 0:
            return True
        buf = ctypes.create_unicode_buffer(n + 1)
        user32.GetWindowTextW(hwnd, buf, n + 1)
        if not buf.value.strip():
            return True
        info = process_info(hwnd)
        if info:
            windows.append((info[0], info[1]))
        return True

    user32.EnumWindows(WNDENUMPROC(callback), 0)
    apps = [w for w in windows if w[0] and w[0] not in SKIP]
    apps.sort(key=lambda w: w[1], reverse=True)
    if not apps:
        return "None"
    name = apps[0][0]
    return FRIENDLY.get(name, name)


def gpu_stats():
    r = subprocess.run(
        [SMI, "--query-gpu=temperature.gpu,utilization.gpu,memory.used",
         "--format=csv,noheader,nounits"],
        capture_output=True, text=True, timeout=5, **SUBPROC_FLAGS,
    )
    parts = r.stdout.strip().split("\n")[0].split(",")
    if len(parts) < 3:
        return None
    return int(parts[0].strip()), int(parts[1].strip()), int(parts[2].strip())


def push(var, value):
    subprocess.run(
        [RM, "!SetVariable", var, str(value), SKIN],
        capture_output=True, timeout=5, **SUBPROC_FLAGS,
    )


def write_file(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)


while True:
    try:
        app = latest_app()
        write_file(APP_FILE, app)
    except Exception:
        app = "None"

    stats = None
    try:
        stats = gpu_stats()
        if stats:
            temp, util, mem = stats
            write_file(GPU_FILE, "%d|%d|%d" % (temp, util, mem))
    except Exception:
        pass

    if stats:
        temp, util, mem = stats
        for var, val in (
            ("GPUTemp", temp), ("GPUUtil", util), ("GPUMem", mem),
            ("LatestApp", app),
        ):
            push(var, val)

    time.sleep(3)
