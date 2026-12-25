# Oppo A31 (2020) — Halium 9.0 Port (Ubuntu Touch / Droidian)

Porting workspace for **Oppo A31 (2020)** (`CPH2015` / `CPH2073` / `CPH2081` / `CPH2029` / `CPH2031`, internal target `oppo6765_19581` / `OP4C7D`).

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

### 3. Flash / Test (KEEP `Downloads\boot.img` AS BACKUP)

First try non-destructive RAM boot (if LK supports it):

```powershell
fastboot boot halium-boot.img
```

Or flash with disabled vbmeta (back up stock `vbmeta`, `boot`, `nvram`, `persist` first):

```powershell
fastboot --disable-verity --disable-verification flash vbmeta vbmeta_disabled.img
fastboot flash boot halium-boot.img
fastboot reboot
```

### 4. Early-boot Debugging

In Halium 9.0 initrd stage, the phone enumerates over USB RNDIS (`192.168.2.15`) with a telnet debug shell on port 23:

- Verify `uname -a`, `dmesg`, `/sys/kernel/security/apparmor`, and `lxc-checkconfig`.
- Check that `/dev/block/platform/bootdevice/by-name/{system,vendor,userdata}` mount cleanly.

## Known MT6765 / PowerVR GE8320 Notes

- Halium 9.0 uses Android 9 `vendor` blobs via `libhybris` — far more practical than mainline Linux on MT6765.
- Expect to tweak `/etc/udev/rules.d/70-oppo6765.rules` from Android's `ueventd*.rc`, and verify PowerVR `libGLESv2`/`hwcomposer` behavior inside the LXC container.
- MediaTek `init.mt6765.rc` services and RIL (`mtkrild`) often need minor `overlay` overrides on Android 9 vendor trees.
