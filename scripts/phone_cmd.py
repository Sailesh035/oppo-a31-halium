#!/usr/bin/env python3
"""Run shell commands over USB RNDIS telnet (192.168.2.15:23) on the Oppo A31."""

from __future__ import annotations

import socket
import sys
import time


def run(cmd: str, host: str = "192.168.2.15", port: int = 23, timeout: float = 4.0) -> str:
    with socket.create_connection((host, port), timeout=5.0) as sock:
        time.sleep(0.4)
        sock.sendall((cmd.rstrip() + "\necho __DONE__\n").encode("utf-8"))
        sock.settimeout(timeout)
        chunks: list[bytes] = []
        while True:
            try:
                data = sock.recv(4096)
                if not data:
                    break
                chunks.append(data)
                joined = b"".join(chunks)
                if joined.count(b"__DONE__") >= 2:
                    break
            except socket.timeout:
                break
    return b"".join(chunks).decode("utf-8", errors="replace")


def main() -> int:
    cmd = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "uname -a; cat /proc/cmdline; dmesg | tail -n 50"
    print(run(cmd))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
