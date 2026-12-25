#!/usr/bin/env python3
"""Back up Phosh/Phoc UI data from the Oppo A31 (Halium/Droidian) to the PC.

Connects to the phone over USB RNDIS telnet (192.168.2.15:23) via
scripts/phone_cmd.py and pulls a timestamped snapshot of the Phosh
configuration into backup/phosh-YYYYMMDD-HHMMSS/ (repo root):

* dconf settings for /apps/phosh and /org/gnome/desktop/interface (as user droidian)
* binary dconf user database (~droidian/.config/dconf/user)
* /etc/phosh/phosh.ini and /usr/share/phosh/phoc.ini
* phosh systemd drop-ins (/etc/systemd/system/phosh.service.d,
  /usr/lib/systemd/system/phosh.service.d)
* /var/lib/droidian/phosh-notch (display-panel resource overrides)
* squeekboard configs (system + droidian user)
* /tmp/phosh-live.log (last Phosh session log)
* installed phosh/phoc/squeekboard package versions and service status

Every pull is optional: a missing or unreadable path is skipped with a
warning, so a partial backup still succeeds.

Run from your PC: python3 scripts/backup_phosh.py
"""

from __future__ import annotations

import base64
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import phone_cmd  # noqa: E402

PHONE_HOST = "192.168.2.15"
PHONE_PORT = 23
START = "__PHOSH_BACKUP_START__"
END = "__PHOSH_BACKUP_END__"

REPO_ROOT = Path(__file__).resolve().parent.parent
BACKUP_ROOT = REPO_ROOT / "backup"


def phone_block(cmd: str, timeout: float = 60.0) -> str:
    """Run a command block on the phone and return just its command output.

    Telnet echoes every character we type, and this phone's tty even doubles
    characters sometimes, so the echo cannot be reliably subtracted from the
    output. Instead we disable local echo with `stty -echo` for the duration
    of the connection (each phone_cmd.run opens a fresh connection), so the
    captured output contains only what the commands actually printed.
    Output is bracketed with unique sentinels for clean extraction.
    """
    block = (
        "stty -echo 2>/dev/null; "
        f"echo {START}\n{cmd}\necho {END}\necho __DONE__\n"
    )
    # The extra `echo __DONE__` above, plus the one phone_cmd appends, gives
    # phone_cmd its two __DONE__ markers so it returns promptly instead of
    # waiting for the socket timeout.
    raw = phone_cmd.run(block, host=PHONE_HOST, port=PHONE_PORT, timeout=timeout).replace("\r", "")
    start = raw.rfind(START)
    end = raw.rfind(END)
    if start == -1 or end == -1 or start > end:
        raise RuntimeError(f"backup sentinels missing in phone output (cmd head: {cmd[:60]!r})")
    slice_text = raw[start + len(START):end]
    # Strip CSI escapes (\x1b[?2004h/l bracketed-paste mode, etc.), drop shell
    # prompt lines (`root@droidian:/# `) that leak between commands, and drop
    # any line that is an echo of something we sent. Then trim blank lines.
    ansi_re = re.compile(r"\x1b\[[0-9;?]*[a-zA-Z]")
    prompt_re = re.compile(r"^root@droidian:/#\s*$")
    block_lines = {ansi_re.sub("", ln) for ln in block.splitlines()}

    out_lines = []
    for ln in slice_text.splitlines():
        ln = ansi_re.sub("", ln)
        if prompt_re.match(ln) or ln in block_lines:
            continue
        out_lines.append(ln)
    while out_lines and not out_lines[0]:
        out_lines.pop(0)
    while out_lines and not out_lines[-1]:
        out_lines.pop()
    return "\n".join(out_lines)


