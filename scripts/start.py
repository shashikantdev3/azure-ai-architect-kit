"""Start Fernhollow Assist for the first time. You need Python 3.12 and nothing else.

  python scripts/start.py

1. Makes a folder for the packages (.venv), so that your other projects stay as they are.
2. Installs the packages into it. Each file is compared with a hash in requirements-dev.txt.
3. Starts the app with a stand-in for the AI model, and opens the chat page in your browser.

Run it again whenever you like: a step that is already done is skipped.
"""

from __future__ import annotations

import argparse
import hashlib
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VENV = ROOT / ".venv"
LOCK = ROOT / "requirements-dev.txt"
MARK = VENV / "kit-packages.sha256"


def venv_python() -> Path:
    return VENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def wrong_python(version: tuple[int, int]) -> str | None:
    if version == (3, 12):
        return None
    have = ".".join(map(str, version))
    again = "py -3.12 scripts/start.py" if os.name == "nt" else "python3.12 scripts/start.py"
    return (
        f"This kit is tested with Python 3.12. You started it with Python {have}.\n"
        "Install 3.12 next to it from https://www.python.org/downloads/ and run:\n"
        f"  {again}"
    )


def port_in_use(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(1)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def install() -> bool:
    """Make .venv and install the packages. True if everything is in place."""
    wanted = hashlib.sha256(LOCK.read_bytes()).hexdigest()
    if venv_python().is_file() and MARK.is_file() and MARK.read_text() == wanted:
        print("1 of 2  The packages are already installed.")
        return True
    print("1 of 2  Installing the packages into .venv. This takes a few minutes the first time.")
    if not venv_python().is_file():
        subprocess.run([sys.executable, "-m", "venv", str(VENV)], check=True)
    command = [str(venv_python()), "-m", "pip", "install", "--quiet"]
    command += ["--disable-pip-version-check", "--require-hashes", "--only-binary", ":all:"]
    if subprocess.run([*command, "-r", str(LOCK)], check=False).returncode:
        return False
    MARK.write_text(wanted)
    return True


def open_when_ready(url: str, port: int) -> None:
    for _ in range(120):
        if port_in_use(port):
            break
        time.sleep(0.5)
    else:
        return
    print(f"\nReady. The chat page is at {url}\nTo stop the app, press Ctrl+C in this window.\n")
    webbrowser.open(url)


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawTextHelpFormatter
    )
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-browser", action="store_true", help="only print the address")
    args = parser.parse_args()
    sys.stdout.reconfigure(line_buffering=True)  # keep our lines in order with the app's

    if message := wrong_python(sys.version_info[:2]):
        print(message)
        return 1
    if port_in_use(args.port):
        print(
            f"Something already uses port {args.port}. Is the app running in another window?\n"
            f"Stop it there with Ctrl+C, or use another port:\n"
            f"  python scripts/start.py --port {args.port + 1}"
        )
        return 1
    if not install():
        print(
            "\nThe installation did not finish. The reason is in the lines above.\n"
            "See docs/troubleshooting.md, section On your computer. Then run this again."
        )
        return 1

    url = f"http://localhost:{args.port}"
    print("2 of 2  Starting the app.")
    if args.no_browser:
        print(f"The chat page will be at {url}. To stop the app, press Ctrl+C.")
    else:
        threading.Thread(target=open_when_ready, args=(url, args.port), daemon=True).start()
    app = [str(venv_python()), str(ROOT / "scripts/run_local.py"), "--port", str(args.port)]
    try:
        return subprocess.run(app, cwd=ROOT, check=False).returncode
    except KeyboardInterrupt:
        print("Stopped.")
        return 0


if __name__ == "__main__":
    sys.exit(main())
