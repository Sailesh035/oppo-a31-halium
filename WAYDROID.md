# Waydroid on Oppo A31 (CPH2015 / MT6765, Droidian 101 / Halium 9)

Verified setup for running **Waydroid** (LineageOS 20 / Android 13, `HALIUM_9` mode) with **PowerVR Rogue GE8320 hardware acceleration** and **Google Play Store (GAPPS)** on the Oppo A31 (`kernel-4.9`, [`v7` boot image](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v0.2.0-alpha.1)).

> Automated script: run [`scripts/setup_waydroid_oppo.sh`](scripts/setup_waydroid_oppo.sh) as root on the phone after installing Waydroid packages and running `waydroid init`.

## 1. Boot Image (`v7` Static Binder Nodes)

No `binderfs` backport or kernel rebuild is required. `kernel-4.9/drivers/android/binder.c` supports static extra binder nodes via `binder.devices=...`.

- `scripts/pack_waydroid_v7.py` packs `out/halium-boot-droidian-btwifi-v7.img` with:
  - Verified `v5` kernel (`out/Image.gz-dtb-btwifi`, MDP/CMDQ camera ioctl fix) + 4 MTK connectivity modules
  - Kernel cmdline addition:
    ```text
    binder.devices=binder,hwbinder,vndbinder,anbox-binder,anbox-hwbinder,anbox-vndbinder
    ```
- `scripts/make_droidian_boot.sh` sets `0666` permissions on `anbox-binder`, `anbox-hwbinder`, and `anbox-vndbinder` in `99-oppo-halium.rules`, `mount-android`, and `oppo-entry.sh`.

## 2. Packages & Networking

Install on Droidian (with `packagekit` stopped if it holds the `dpkg` lock):

```bash
apt install waydroid waydroid-system waydroid-vendor-28 waydroid-sensors python3-gbinder
```

Kernel `4.9` lacks `CONFIG_NETFILTER_XT_TARGET_CHECKSUM`. In `/usr/lib/waydroid/data/scripts/waydroid-net.sh`, make both `-j CHECKSUM --checksum-fill` calls optional (`|| true`).

## 3. PowerVR Rogue GE8320 Hardware Acceleration Fixes

The host `/vendor/lib{,64}/egl/` directories contain non-stock symlinks (`libEGL.so`, `libGLESv1_CM.so`, `libGLESv2.so` pointing to `*_mtk.so`). Inside Waydroid, those symlinks shadow Android 13's `LIBEGL` / `LIBGLESV2` libraries and break `hwcomposer.waydroid.so` (`verneed[3]`). Additionally, `waydroid-vendor-28` does not ship `gralloc.mt6765.so`, and Codec2 (`ccodec`) triggers a `SIGBUS` crash inside `system_server` (`NDK MediaCodec_`).

Keep the host `/vendor` untouched and apply these container-side fixes:

1. **Clean EGL directories**: Copy only the real `.so` files (exclude `libEGL.so`, `libGLESv1_CM.so`, `libGLESv2.so` symlinks) from `/vendor/lib{,64}/egl/` into `/var/lib/waydroid/egl{32,64}/`.
2. **Gralloc directory**: Copy `vendor.img`'s `lib{,64}/hw/` plus host `/vendor/lib{,64}/hw/gralloc.mt6765.so` into `/var/lib/waydroid/hw{32,64}/`.
3. **Bind-mounts in `/usr/lib/waydroid/tools/helpers/images.py`**: Bind `/var/lib/waydroid/egl{32,64}` to `rootfs/vendor/lib{,64}/egl` and `/var/lib/waydroid/hw{32,64}` to `rootfs/vendor/lib{,64}/hw`.
4. **Shadow `vendor_extra` EGL** (in `/var/lib/waydroid/lxc/waydroid/config_nodes` and `/usr/lib/waydroid/tools/helpers/lxc.py`), because `/linkerconfig/ld.config.txt` searches `/vendor_extra/${LIB}/egl` before linking system `libEGL.so`:
   ```text
   lxc.mount.entry = /var/lib/waydroid/egl32 vendor_extra/lib/egl none bind,optional 0 0
   lxc.mount.entry = /var/lib/waydroid/egl64 vendor_extra/lib64/egl none bind,optional 0 0
   ```