def capture_text(name: str, cmd: str, out_dir: Path) -> tuple[bool, str]:
    """Run a command on the phone and save its stdout as a text file."""
    try:
        out = phone_block(cmd)
    except Exception as exc:  # phone unreachable is handled by the caller
        return False, f"ERROR: {exc}"
    lines = out.splitlines()
    # The command appends its own "echo; echo EXIT:$?"; drop that trailer.
    while lines and lines[-1].startswith("EXIT:"):
        lines.pop()
    while lines and not lines[-1]:
        lines.pop()
    out = "\n".join(lines)
    (out_dir / name).write_text(out, encoding="utf-8", errors="replace")
    return True, f"{len(out)} bytes"


def pull_path(name: str, phone_path: str, out_dir: Path, as_tar: bool = False) -> tuple[bool, str]:
    """Copy a file or directory tree from the phone (base64 over telnet).

    The EXIT code is always echoed on its own line last, so parsing does not
    depend on whether the previous command's output ends with a newline.
    """
    if as_tar:
        parent = os.path.dirname(phone_path.rstrip("/")) or "/"
        leaf = os.path.basename(phone_path.rstrip("/"))
        cmd = (
            f"rm -f /tmp/phosh-bak.tar.gz /tmp/phosh-bak.ok; "
            f"tar czf /tmp/phosh-bak.tar.gz -C {parent!r} {leaf!r} 2>/dev/null && touch /tmp/phosh-bak.ok; "
            f"code=$?; "
            f"if [ -f /tmp/phosh-bak.ok ]; then base64 -w0 /tmp/phosh-bak.tar.gz; fi; "
            f"echo; echo EXIT:$code; "
            f"rm -f /tmp/phosh-bak.tar.gz /tmp/phosh-bak.ok"
        )

        def valid(data: bytes) -> bool:
            return data.startswith(b"\x1f\x8b")
    else:
        cmd = f"base64 -w0 {phone_path!r} 2>/dev/null; code=$?; echo; echo EXIT:$code"

        def valid(data: bytes) -> bool:
            return True

    try:
        out = phone_block(cmd)
    except Exception as exc:
        return False, f"ERROR: {exc}"

    lines = out.splitlines()
    if not lines or not lines[-1].startswith("EXIT:"):
        return False, "unexpected phone output"
    code = lines[-1].split(":", 1)[1].strip()
    if code != "0":
        return False, f"phone command exited {code}"
    payload = "".join("".join(lines[:-1]).split())
    if not payload:
        return False, "empty (file missing or unreadable on phone)"
    try:
        data = base64.b64decode(payload, validate=True)
    except Exception as exc:
        return False, f"base64 decode failed: {exc}"
    if not valid(data):
        return False, "downloaded archive is not valid gzip data"
    (out_dir / name).write_bytes(data)
    return True, f"{len(data)} bytes"


