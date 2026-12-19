#!/usr/bin/env python3
"""Run a Python command with outbound Python socket/DNS access blocked.

Loopback is allowed for local integration; Python-level audit hooks are not a
system firewall and cannot intercept native networking. Provider calls in tests
must still be explicitly mocked. An attempted call fails even if application
code catches the raised exception.
"""
import ipaddress
import runpy
import sys
from pathlib import Path

attempts = []


def _loopback(host):
    if host in (None, "", "localhost", b"localhost"):
        return True
    if isinstance(host, bytes):
        host = host.decode("ascii", errors="replace")
    try:
        return ipaddress.ip_address(host).is_loopback
    except (TypeError, ValueError):
        return False


def audit(event, args):
    if event == "socket.connect":
        address = args[1]
        if not isinstance(address, tuple):  # Unix-domain socket
            return
        host = address[0]
    elif event in ("socket.getaddrinfo", "socket.gethostbyname", "socket.gethostbyname_ex"):
        host = args[0]
    else:
        return
    if not _loopback(host):
        attempts.append(f"{event}: {host}")
        raise RuntimeError(f"Offline run blocked external network access: {host}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        raise SystemExit("Usage: python evidence/offline_run.py [-m module | script.py] [args...]")
    root = Path(__file__).resolve().parents[1]
    if Path.cwd().resolve() != root:
        raise SystemExit("Run from the AutoVal repository root")
    sys.path.insert(0, str(root))
    command = sys.argv[1:]
    sys.addaudithook(audit)
    try:
        if command[0] == "-m":
            sys.argv = command[1:]
            runpy.run_module(command[1], run_name="__main__", alter_sys=True)
        else:
            sys.argv = command
            runpy.run_path(command[0], run_name="__main__")
    finally:
        print(f"Offline network guard: {len(attempts)} external Python socket/DNS attempts", flush=True)
        if attempts:
            print("\n".join(attempts), file=sys.stderr)
            raise SystemExit(1)
