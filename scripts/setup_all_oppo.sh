#!/bin/sh
# Master all-in-one post-boot setup for Oppo A31 (CPH2015 / MT6765, Droidian 101 v7).
# Runs system optimizations, installs/configures Waydroid (PowerVR + Play Store WebView fix),
# pins the Waydroid shortcut in Phosh, and restarts services cleanly.
set -eu

DIR="$(cd "$(dirname "$0")" && pwd)"

if [ "$(id -u)" -ne 0 ]; then
    echo "Run as root: sudo sh $0" >&2
    exit 1
fi

echo "=========================================="
echo " Oppo A31 Droidian 101 - All-in-One Setup"
echo "=========================================="

if [ -f "$DIR/optimize_oppo.sh" ]; then
    sh "$DIR/optimize_oppo.sh"
fi

# Install Waydroid packages only if missing (requires internet)
if ! command -v waydroid >/dev/null 2>&1; then
    echo "Installing Waydroid packages..."
    systemctl stop packagekit.service 2>/dev/null || true
    dpkg --configure -a 2>/dev/null || true
    apt-get update
    apt-get install -y waydroid waydroid-system waydroid-vendor-28 waydroid-sensors python3-gbinder
fi

if [ ! -f /var/lib/waydroid/waydroid.cfg ]; then
    echo "Initializing Waydroid..."
    waydroid init -f || true
fi

if [ -f "$DIR/setup_waydroid_oppo.sh" ]; then
    sh "$DIR/setup_waydroid_oppo.sh"
fi

# Pin Waydroid.desktop in slot 4 of Phosh favorites dock (if user session bus is up)
if [ -S /run/user/32011/bus ]; then
    su -s /bin/sh droidian -c "XDG_RUNTIME_DIR=/run/user/32011 DBUS_SESSION_BUS_ADDRESS=unix:path=/run/user/32011/bus gsettings set sm.puri.phosh favorites \"['org.gnome.Calls.desktop', 'sm.puri.Chatty.desktop', 'firefox.desktop', 'Waydroid.desktop', 'org.gnome.Settings.desktop']\"" 2>/dev/null || true
fi

systemctl restart waydroid-container.service 2>/dev/null || true

echo "=========================================="
echo " Done!"
echo " - Reboot or restart phosh.service to refresh the dock."
echo " - Tap Waydroid in the dock to launch Android 13."
echo " - Play Store: register your GSF Android ID at"
echo "   https://www.google.com/android/uncertified/"
echo "=========================================="
