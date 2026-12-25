import phone_cmd

script = r'''
echo "=== 1. WIFI ==="
ip link show
rfkill list 2>&1
ls -la /dev/wmtWifi /dev/stpwmt 2>&1
ps -ef | grep -iE "wmt|wlan|wpa_supplicant|NetworkManager|wifi" | grep -v grep | head -n 20
nmcli device status 2>&1
nmcli radio 2>&1
ls /lib/firmware/ | grep -iE "wifi|wlan|wmt|SOC|CONSYS|ROM_PATCH|mt6765|mt66" | head -n 30

echo "=== 2. BLUETOOTH ==="
systemctl --no-pager status bluebinder.service bluetooth.service 2>&1 | head -n 35
ls -la /dev/stpbt /dev/vhci 2>&1
ps -ef | grep -iE "bluetooth|bluebinder|bt_" | grep -v grep | head -n 15

echo "=== 3. CELLULAR / MODEM / OFONO ==="
ls -la /dev/ccci* /dev/ttyC* 2>&1 | head -n 25
ps -ef | grep -iE "rild|mtkfusionrild|ccci|ofono|ModemManager|radio" | grep -v grep | head -n 20
systemctl --no-pager is-active ofono.service ModemManager.service 2>&1
cat /usr/lib/halium-wrappers/ofono.conf /etc/ofono/binder.conf /etc/ofono/ril_subscription.conf 2>&1 | head -n 30
dbus-send --system --print-reply --dest=org.ofono / org.ofono.Manager.GetModems 2>&1 | head -n 25

echo "=== 4. AUDIO ==="
cat /proc/asound/cards 2>&1
ls -la /dev/snd/ 2>&1 | head -n 20
ps -ef | grep -iE "pulseaudio|pipewire|wireplumber|audiohal|mtkaudio" | grep -v grep | head -n 20
systemctl --no-pager --user -M droidian@ is-active pipewire.service pipewire-pulse.service wireplumber.service pulseaudio.service 2>&1
ls -la /etc/alsa/ /usr/share/alsa/ucm2/ 2>&1 | head -n 20

echo "=== 5. SCREEN OFF / POWER BUTTON ==="
ls -la /sys/class/leds/lcd-backlight/ /sys/power/state /sys/class/graphics/fb0/blank 2>&1
cat /sys/power/state 2>&1
ps -ef | grep -iE "logind|upower|gsd-power|phosh" | grep -v grep | head -n 15
'''

print(phone_cmd.run(script, timeout=22.0))