5. **Properties in `/var/lib/waydroid/waydroid_base.prop`**:
   ```ini
   ro.hardware.gralloc=mt6765
   ro.hardware.egl=mtk
   debug.stagefright.ccodec=0
   ```

Verified in `logcat`:
- `RenderEngine: vendor: Imagination Technologies`
- `RenderEngine: renderer: PowerVR Rogue GE8320`
- `RenderEngine: version: OpenGL ES 3.2 build 1.10@5130912`
- `sys.boot_completed=1`, `surfaceflinger` / `vendor.hwcomposer-2-1` / `zygote` running, `eth0` `192.168.240.112` with internet & DNS working.

*(Note: `mount_overlays` automatically disables itself on kernel `4.9` because `overlayfs` cannot stack on top of the persistent `userdata` `overlayfs`.)*

## 4. Google Play Store (GAPPS)

Verified with `lineage-20.0-20260927-GAPPS-waydroid_arm64-system.zip` (SHA-256 `a892171f65209078d44f4b85151143665d89ffecf0e6e1c189908937fca155e8`).

1. Extract `system.img` into `/var/lib/waydroid/images/system.img`.
2. Symlink `/var/lib/waydroid/images/vendor.img -> /usr/share/waydroid-extra/images/vendor.img` (leaves the `apt`-managed VANILLA image untouched as fallback).
3. Set `images_path = /var/lib/waydroid/images` in `/var/lib/waydroid/waydroid.cfg`.
4. Wipe `/home/droidian/.local/share/waydroid/data/*` on the initial VANILLA -> GAPPS switch, then start Waydroid.
5. Read the GSF Android ID from `/home/droidian/.local/share/waydroid/data/data/com.google.android.gsf/databases/gservices.db` (`SELECT value FROM main WHERE name='android_id';`) and register it once at `https://www.google.com/android/uncertified/` to enable Play Store sign-in.

## 5. Phosh Shortcut

- `/usr/local/bin/waydroid-ui`: starts the Waydroid session if stopped, then executes `waydroid show-full-ui`.
- `~/.local/share/applications/Waydroid.desktop`: uses `Exec=/usr/local/bin/waydroid-ui`, `Icon=/usr/share/icons/hicolor/512x512/apps/waydroid.png`, `Categories=Utility;System;`.
- Pin `Waydroid.desktop` in `sm.puri.phosh favorites` (within the first 4 slots on the 720px portrait dock) and restart `phosh.service` if Waydroid was installed after login.

## 6. Known Limitations

- **Waydroid Camera & Play Store Sign-In**: Waydroid's `cameraserver` sees all 5 host cameras (`0`–`4`) via `/dev/host_hwbinder`, but 1 of the 5 lacks `android.lens.facing` metadata. WebView `111.0.5563.116` crashes on that `null` value in `VideoCaptureFactory.getDeviceName()` during Google Play Store Sign-In (`MinuteMaidActivity`). `scripts/setup_waydroid_oppo.sh` installs `oppo-waydroid-playstore-fix.service` to stop Waydroid's `cameraserver` and revoke `CAMERA` from `com.google.android.gms` / `com.android.vending` (keeping host `droidian-camera` working). Update Android System WebView once signed in if you want to re-enable `cameraserver`.
- **Master setup & optimization**: run `sudo sh scripts/setup_all_oppo.sh` to apply `scripts/optimize_oppo.sh` (2 GiB `lz4` zram, VM/TCP sysctls, `deadline` eMMC I/O, journald cap, disabled dead services, `0.5x` Waydroid animations) + `scripts/setup_waydroid_oppo.sh` in one shot.
- **Power Key (`oppo-powerkey.py`)**: Updated in `scripts/make_droidian_boot.sh` to read live backlight brightness, absorb `<20ms` bounce and `<0.55s` double-taps, serialize `org.gnome.ScreenSaver.SetActive`, and use shorter non-cumulative wake/off guards.
