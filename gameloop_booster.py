"""
GameLoop Booster SAFE
- Zet GameLoop/Tencent emulator processen op High priority
- Zet CPU affinity op alle beschikbare CPU threads
- Zet Windows power plan tijdelijk naar Ultimate Performance of High Performance
- Maakt GEEN cheat/aim/recoil/hit-register wijzigingen
"""

import ctypes
import os
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import psutil
except ImportError:
    print("psutil ontbreekt. Installeer met: pip install psutil")
    sys.exit(1)

PROCESS_NAMES = {
    "AndroidEmulator.exe",
    "AndroidEmulatorEn.exe",
    "AndroidEmulatorEx.exe",
    "aow_exe.exe",
    "AppMarket.exe",
    "GameDownload.exe",
    "TBSWebRenderer.exe",
    "QMEmulatorService.exe",
    "TxGameAssistant.exe",
}

GAMELOOP_PATHS = [
    r"C:\Program Files\TxGameAssistant",
    r"C:\Program Files (x86)\TxGameAssistant",
    r"C:\Program Files\GameLoop",
    r"C:\Program Files (x86)\GameLoop",
]

LOG = Path.home() / "Desktop" / "gameloop_booster_log.txt"


def is_admin() -> bool:
    try:
        return bool(ctypes.windll.shell32.IsUserAnAdmin())
    except Exception:
        return False


def log(msg: str) -> None:
    line = f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] {msg}"
    print(line)
    try:
        with LOG.open("a", encoding="utf-8") as f:
            f.write(line + "\n")
    except Exception:
        pass


def run_cmd(cmd: list[str]) -> str:
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, shell=False)
        return (result.stdout + result.stderr).strip()
    except Exception as e:
        return str(e)


def set_power_plan() -> None:
    # Ultimate Performance GUID bestaat vaak op Windows Pro; anders gebruiken we High Performance.
    ultimate = "e9a42b02-d5df-448d-aa00-03f14749eb61"
    high = "8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c"

    log("Windows power plan optimaliseren...")
    run_cmd(["powercfg", "-duplicatescheme", ultimate])
    out = run_cmd(["powercfg", "-setactive", ultimate])
    if out:
        log(f"Ultimate Performance resultaat: {out}")

    active = run_cmd(["powercfg", "/getactivescheme"]).lower()
    if ultimate not in active:
        out = run_cmd(["powercfg", "-setactive", high])
        if out:
            log(f"High Performance resultaat: {out}")

    log(run_cmd(["powercfg", "/getactivescheme"]))


def optimize_process(proc: psutil.Process, cpu_count: int) -> bool:
    changed = False
    try:
        name = proc.name()
        if name not in PROCESS_NAMES:
            return False

        proc.cpu_affinity(list(range(cpu_count)))
        changed = True
        log(f"{name} PID {proc.pid}: CPU affinity = alle {cpu_count} threads")

        try:
            proc.nice(psutil.HIGH_PRIORITY_CLASS)
            log(f"{name} PID {proc.pid}: priority = HIGH")
        except Exception as e:
            log(f"{name} PID {proc.pid}: priority niet aangepast: {e}")

        return changed
    except (psutil.NoSuchProcess, psutil.AccessDenied) as e:
        log(f"Proces overslaan: {e}")
        return False
    except Exception as e:
        log(f"Fout bij proces: {e}")
        return False


def detect_gameloop_install() -> None:
    found = [p for p in GAMELOOP_PATHS if Path(p).exists()]
    if found:
        log("GameLoop map gevonden:")
        for p in found:
            log(f" - {p}")
    else:
        log("Geen standaard GameLoop map gevonden. Start GameLoop eerst en run deze tool opnieuw.")


def main() -> None:
    print("=" * 60)
    print("GameLoop Booster SAFE - geen cheats, alleen Windows performance")
    print("=" * 60)

    if not is_admin():
        print("Start deze EXE als Administrator voor beste resultaat.")
        print("Rechtsklik > Run as administrator")
        input("Druk Enter om af te sluiten...")
        return

    cpu_count = os.cpu_count() or psutil.cpu_count(logical=True) or 1
    log(f"CPU threads beschikbaar: {cpu_count}")
    detect_gameloop_install()
    set_power_plan()

    log("Zoeken naar GameLoop processen...")
    changed_any = False
    for proc in psutil.process_iter(["pid", "name"]):
        if optimize_process(proc, cpu_count):
            changed_any = True

    if not changed_any:
        log("Geen GameLoop proces gevonden. Start GameLoop + game, daarna deze tool opnieuw uitvoeren.")
    else:
        log("Optimalisatie klaar. Laat deze tool open of sluit hem; instellingen blijven tot proces herstart.")

    print()
    print("Klaar. Log staat op je Desktop: gameloop_booster_log.txt")
    input("Druk Enter om af te sluiten...")


if __name__ == "__main__":
    main()
