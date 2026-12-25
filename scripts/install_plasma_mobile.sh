#!/usr/bin/env bash
# Install Plasma Mobile packages onto the mounted Droidian rootfs.
# Usage: sudo bash install_plasma_mobile.sh /path/to/droidian/rootfs
# Run this inside your WSL2/Debian build env with the rootfs bind-mounted, or
# directly on the phone if you have apt/network there.
set -euo pipefail

ROOTFS="${1:-}"
if [ -z "$ROOTFS" ]; then
  echo "Usage: $0 <path-to-droidian-rootfs>"
  exit 1
fi

CHROOT="chroot $ROOTFS"

echo "==> Updating package lists"
$CHROOT apt-get update

echo "==> Installing Plasma Mobile core packages"
$CHROOT apt-get install -y \
  plasma-mobile \
  plasma-phone-components \
  kwin-wayland \
  plasma-workspace \
  plasma-integration \
  qtwayland5 \
  squeekboard \
  plasma-nm \
  ofono \
  ofono-tools \
  modemmanager

echo "==> Installing Oppo A31 tweaks (backlight, input, hwcomposer)"
mkdir -p "$ROOTFS/etc/plasma"
cat > "$ROOTFS/etc/plasma/kwinrc" <<'EOF'
[Compositing]
Backend=OpenGL
OpenGLUnsafeHooks=true
OpenGLIsES=true
GLPlatform=wayland
Enabled=true

[Windows]
BorderlessMaximized=true

[Wayland]
TouchDevice=/dev/input/event*
EOF

cat > "$ROOTFS/etc/environment.d/oppo-a31-plasma.conf" <<'EOF'
QT_QPA_PLATFORM=wayland
QT_WAYLAND_DISABLE_WINDOWDECORATION=1
EGL_PLATFORM=hwcomposer
GBM_BACKEND=hybris-drm
LIBHYBRIS_HWCOMPOSER=1
WLR_HWC_SKIP_VERSION_CHECK=1
XDG_SESSION_TYPE=wayland
LIBSEAT_BACKEND=noop
EOF

echo "==> Done. Now launch with: python3 scripts/launch_plasma.py"
