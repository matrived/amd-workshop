"""Helpers that start, wait for and stop the vLLM-Omni servers of the tutorial notebook.

ensure_server(command, url, log_path)  start a server in the background unless url already answers,
                                        wait until it answers, and return its process
stop_server(server)                     stop a server started by ensure_server, and everything it started
server_is_up(url)                       True if url answers
log_tail(path)                          the last few lines of a log, for the live status while a server loads
"""
import os
import re
import signal
import subprocess
import time
import urllib.request
from IPython.display import Pretty, display


def server_is_up(url, headers=None):
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers=headers or {}),
                                    timeout=5):
            return True
    except Exception:
        return False


def log_tail(path, lines=3, width=160):
    """The last few lines of a log, without colour codes or progress-bar redraws."""
    try:
        with open(path, "rb") as f:
            f.seek(max(0, os.path.getsize(path) - 16384))
            text = f.read().decode(errors="replace")
    except OSError:
        return []
    clean = [re.sub(r"\x1b\[[0-9;]*m", "", line.split("\r")[-1]).strip() for line in text.splitlines()]
    return [line[:width] for line in clean if line][-lines:]


def ensure_server(command, url, log_path, timeout=1200, headers=None):
    """Start `command` in the background (its output goes to log_path) unless
    url already answers, then wait until it does. Returns the server process,
    or None if a server was already running. Raises, with the end of the log,
    if the server exits or is not ready within timeout seconds."""
    if server_is_up(url, headers):
        print(f"Already running: {url}")
        return None
    log = open(log_path, "w")
    server = subprocess.Popen(command, shell=True, stdout=log, stderr=subprocess.STDOUT,
                              start_new_session=True)
    status = display(Pretty(f"Starting: {url}"), display_id=True)   # updated in place while the server loads
    start = time.time()
    while time.time() < start + timeout and server.poll() is None:
        if server_is_up(url, headers):
            status.update(Pretty(f"Ready after {int(time.time() - start)}s: {url}"))
            return server
        status.update(Pretty(f"Loading for {int(time.time() - start)}s. Latest lines of {log_path}:\n"
                             + "\n".join("  " + line for line in log_tail(log_path))))
        time.sleep(3)
    tail = "".join(open(log_path).readlines()[-40:])
    state = f"exited with code {server.returncode}" if server.poll() is not None else "timed out"
    raise RuntimeError(f"Server {state} before {url} answered. Last log lines:\n{tail}")


def stop_server(server):
    """Stop a server started by ensure_server, and everything it started."""
    if server is not None and server.poll() is None:
        os.killpg(server.pid, signal.SIGTERM)
        try:
            server.wait(timeout=60)
        except subprocess.TimeoutExpired:
            pass
        time.sleep(15)                              # vLLM-Omni's worker processes can outlive the main one:
        try:                                        # give them time to exit, then stop any still running
            os.killpg(server.pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
