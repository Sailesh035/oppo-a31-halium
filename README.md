# Oppo A31 (2020) — Halium 9.0 Port (Ubuntu Touch / Droidian)

**[Boot image guide](BOOT-GUIDE.md)** · [Download boot images and checksums](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v0.1.0-alpha.1)

**[Droidian system guide](SYSTEM-GUIDE.md)** · [Download the system image and checksums](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/system-v0.1.0-alpha.1)

Porting workspace for **Oppo A31 (2020)** (`CPH2015` / `CPH2073` / `CPH2081` / `CPH2029` / `CPH2031`, internal target `oppo6765_19581` / `OP4C7D`).

## Hardware status

The Oppo A31 test device runs at its native **720 × 1600 resolution at 60 Hz** with full touchscreen support.

| Feature | Status |
| --- | --- |
| Wi-Fi | Working |
| Bluetooth | Working |
| Cellular data (4G/LTE) | Working with [manual Python activation](#mobile-data) |
| Graphics | Working |
| Touchscreen | Working across the full screen |
| Display | Native 720 × 1600 at 60 Hz |
| Power key | Partially working |

These results come from the maintainer’s current setup. Individual [prerelease images](BOOT-GUIDE.md) may differ.

### Known issues and limitations

| Feature | What to expect |
| --- | --- |
| Power key | Partially working. No reliable workaround has been documented. |
| Automatic 4G/LTE connection | The mobile data toggle alone does not connect. Use [manual Python activation](#mobile-data). |
| Auxiliary cameras | The [Droidian boot script](scripts/make_droidian_boot.sh#L337-L345) excludes camera IDs 1, 2 and 3 from its default camera configuration. Front (0) and main rear (4) are outside that exclusion list. |

**Still unverified on this setup** — Voice calls, SMS, dual-SIM operation, speaker and microphone audio, front and rear photo or video capture, GPS, fingerprint unlock, the flashlight, automatic rotation and suspend/resume.

**Security limitation** — The [Droidian v6 boot image](BOOT-GUIDE.md#1-choose-one-image) starts an unauthenticated Telnet shell. Keep the test device isolated from shared networks.

### Device photos

| App grid | Quick settings |
| :---: | :---: |
| <img src="docs/photos/app-grid.jpg" width="320" alt="Oppo A31 displaying the mobile Linux app grid"> | <img src="docs/photos/quick-settings.jpg" width="320" alt="Oppo A31 quick settings with Wi-Fi connected and Bluetooth on"> |

### Mobile data

On the test device, **4G/LTE mobile data requires manual activation with a Python script**. The quick settings toggle alone does not establish the connection.

For example, [activate_ril0.py](scripts/activate_ril0.py) sets the APN to `airtelgprs.com` and asks oFono to activate the first SIM’s existing data context (`/ril_0/context1`). Check your carrier’s APN before running it. The script does not force a particular network technology.

For this example, connect the phone to a trusted computer over an isolated USB RNDIS link. The [USB helper](scripts/phone_cmd.py) expects the development Telnet shell at `192.168.2.15:23`. Keep this unauthenticated shell off shared networks. From the repository root on the computer, run

```sh
python3 scripts/activate_ril0.py
```

Check the reported network technology for LTE and look for an IP address and route on a `ccmni` interface. A successful ping can use Wi-Fi, so it alone does not confirm mobile data.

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
