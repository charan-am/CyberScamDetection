"""One-click local launcher used by ``run_v3.bat``.

Starts the Streamlit interface (and, on request, the FastAPI service), waits
until each one is genuinely healthy, opens the browser and stops only the
processes it started itself. It never looks up or kills other processes, so a
pre-existing server on another port is left alone.

Usage (normally via run_v3.bat):
    python scripts/v3_launcher.py [--with-api] [--no-browser]
                                  [--port 8501] [--api-port 8000]
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOG_DIR = Path(os.environ.get("TEMP") or ROOT) / "cyberguardian-v3"
STATE_FILE = LOG_DIR / "launcher-state.json"
STREAMLIT_ENTRY = "app/streamlit_app.py"
API_ENTRY = "scamdetector.api:app"
SETUP_HINT = (
    "Set up the environment first:\n"
    "  uv venv --python 3.12.16 .venv\n"
    "  .venv\\Scripts\\activate\n"
    "  uv pip install -r requirements.txt -r requirements-dev.txt\n"
    "  uv pip install -e ."
)


def _port_free(port: int, host: str = "127.0.0.1") -> bool:
    # A connect test catches servers already bound with SO_REUSEADDR, which on
    # Windows can still let a second bind succeed. Bind-then-close is the
    # second half: it catches a reserved but not yet listening port.
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.3)
        try:
            if probe.connect_ex((host, port)) == 0:
                return False
        except OSError:
            pass
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        try:
            sock.bind((host, port))
        except OSError:
            return False
    return True


def _choose_port(preferred: int | None, start: int, end: int, label: str) -> int:
    if preferred is not None:
        if not _port_free(preferred):
            raise SystemExit(
                f"ERROR: {label} port {preferred} is already in use. "
                "Close that program or pass a different --port."
            )
        return preferred
    for port in range(start, end + 1):
        if _port_free(port):
            return port
    raise SystemExit(f"ERROR: no free {label} port found in {start}-{end}.")


def _log_tail(path: Path, lines: int = 25) -> str:
    try:
        text = path.read_text(encoding="utf-8", errors="replace").splitlines()
    except OSError:
        return "(log file not available)"
    return "\n".join(text[-lines:])


def _wait_for(
    url: str,
    process: subprocess.Popen,
    log: Path,
    label: str,
    timeout: float = 120.0,
) -> None:
    deadline = time.time() + timeout
    last_error = ""
    while time.time() < deadline:
        if process.poll() is not None:
            print(f"\nERROR: {label} stopped before it became healthy.")
            print(f"Recent {label} output:\n{_log_tail(log)}")
            raise SystemExit(1)
        try:
            with urllib.request.urlopen(url, timeout=2) as response:
                if response.status == 200:
                    return
        except (urllib.error.URLError, OSError, TimeoutError) as exc:
            last_error = str(exc)
        time.sleep(0.5)
    print(f"\nERROR: {label} did not become healthy within {int(timeout)} seconds.")
    print(f"Last error: {last_error}")
    print(f"Recent {label} output:\n{_log_tail(log)}")
    raise SystemExit(1)


def _start(cmd: list[str], log_name: str) -> tuple[subprocess.Popen, Path, object]:
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / log_name
    log_file = log_path.open("w", encoding="utf-8", errors="replace")
    env = os.environ.copy()
    env.setdefault("PYTHONUNBUFFERED", "1")
    env.setdefault("PYTHONIOENCODING", "utf-8")
    process = subprocess.Popen(
        cmd,
        cwd=str(ROOT),
        stdout=log_file,
        stderr=subprocess.STDOUT,
        env=env,
    )
    return process, log_path, log_file


def _stop(process: subprocess.Popen) -> None:
    if process.poll() is not None:
        return
    process.terminate()
    try:
        process.wait(timeout=8)
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait(timeout=5)


def _write_state(state: dict) -> None:
    """Record only the PIDs this launcher owns, for crash diagnostics."""
    try:
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        if state:
            STATE_FILE.write_text(json.dumps(state, indent=2), encoding="utf-8")
        else:
            STATE_FILE.unlink(missing_ok=True)
    except OSError:
        pass


def _require(module: str, package_hint: str) -> None:
    if importlib.util.find_spec(module) is None:
        print(f"ERROR: the Python package '{module}' is not installed.")
        print(package_hint)
        raise SystemExit(1)


def _install_interrupt_handlers() -> None:
    """Treat Ctrl+Break like Ctrl+C so cleanup always runs."""

    def _raise(_signum, _frame):
        raise KeyboardInterrupt

    for name in ("SIGINT", "SIGBREAK"):
        number = getattr(signal, name, None)
        if number is None:
            continue
        try:
            signal.signal(number, _raise)
        except (OSError, ValueError):
            pass


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Launch AI CyberGuardian V3 locally.")
    parser.add_argument("--with-api", action="store_true", help="also start the FastAPI service")
    parser.add_argument("--no-browser", action="store_true", help="do not open a browser")
    parser.add_argument("--port", type=int, default=None, help="preferred Streamlit port")
    parser.add_argument("--api-port", type=int, default=None, help="preferred API port")
    parser.add_argument("--timeout", type=float, default=120.0, help="health-check timeout in seconds")
    args = parser.parse_args(argv)

    try:
        sys.stdout.reconfigure(line_buffering=True)
    except (AttributeError, ValueError):
        pass
    _install_interrupt_handlers()

    print("AI CyberGuardian V3 - local launcher")
    print(f"Python: {sys.version.split()[0]} ({sys.executable})")

    _require("streamlit", SETUP_HINT)
    if args.with_api:
        _require("uvicorn", SETUP_HINT)
        _require("fastapi", SETUP_HINT)

    streamlit_port = _choose_port(args.port, 8501, 8599, "Streamlit")
    api_port = _choose_port(args.api_port, 8000, 8099, "API") if args.with_api else None

    streamlit_cmd = [
        sys.executable,
        "-m",
        "streamlit",
        "run",
        STREAMLIT_ENTRY,
        "--server.headless",
        "true",
        "--server.address",
        "127.0.0.1",
        "--server.port",
        str(streamlit_port),
        "--browser.gatherUsageStats",
        "false",
    ]

    streamlit_proc = None
    api_proc = None
    streamlit_log = None
    api_log = None
    handles: list[object] = []
    exit_code = 0
    try:
        print(f"Starting Streamlit on port {streamlit_port} ...")
        streamlit_proc, streamlit_log, handle = _start(streamlit_cmd, "streamlit.log")
        handles.append(handle)
        _write_state({"streamlit": streamlit_proc.pid, "api": None})
        _wait_for(
            f"http://127.0.0.1:{streamlit_port}/_stcore/health",
            streamlit_proc,
            streamlit_log,
            "Streamlit",
            args.timeout,
        )

        if args.with_api and api_port is not None:
            api_cmd = [
                sys.executable,
                "-m",
                "uvicorn",
                API_ENTRY,
                "--host",
                "127.0.0.1",
                "--port",
                str(api_port),
            ]
            print(f"Starting the API on port {api_port} ...")
            api_proc, api_log, handle = _start(api_cmd, "api.log")
            handles.append(handle)
            _write_state({"streamlit": streamlit_proc.pid, "api": api_proc.pid})
            _wait_for(
                f"http://127.0.0.1:{api_port}/ready",
                api_proc,
                api_log,
                "API",
                args.timeout,
            )

        app_url = f"http://127.0.0.1:{streamlit_port}/"
        print("")
        print("=" * 62)
        print("AI CyberGuardian V3 is running")
        print(f"  App      {app_url}")
        if args.with_api and api_port is not None:
            print(f"  API      http://127.0.0.1:{api_port}/")
            print(f"  API docs http://127.0.0.1:{api_port}/docs")
        print(f"  Logs     {LOG_DIR}")
        print("")
        print("Press Ctrl+C in this window to stop the servers started here.")
        print("=" * 62)
        print("")

        if not args.no_browser:
            try:
                webbrowser.open(app_url)
            except Exception:
                print(f"Could not open a browser automatically. Open {app_url}")

        while True:
            if streamlit_proc.poll() is not None:
                print("ERROR: Streamlit exited unexpectedly.")
                print(_log_tail(streamlit_log) if streamlit_log else "")
                exit_code = 1
                break
            if api_proc is not None and api_proc.poll() is not None:
                print("ERROR: the API exited unexpectedly.")
                print(_log_tail(api_log) if api_log else "")
                exit_code = 1
                break
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nStopping the servers started by this launcher ...")
    finally:
        for process in (api_proc, streamlit_proc):
            if process is not None:
                _stop(process)
        _write_state({})
        for handle in handles:
            try:
                handle.close()
            except Exception:
                pass
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
