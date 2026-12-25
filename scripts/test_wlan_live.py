#!/usr/bin/env python3
"""Stream /dev/kmsg over a dedicated TCP socket while running a single remote command."""

from __future__ import annotations

import socket
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402


def kmsg_stream(port: int, stop_evt: threading.Event, out_path: Path) -> None:
    try:
        with socket.create_connection(("192.168.2.15", port), timeout=5.0) as sock:
            sock.settimeout(0.5)
            with out_path.open("wb") as f:
                while not stop_evt.is_set():
                    try:
                        data = sock.recv(4096)
                        if not data:
                            break
                        f.write(data)
                        f.flush()
                        text = data.decode("utf-8", errors="replace")
                        for line in text.splitlines(True):
                            if any(k in line for k in ("battery_thread", "mt635x-auxadc", "fuelgauged", "GM3log", "SUBSYSTEM=platform", "DEVICE=+platform:mt-pmic", "dlpt_notify_thr", "OPPO_CHG", "bq2560x", "tbatt_pwroff", "mcdi cpu", "Power/swap")):
                                continue
                            sys.stdout.write(line)
                        sys.stdout.flush()
                    except socket.timeout:
                        continue
    except Exception as e:
        print(f"\n[STREAM ENDED: {e}]", flush=True)


def main() -> int:
    cmd = " ".join(sys.argv[1:])
    if not cmd:
        print("Usage: test_wlan_live.py <shell command>")
        return 2
    port = 9877
    out_path = Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium\out\wlan_kmsg_stream.log")
    # Start a Python server streaming /dev/kmsg (tail from end via SEEK_END)
    srv = (
        "pkill -f 9877 2>/dev/null; "
        f"nohup python3 -c \"import socket,os; s=socket.socket(); "
        f"s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); "
        f"s.bind(('0.0.0.0',{port})); s.listen(1); c,_=s.accept(); "
        f"fd=os.open('/dev/kmsg', os.O_RDONLY); os.lseek(fd, 0, os.SEEK_END); "
        f"[c.sendall(os.read(fd, 4096)) for _ in iter(int, 1)]\" >/dev/null 2>&1 &"
    )
    phone_cmd.run(srv, timeout=3.0)
    time.sleep(0.5)
    stop_evt = threading.Event()
    t = threading.Thread(target=kmsg_stream, args=(port, stop_evt, out_path), daemon=True)
    t.start()
    time.sleep(0.4)
    print(f"=== RUNNING: {cmd} ===", flush=True)
    try:
        res = phone_cmd.run(cmd, timeout=20.0)
        print(f"\n=== CMD OUTPUT ===\n{res}", flush=True)
    except Exception as e:
        print(f"\n=== CMD EXC: {e} ===", flush=True)
    time.sleep(2.0)
    stop_evt.set()
    t.join(timeout=2.0)
    phone_cmd.run("pkill -f 9877 2>/dev/null || true", timeout=2.0)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
