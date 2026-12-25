#!/usr/bin/env python3
"""Install the backlight + USB RNDIS telnet debug service onto the mounted Droidian rootfs."""

from __future__ import annotations

import phone_cmd

SCRIPT_LINES = [
    "#!/bin/sh",
    "echo 1200 > /sys/class/leds/lcd-backlight/brightness 2>/dev/null || true",
    "mount -t securityfs securityfs /sys/kernel/security 2>/dev/null || true",
    "for cand in rndis0 usb0; do",
    "  if /usr/local/sbin/bb ifconfig $cand 192.168.2.15 netmask 255.255.255.0 up 2>/dev/null; then",
    "    echo start 192.168.2.20 > /tmp/udhcpd.conf",
    "    echo end 192.168.2.90 >> /tmp/udhcpd.conf",
    "    echo lease_file /tmp/udhcpd.leases >> /tmp/udhcpd.conf",
    "    echo interface $cand >> /tmp/udhcpd.conf",
    "    echo option subnet 255.255.255.0 >> /tmp/udhcpd.conf",
    "    /usr/local/sbin/bb udhcpd /tmp/udhcpd.conf 2>/dev/null &",
    "    break",
    "  fi",
    "done",
    "/usr/local/sbin/bb telnetd -p 23 -l /bin/bash 2>/dev/null &",
    "exit 0",
]

SVC_LINES = [
    "[Unit]",
    "Description=Oppo A31 early backlight and USB RNDIS debug shell",
    "After=local-fs.target",
    "DefaultDependencies=no",
    "",
    "[Service]",
    "Type=oneshot",
    "RemainAfterExit=yes",
    "ExecStart=/usr/local/sbin/oppo-a31-debug.sh",
    "",
    "[Install]",
    "WantedBy=multi-user.target",
]


def main() -> int:
    cmds = [
        "mkdir -p /sysroot/usr/local/sbin /sysroot/etc/systemd/system/multi-user.target.wants",
        "cp /bin/busybox /sysroot/usr/local/sbin/bb && chmod 755 /sysroot/usr/local/sbin/bb",
        "> /sysroot/usr/local/sbin/oppo-a31-debug.sh",
    ]
    for line in SCRIPT_LINES:
        esc = line.replace("'", "'\"'\"'")
        cmds.append(f"printf '%s\\n' '{esc}' >> /sysroot/usr/local/sbin/oppo-a31-debug.sh")
    cmds.append("chmod 755 /sysroot/usr/local/sbin/oppo-a31-debug.sh")

    cmds.append("> /sysroot/etc/systemd/system/oppo-a31-debug.service")
    for line in SVC_LINES:
        esc = line.replace("'", "'\"'\"'")
        cmds.append(f"printf '%s\\n' '{esc}' >> /sysroot/etc/systemd/system/oppo-a31-debug.service")
    cmds.append(
        "ln -sf /etc/systemd/system/oppo-a31-debug.service "
        "/sysroot/etc/systemd/system/multi-user.target.wants/oppo-a31-debug.service"
    )
    cmds.append("sync")
    cmds.append("echo ===SH===; cat /sysroot/usr/local/sbin/oppo-a31-debug.sh")
    cmds.append("echo ===SVC===; cat /sysroot/etc/systemd/system/oppo-a31-debug.service")
    print(phone_cmd.run("\n".join(cmds), timeout=5.0))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