def main() -> int:
    stamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    out_dir = BACKUP_ROOT / f"phosh-{stamp}"
    out_dir.mkdir(parents=True, exist_ok=True)

    # Fail fast with a clear message if the phone is not reachable.
    try:
        phone_block("echo backup-probe-ok", timeout=10.0)
    except Exception as exc:
        print(f"Cannot reach the phone at {PHONE_HOST}:{PHONE_PORT}: {exc}")
        print("Connect the Oppo A31 over USB RNDIS and try again.")
        return 1

    results: list[tuple[str, str, str, str]] = []  # item, phone side, status, detail

    def record(item: str, side: str, ok: bool, detail: str) -> None:
        results.append((item, side, "OK " if ok else "SKIP", detail))

    # ---- human-readable text captures ----
    record(
        "dconf-apps-phosh.txt",
        "dconf /apps/phosh (user droidian)",
        *capture_text(
            "dconf-apps-phosh.txt",
            "su -s /bin/sh droidian -c 'HOME=/home/droidian XDG_RUNTIME_DIR=/run/user/32011 "
            "dconf dump /apps/phosh/ 2>&1; echo; echo EXIT:$?'",
            out_dir,
        ),
    )
    record(
        "dconf-desktop-interface.txt",
        "dconf /org/gnome/desktop/interface (user droidian)",
        *capture_text(
            "dconf-desktop-interface.txt",
            "su -s /bin/sh droidian -c 'HOME=/home/droidian XDG_RUNTIME_DIR=/run/user/32011 "
            "dconf dump /org/gnome/desktop/interface/ 2>&1; echo; echo EXIT:$?'",
            out_dir,
        ),
    )
    record(
        "phosh-packages.txt",
        "dpkg -l | grep phosh/phoc/squeekboard/droidian",
        *capture_text(
            "phosh-packages.txt",
            "dpkg -l 2>/dev/null | grep -iE 'phosh|phoc|squeekboard|droidian' || true; "
            "echo; echo EXIT:$?",
            out_dir,
        ),
    )
    record(
        "phosh-services.txt",
        "systemctl is-active/is-enabled phosh phoc squeekboard",
        *capture_text(
            "phosh-services.txt",
            "echo ACTIVE:; systemctl is-active phosh phoc squeekboard 2>&1 || true; "
            "echo ENABLED:; systemctl is-enabled phosh 2>&1 || true; "
            "echo; echo EXIT:$?",
            out_dir,
        ),
    )
    record(
        "ps-phosh.txt",
        "ps snapshot of phoc/phosh/squeekboard",
        *capture_text(
            "ps-phosh.txt",
            "ps -ef | grep -Ei 'phoc|phosh|squeekboard|gnome-session' | grep -v grep",
            out_dir,
        ),
    )

    # ---- binary file pulls ----
    for name, phone_path in [
        ("etc-phosh-phosh.ini", "/etc/phosh/phosh.ini"),
        ("usr-share-phosh-phoc.ini", "/usr/share/phosh/phoc.ini"),
        ("dconf-user-db", "/home/droidian/.config/dconf/user"),
        ("phosh-live.log", "/tmp/phosh-live.log"),
    ]:
        record(name, phone_path, *pull_path(name, phone_path, out_dir))

    # ---- directory trees (tar.gz) ----
    for name, phone_path in [
        ("etc-systemd-phosh-service.d.tar.gz", "/etc/systemd/system/phosh.service.d"),
        ("usr-lib-systemd-phosh-service.d.tar.gz", "/usr/lib/systemd/system/phosh.service.d"),
        ("usr-share-phosh-phones.tar.gz", "/usr/share/phosh/phones"),
        ("var-lib-droidian-phosh-notch.tar.gz", "/var/lib/droidian/phosh-notch"),
        ("etc-squeekboard.tar.gz", "/etc/squeekboard"),
        ("home-droidian-config-squeekboard.tar.gz", "/home/droidian/.config/squeekboard"),
    ]:
        record(name, phone_path, *pull_path(name, phone_path, out_dir, as_tar=True))

    # ---- manifest ----
    ok_count = sum(1 for _, _, status, _ in results if status == "OK ")
    manifest = ["Phosh backup — Oppo A31 (Halium/Droidian)",
                f"Phone: {PHONE_HOST}:{PHONE_PORT}",
                f"Created (UTC): {stamp}",
                f"Backup dir: {out_dir.relative_to(REPO_ROOT)}",
                f"Captured: {ok_count}/{len(results)} items",
                "",
                "Item                                        Phone side                                          Status  Detail",
                "-" * 116]
    for item, side, status, detail in results:
        manifest.append(f"{item:<44} {side:<46} {status} {detail}")
    manifest += [
        "",
        "Restore: copy the files back to the same paths on the phone, then restart Phosh "
        "(scripts/restore_phosh.py / restore_phosh_safe.py) or reboot.",
        "The dconf .txt files are human-readable settings; dconf-user-db is the binary database.",
        "Any item marked SKIP was missing or unreadable on the phone — normal on first boot.",
    ]
    (out_dir / "manifest.txt").write_text("\n".join(manifest) + "\n", encoding="utf-8")

    print(f"\nPhosh backup written to {out_dir}")
    for _, _, status, detail in results:
        print(f"  {status.strip()}: {detail}")
    if ok_count < len(results):
        print(f"\n{ok_count}/{len(results)} items captured; skipped items were missing on the phone.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
