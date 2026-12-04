"""The local model server: start, stop and status of llama.cpp's llama-server, installed into llm/
by scripts/setup.py. It stops only a server it started itself (noted in llm/server.json)."""
import csv
import json
import os
import shutil
import signal
import socket
import subprocess
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PORT = 8080                 # the default of [llm] url
CONTEXT = 8192
# all layers on the GPU; the prompt cache is kept small, as it takes ordinary memory
GPU_OPTIONS = ["-ngl", "99", "--cache-ram", "512"]
EXE = "llama-server.exe" if os.name == "nt" else "llama-server"


def command_line(root: Path = ROOT, port: int = PORT, cpu: bool = False) -> list[str]:
    server, options = None, []
    if not cpu and shutil.which("nvidia-smi"):
        server = _find(root / "llm" / "llama.cpp-cuda")
        if server:
            options = GPU_OPTIONS
    server = server or _find(root / "llm" / "llama.cpp") or shutil.which(EXE)
    model = root / "llm" / "model.gguf"
    if not server or not model.is_file():
        raise ValueError(f"{EXE if not server else model} not found; run scripts/setup.py first")
    return [str(server), "-m", str(model), "--host", "127.0.0.1", "--port", str(port),
            "-c", str(CONTEXT), *options]


def _find(folder: Path) -> Path | None:
    return next(iter(sorted(folder.rglob(EXE))), None)


def health(port: int = PORT) -> str:
    """"ok" | "loading" | "other" (something else holds the port) | "free"."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=2):
            pass
    except OSError:
        return "free"
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        with opener.open(f"http://127.0.0.1:{port}/health", timeout=10) as response:
            return "ok" if json.loads(response.read()).get("status") == "ok" else "other"
    except urllib.error.HTTPError as error:
        return "loading" if error.code == 503 else "other"
    except (OSError, ValueError, AttributeError):
        return "other"


def start(root: Path = ROOT, port: int = PORT, cpu: bool = False, foreground: bool = False,
          dry_run: bool = False, wait_s: float = 300.0, command: list[str] | None = None) -> int:
    state, running = health(port), _own(root)
    if dry_run:
        print(f"port {port}: {state}; would run: "
              f"{subprocess.list2cmdline(command or command_line(root, port, cpu))}")
        return 0
    if state in ("ok", "loading"):
        print(f"a model server is already on port {port} ({state}); no second one is started")
        return 0
    if state == "other":
        raise ValueError(f"port {port} is used by another program; choose one with --port "
                         "and set [llm] url to match")
    if running:
        print(f"the server started before (process {running['pid']}, port {running['port']}) "
              "still runs; stop it first: llm stop")
        return 1
    command = command or command_line(root, port, cpu)
    print(f"model server: {command[0]}", flush=True)
    if foreground:
        return subprocess.call(command)
    log = root / "llm" / "server.log"
    log.parent.mkdir(exist_ok=True)
    flags = ({"creationflags": subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP}
             if os.name == "nt" else {"start_new_session": True})
    with log.open("wb") as out:
        process = subprocess.Popen(command, stdin=subprocess.DEVNULL, stdout=out,
                                   stderr=subprocess.STDOUT, **flags)
    _state_file(root).write_text(json.dumps(
        {"pid": process.pid, "port": port, "program": Path(command[0]).name}), encoding="utf-8")
    end = time.monotonic() + wait_s
    while time.monotonic() < end:
        if process.poll() is not None:
            _state_file(root).unlink(missing_ok=True)
            tail = log.read_text(encoding="utf-8", errors="replace").splitlines()[-10:]
            raise ValueError("\n".join([f"the server ended; last lines of {log}:", *tail]))
        if health(port) == "ok":
            print(f"ready on http://127.0.0.1:{port} (log: {log}); stop it with: llm stop")
            return 0
        time.sleep(0.5)
    print(f"still loading after {wait_s:g} s; see {log}, then: llm status")
    return 1


def stop(root: Path = ROOT, port: int = PORT) -> int:
    own = _own(root)
    if own:
        os.kill(own["pid"], signal.SIGTERM)
        end = time.monotonic() + 30
        while _own(root) and time.monotonic() < end:
            time.sleep(0.2)
        if _own(root):
            raise ValueError(f"process {own['pid']} did not end")
        print(f"stopped the model server (process {own['pid']}, port {own['port']})")
        return 0
    if health(port) == "free":
        print("no model server runs")
        return 0
    print(f"the server on port {port} was not started by 'llm start'; it is left running "
          "(stop it in its window or in Task Manager)")
    return 1


def status(root: Path = ROOT, port: int | None = None) -> int:
    """Exit code 0 when the server answers."""
    own = _own(root)
    port = port or (own["port"] if own else PORT)
    state = health(port)
    text = {"ok": "running", "loading": "loading the model", "free": "not running",
            "other": "port used by another program"}[state]
    by = f", started here, process {own['pid']}" if own and own["port"] == port else ""
    print(f"http://127.0.0.1:{port}: {text}{by}")
    return 0 if state == "ok" else 1


def _state_file(root: Path) -> Path:
    return root / "llm" / "server.json"


def _own(root: Path) -> dict | None:
    """The noted server, if its process still runs the same program; a stale note is removed."""
    path = _state_file(root)
    try:
        note = json.loads(path.read_text(encoding="utf-8"))
        pid, program = int(note["pid"]), note["program"]
        int(note["port"])
    except (OSError, ValueError, KeyError, TypeError):
        return None
    found = _program_of(pid)
    if not found or not program.lower().startswith(found.lower()):
        path.unlink(missing_ok=True)
        return None
    return note


def _program_of(pid: int) -> str:
    """The program name of a running process, "" if there is none (Linux cuts it at 15 letters)."""
    if os.name == "nt":
        listed = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/FO", "CSV", "/NH"],
                                capture_output=True, text=True, errors="replace").stdout
        rows = [row for row in csv.reader(listed.splitlines()) if len(row) > 1]
        return rows[0][0] if rows and rows[0][1] == str(pid) else ""
    try:
        status = Path(f"/proc/{pid}/stat").read_text()
    except OSError:
        return ""
    return "" if status.rsplit(")", 1)[1].split()[0] == "Z" else status[status.index("(") + 1:status.rindex(")")]
