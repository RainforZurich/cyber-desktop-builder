"""Silent launcher for the watchdog PowerShell scripts.

Run this file with pythonw.exe (no console). The child powershell.exe is
also created with CREATE_NO_WINDOW, so neither process shows a window.

Usage:
  pythonw.exe run_watchdog_hidden.py <path-to-watchdog.ps1>
"""
import subprocess
import sys

CREATE_NO_WINDOW = 0x08000000


def main():
    if len(sys.argv) < 2:
        return 1
    ps1 = sys.argv[1]
    try:
        subprocess.run(
            [
                "powershell.exe", "-NoProfile", "-ExecutionPolicy", "Bypass",
                "-WindowStyle", "Hidden", "-File", ps1,
            ],
            creationflags=CREATE_NO_WINDOW,
            stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            timeout=90,
            check=False,
        )
    except Exception:
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
