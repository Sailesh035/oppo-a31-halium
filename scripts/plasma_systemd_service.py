#!/usr/bin/env python3
"""Generate a systemd unit for Plasma Mobile on the Oppo A31 (Halium/Droidian).

Run on the phone (or inject into rootfs) to create /etc/systemd/system/plasma-mobile.service.
"""
import phone_cmd

script = r"""
cat > /etc/systemd/system/plasma-mobile.service <<'EOF'
[Unit]
Description=Plasma Mobile Shell on Oppo A31 (Halium)
Documentation=https://community.kde.org/Plasma/Mobile
After=systemd-logind.service lxc@android.service
Wants=lxc@android.service

[Service]
Type=simple
User=droidian
Group=droidian
Environment=XDG_RUNTIME_DIR=/run/user/32011
Environment=XDG_SESSION_TYPE=wayland
Environment=QT_QPA_PLATFORM=wayland
Environment=QT_WAYLAND_DISABLE_WINDOWDECORATION=1
Environment=EGL_PLATFORM=hwcomposer
Environment=GBM_BACKEND=hybris-drm
Environment=LIBHYBRIS_HWCOMPOSER=1
Environment=WLR_HWC_SKIP_VERSION_CHECK=1
Environment=LIBSEAT_BACKEND=noop
Environment=KWIN_DRM_NO_LIBINPUT=1
ExecStartPre=/bin/sh -c 'echo 1600 > /sys/class/leds/lcd-backlight/brightness || true'
ExecStart=/usr/bin/dbus-run-session -- /usr/bin/kwin_wayland --drm --nosplash -E "bash -lc 'exec /usr/bin/plasma-shell --platform wayland'"
Restart=on-failure
RestartSec=3

[Install]
WantedBy=graphical-session.target
EOF

systemctl daemon-reload
echo "plasma-mobile.service installed. Enable with: systemctl enable plasma-mobile.service"
echo "Start with: systemctl start plasma-mobile.service"
"""

print(phone_cmd.run(script, timeout=10.0))
