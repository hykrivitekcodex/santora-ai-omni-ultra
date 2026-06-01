"""Windows-friendly launcher for Santora Omni 7.8.9."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import time
import webbrowser
from pathlib import Path


def project_root() -> Path:
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent


def venv_python(root: Path) -> Path:
    if os.name == "nt":
        return root / ".venv" / "Scripts" / "python.exe"
        return root / ".venv" / "bin" / "python"


def log(root: Path, message: str) -> None:
    print(message, flush=True)
    runtime = root / "runtime"
    runtime.mkdir(exist_ok=True)
    with (runtime / "launcher.log").open("a", encoding="utf-8") as handle:
        handle.write(message + "\n")


def find_system_python() -> list[str]:
    override = os.environ.get("SANTORA_PYTHON")
    candidates: list[list[str]] = []
    if override:
        candidates.append([override])
    py_launcher = shutil.which("py")
    if py_launcher:
        candidates.append([py_launcher, "-3"])
    python = shutil.which("python")
    if python and Path(python).resolve() != Path(sys.executable).resolve():
        candidates.append([python])
    if not getattr(sys, "frozen", False):
        candidates.append([sys.executable])

    for candidate in candidates:
        try:
            subprocess.check_call(
                [*candidate, "-c", "import sys; raise SystemExit(0 if sys.version_info >= (3, 10) else 1)"],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            return candidate
        except Exception:
            continue
    raise RuntimeError("Python 3.10+ was not found. Install Python from https://python.org and tick 'Add Python to PATH'.")


def ensure_venv(root: Path) -> Path:
    py = venv_python(root)
    if not py.exists():
        log(root, "Creating .venv with system Python ...")
        system_python = find_system_python()
        subprocess.check_call([*system_python, "-m", "venv", str(root / ".venv")], cwd=root)
    return py


def ensure_requirements(root: Path, py: Path) -> None:
    marker = root / ".venv" / ".santora_requirements_installed"
    requirements = root / "requirements.txt"
    if marker.exists():
        return
    log(root, "Installing requirements. First run can take a few minutes ...")
    subprocess.check_call([str(py), "-m", "pip", "install", "--upgrade", "pip"], cwd=root)
    subprocess.check_call([str(py), "-m", "pip", "install", "-r", str(requirements)], cwd=root)
    marker.write_text("ok\n", encoding="utf-8")


def is_server_running(host: str, port: str) -> bool:
    import urllib.request

    try:
        urllib.request.urlopen(f"http://{host}:{port}", timeout=2).read(64)
        return True
    except Exception:
        return False


def pause_on_error(message: str) -> int:
    print("\nSantora launcher error:")
    print(message)
    print("\nTip: run RUN_SANTORA.bat or check runtime\\launcher.log for details.")
    try:
        input("\nPress Enter to close...")
    except Exception:
        pass
    return 1


def main() -> int:
    root = project_root()
    app = root / "streamlit_app.py"
    if not app.exists():
        return pause_on_error(f"streamlit_app.py not found next to launcher: {app}\nExtract the full ZIP before running the EXE.")
    try:
        env = os.environ.copy()
        env.setdefault("SANTORA_HOST", "127.0.0.1")
        env.setdefault("SANTORA_PORT", "7860")
        url = f"http://{env['SANTORA_HOST']}:{env['SANTORA_PORT']}"
        if is_server_running(env["SANTORA_HOST"], env["SANTORA_PORT"]):
            log(root, f"Santora is already running at {url}")
            webbrowser.open(url)
            return 0
        py = ensure_venv(root)
        ensure_requirements(root, py)
        log(root, f"Starting Santora Omni at {url}")
        proc = subprocess.Popen(
            [
                str(py),
                "-m",
                "streamlit",
                "run",
                str(app),
                "--server.address",
                env["SANTORA_HOST"],
                "--server.port",
                env["SANTORA_PORT"],
            ],
            cwd=root,
            env=env,
        )
        time.sleep(4)
        webbrowser.open(url)
        log(root, "Browser opened. Keep this window open while using Santora.")
        return proc.wait()
    except Exception as exc:
        log(root, f"ERROR: {exc}")
        return pause_on_error(str(exc))


if __name__ == "__main__":
    raise SystemExit(main())
