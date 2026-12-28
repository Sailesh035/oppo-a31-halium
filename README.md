# Oppo A31 (2020) — Halium 9.0 Port (Ubuntu Touch / Droidian)

**[Boot image guide](BOOT-GUIDE.md)** · [Download v1.1.0 (latest — Play Store fix + auto all-in-one ZIP)](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.1.0) · [v1.0.0](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.0.0) · [v5 recovery](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v0.1.0-alpha.1)

**[Droidian system guide](SYSTEM-GUIDE.md)** · [Download the system image and checksums](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/system-v0.1.0-alpha.1)

**[Waydroid + Play Store guide](WAYDROID.md)** · [All-in-one setup](scripts/setup_all_oppo.sh) · [Optimizations](#optimizations)

The **default Droidian password** for this build is `1234`. Change it after first login with `passwd`. Changing the password does not secure the unauthenticated Telnet shell.

Porting workspace for **Oppo A31 (2020)** (`CPH2015` / `CPH2073` / `CPH2081` / `CPH2029` / `CPH2031`, internal target `oppo6765_19581` / `OP4C7D`).

## Hardware status

The Oppo A31 test phone runs **Droidian 101** on **Linux 4.9.117 (ARM64)**. The table separates observations from one read-only USB check from earlier hands-on tests. Results may differ on a fresh installation.

### USB diagnostic results

| Feature | Observation |
| --- | --- |
| Wi-Fi | Connected |
| Display | Native 720 × 1600 at 59.97 Hz (60 Hz mode) |
| Graphics and touch | Phosh and Phoc were running. The touchscreen was detected. The maintainer reports working graphics and touch across the full screen. |
| Bluetooth | Bluetooth and BlueBinder services were running with the radio off. The maintainer previously confirmed Bluetooth worked. |
| Cellular and dual SIM | The modem was powered but offline. oFono reported no SIM and exposed only slot 1. The configuration had no second slot. Earlier 4G/LTE tests required [manual activation](#mobile-data). |
| Battery | Reported 100% and full |
| Audio | The system detected playback and capture devices. Speaker and microphone operation still need testing. |
| Flashlight | The device node was present. Light output was not tested. |
| Waydroid (Android 13 + Play Store) | Verified on `v7` boot image (`HALIUM_9`, static `anbox-*` binder nodes) with PowerVR Rogue GE8320 hardware acceleration (`OpenGL ES 3.2 build 1.10@5130912`), internet/DNS (`192.168.240.112`), and GAPPS (`com.android.vending`, `com.google.android.gms`, `com.google.android.gsf`). See [WAYDROID.md](WAYDROID.md). |

### Known issues and limitations

The service failures below describe this boot. Their causes and whether they persist across reboots are unknown.

| Feature | What to expect |
| --- | --- |
| Fingerprint | The fingerprint daemon (`droidian-fpd.service`) failed. |
| NFC | The NFC daemon (`nfcd.service`) failed. NFC hardware support is unconfirmed. |
| LXC networking | The network bridge setup service (`lxc-net.service`) failed. Container connectivity was not tested. |
| Power key | Updated `oppo-powerkey.py` (in [make_droidian_boot.sh](scripts/make_droidian_boot.sh)) to read live backlight brightness, absorb `<20 ms` bounce / `<0.55 s` double-taps, serialize `org.gnome.ScreenSaver.SetActive`, and shorten wake/off guards. |
| Waydroid camera / Play Store sign-in | Waydroid's `cameraserver` sees all 5 host cameras (`0`–`4`), but 1 lacks `android.lens.facing`, causing WebView `111` to crash on sign-in (`VideoCaptureFactory.getDeviceName()` `NullPointerException`). `oppo-waydroid-playstore-fix.service` keeps Waydroid's `cameraserver` stopped and denies `CAMERA` for `com.google.android.gms`/`com.android.vending` so Play Store sign-in works cleanly. Host `droidian-camera` is unaffected. |
| Camera service CPU use | With the camera app closed, `camerahalserver` used 74–78% of one CPU core. After a service restart, it measured 0% in two six-second samples. Long-term CPU use and the effect on scrolling remain unverified. |
| Automatic 4G/LTE connection | The quick settings toggle alone did not connect in earlier tests. See [manual Python activation](#mobile-data). |
| Auxiliary cameras | The active camera configuration excluded IDs 1, 2 and 3, matching the [boot script](scripts/make_droidian_boot.sh#L337-L345). |

**Still to test** — Voice calls, SMS, dual-SIM operation, front and rear camera capture, GPS, automatic rotation and suspend/resume.

**Security limitation** — The [Droidian v5 and v7 boot images](BOOT-GUIDE.md#1-choose-one-image) start an unauthenticated Telnet shell. Keep the test device isolated from shared networks.

### Device photos

| App grid | Quick settings |
| :---: | :---: |
| <img src="docs/photos/app-grid.jpg" width="320" alt="Oppo A31 displaying the mobile Linux app grid"> | <img src="docs/photos/quick-settings.jpg" width="320" alt="Oppo A31 quick settings with Wi-Fi connected and Bluetooth on"> |

### Mobile data

Earlier tests required **manual 4G/LTE activation with a Python script**. The [USB diagnostic check](#usb-diagnostic-results) found no SIM, so the connection could not be retested. Confirm that oFono detects the SIM before trying the example below.

For example, [activate_ril0.py](scripts/activate_ril0.py) sets the APN to `airtelgprs.com` and asks oFono to activate the first SIM’s existing data context (`/ril_0/context1`). Check your carrier’s APN before running it. The script does not force a particular network technology.

For this example, connect the phone to a trusted computer over an isolated USB RNDIS link. The [USB helper](scripts/phone_cmd.py) expects the development Telnet shell at `192.168.2.15:23`. Keep this unauthenticated shell off shared networks. From the repository root on the computer, run

```sh
python3 scripts/activate_ril0.py
```

Check the reported network technology for LTE and look for an IP address and route on a `ccmni` interface. A successful ping can use Wi-Fi, so it alone does not confirm mobile data.

## Optimizations

Run [`scripts/optimize_oppo.sh`](scripts/optimize_oppo.sh) (or [`scripts/setup_all_oppo.sh`](scripts/setup_all_oppo.sh) to include Waydroid + Play Store setup) as root on Droidian `v7`. All settings persist across reboots on the `userdata` overlay.

| Area | Before | After |
| --- | --- | --- |
| Swap (`lz4` zram) | `0B` | **`2.0 GiB`** (`/dev/zram0`, priority `100`, `oppo-zram.service`) |
| `vm.swappiness` / `vfs_cache_pressure` | `5` / `100` | **`60`** / **`80`** (`/etc/sysctl.d/99-oppo-perf.conf`) |
| `vm.dirty_background_ratio` / `dirty_ratio` | `50` / `90` | Configured `5/15` (read back **`10/20`** on the test device) |
| TCP congestion control & buffers | `bic` | **`cubic`**, `rmem_max` / `wmem_max = 4 MiB` |
| eMMC I/O scheduler / read-ahead | `cfq` / `128` KB | **`deadline`** / **`256` KB** (`/etc/udev/rules.d/60-oppo-io.rules`) |
| `journald` disk usage | `109.4 MB` | **`12 MB`** (capped at `32M` disk / `16M` runtime / `3day`) |
| Package & crash caches | `570 MB` apt + `660 KB` tombstones | **`8 KB`** + **`4 KB`** (`apt-get clean`) |
| Dead / redundant services | 5 failed units | Disabled `droidian-fpd`, `nfcd`, `lxc-net`, and `ModemManager` (~47 s boot delay; `ofono` and `NetworkManager` stay active) |
| Waydroid UI animations | `1.0x` | **`0.5x`** (`window`, `transition`, `animator`) |
| GPU clock | `680 MHz` | Kept pinned at **`680 MHz`** (`oppo-gpu-perf.service`, AP/battery ~34 °C during audit) |

### Post-Flash One-Command Setup

After flashing `droidian-oppo-a31-v7-auto-all-in-one.zip` from [`v1.1.0`](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.1.0) in TWRP/OrangeFox and booting Droidian:

```sh
sudo sh /userdata/oppo-setup/setup_all_oppo.sh
```

## Verified Hardware Snapshot

From live `fastboot getvar all` and `C:\Users\Unrealmac\Downloads\boot.img`:

| Field | Value |
| --- | --- |
| Product / Target | `oppo6765_19581` (MediaTek MT6765 / Helio P35, PowerVR GE8320) |
| Bootloader | `unlocked: yes`, `secure: no`, `slot-count: 0` (non-A/B) |
| Android base | 9.0.0 Pie (`MOLY.LR12A.R2.PIE.P35.PR1.TC16.SP.V1.P109`), patch `2022-01` |
| Partitions | Static (non-dynamic): `boot` 32 MiB, `dtbo` 16 MiB, `vbmeta` 8 MiB, `vendor` 1.09 GiB, `system` 6 GiB, `userdata` ~108 GiB |
| Boot header | v1, page size `2048`, `base=0x40078000`, `kernel_offset=0x00008000`, `ramdisk_offset=0x11a88000`, `second_offset=0x00f00000`, `tags_offset=0x07808000` |
| Kernel | Linux `4.9.117+`, `oppo6765_19581_defconfig`, `Image.gz-dtb` (stock `ramdisk_size=0`, system-as-root) |
| AppArmor | Already present in `oppo-source/A31` (`kernel-4.9/security/apparmor/`) |

## Layout

- `deviceinfo` — Halium 9.0 device config pre-filled from your real `boot.img` and `fastboot getvar all`
- `kernel/halium-op4c7d.config` — Kernel 4.9 config fragment for Halium 9.0 (AppArmor, cgroups, namespaces, binder/ashmem, systemd, USB RNDIS)
- `scripts/extract_bootinfo.py` — Zero-dependency `boot.img` v0/v1/v2 header parser & `deviceinfo` updater
- `scripts/pack_bootimg.py` — Zero-dependency `boot.img` v0/v1 packer driven by `deviceinfo`
- `scripts/pack_waydroid_v7.py` — Packs `halium-boot-droidian-btwifi-v7.img` with static `anbox-*` binder nodes for Waydroid
- `scripts/setup_all_oppo.sh` — Master one-command setup (`optimize_oppo.sh` + Waydroid + Play Store fix + Phosh shortcut)
- `scripts/optimize_oppo.sh` — Persistent zram, VM/TCP sysctls, `deadline` I/O, `journald` cap, service cleanup, Waydroid `0.5x` animations
- `scripts/setup_waydroid_oppo.sh` — Configures Waydroid on Droidian (`waydroid-net.sh`, PowerVR EGL/gralloc bind-mounts, `ccodec=0`, Play Store WebView fix, Phosh shortcut)
- `scripts/build_recovery_zip.py` — Builds TWRP/OrangeFox flashable ZIPs (boot-only and full `boot v7` + gzipped raw ext4 `system`)
- `WAYDROID.md` — Waydroid Android 13, PowerVR Rogue GE8320, GAPPS/Play Store, and shortcut guide
- `scripts/build_halium.sh` — Builds `Image.gz-dtb` cleanly in `~/cph2015-halium/out` using your existing WSL2 `~/cph2015-build/oppo-a31/kernel-4.9`
- `scripts/check_device.ps1` — Captures `fastboot getvar all` and ADB diagnostics into `backup/`
- `.github/workflows/build.yml` — Optional GitHub Actions cloud build

## Build & Boot Workflow

### 1. Build the Halium 9.0 kernel (in WSL2 `AndroidBuild`)

```bash
bash /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/build_halium.sh
```

Output: `~/cph2015-halium/out/arch/arm64/boot/Image.gz-dtb`

### 2. Pack `halium-boot.img`

Place the Halium 9.0 ARM64 initrd (`initrd.img-touch-arm64`) at `~/cph2015-halium/initrd.img-touch-arm64`, then run:

```bash
python3 /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/scripts/pack_bootimg.py \
  --deviceinfo /mnt/c/Users/Unrealmac/source/repos/oppo-a31-halium/deviceinfo \
  --kernel ~/cph2015-halium/out/arch/arm64/boot/Image.gz-dtb \
  --ramdisk ~/cph2015-halium/initrd.img-touch-arm64 \
  -o ~/cph2015-halium/halium-boot.img
```

### 3. Check the image before testing

Do not flash an image based on its filename. The recorded boot partition is 32 MiB. See the [boot image guide](BOOT-GUIDE.md) for download verification, device checks, temporary testing and recovery. Debug builds may expose an unauthenticated shell and write to device storage. Keep the test device isolated.

## Known MT6765 / PowerVR GE8320 Notes

- Halium 9.0 uses Android 9 `vendor` blobs via `libhybris` — far more practical than mainline Linux on MT6765.
- Expect to tweak `/etc/udev/rules.d/70-oppo6765.rules` from Android's `ueventd*.rc`, and verify PowerVR `libGLESv2`/`hwcomposer` behavior inside the LXC container.
- MediaTek `init.mt6765.rc` services and RIL (`mtkrild`) often need minor `overlay` overrides on Android 9 vendor trees.
