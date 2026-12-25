#!/usr/bin/env python3
"""Upload a local file to the Oppo A31 over USB RNDIS using a one-shot TCP listener."""

from __future__ import annotations

import socket
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402


def main() -> int:
    if len(sys.argv) != 3:
        print(f"Usage: {sys.argv[0]} <local_path> <remote_path>")
        return 2
    local = Path(sys.argv[1])
    remote = sys.argv[2]
    data = local.read_bytes()
    port = 9876
    receiver = (
        f"nohup python3 -c \"import socket; s=socket.socket(); "
        f"s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); "
        f"s.bind(('0.0.0.0',{port})); s.listen(1); c,_=s.accept(); "
        f"f=open('{remote}','wb'); "
        f"[(f.write(d)) for d in iter(lambda: c.recv(65536), b'')]; "
        f"f.close(); c.close(); s.close()\" >/dev/null 2>&1 &"
    )
    phone_cmd.run(receiver, timeout=3.0)
    time.sleep(0.5)
    with socket.create_connection(("192.168.2.15", port), timeout=10.0) as sock:
        sock.sendall(data)
    time.sleep(0.5)
    out = phone_cmd.run(f"ls -la {remote}; sha256sum {remote}", timeout=5.0)
    print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
