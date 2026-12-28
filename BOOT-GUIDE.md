# Oppo A31 (2020) boot image guide

[Download the v1.0.0 release (v7 boot + recovery ZIPs)](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.0.0) · [Download the v0.1.0-alpha.1 (v5 recovery) assets](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v0.1.0-alpha.1) · [Waydroid guide](WAYDROID.md) · [Device configuration](deviceinfo) · [Build notes](README.md)

**Experimental developer builds for `oppo6765_19581` (OP4C7D).** These files contain no complete phone OS or stock recovery image. The release checks covered header layout, sizes, ramdisk contents where present and SHA-256 hashes. See the [current hardware status and device photos](README.md#hardware-status) for results from the test device. These results have not been verified for each image in this release.

## 1. Choose one image

| Asset | Release | Bytes | Intended use |
| --- | --- | ---: | --- |
| `droidian-oppo-a31-v7-full-recovery.zip` | `v1.0.0` | 1,536,049,996 | TWRP/OrangeFox full flashable ZIP (`boot v7` + Droidian base `system` as gzipped raw ext4; no `simg2img` required; includes `extras/setup_waydroid_oppo.sh` and `extras/WAYDROID.md`). Uses string comparison for 32-bit recovery shells; `boot.img` flash verified on OrangeFox, full `system` stream flash pending final test. |
| `droidian-oppo-a31-v7-boot-recovery.zip` | `v1.0.0` | 18,672,430 | TWRP/OrangeFox boot-only flashable ZIP (`boot v7` + Waydroid setup extras). |
| `halium-boot-droidian-btwifi-v7.img` | `v1.0.0` | 18,665,472 | **Recommended for daily testing with Waydroid.** Persistent `userdata` (`mmcblk0p40`) overlay, Wi-Fi 2.4/5 GHz, Bluetooth 5.0, slot 1 4G LTE auto-init, MDP/CMDQ camera ioctl fix, non-blocking power-key toggle, and extra static binder nodes (`anbox-binder`, `anbox-hwbinder`, `anbox-vndbinder`) for [Waydroid](WAYDROID.md). |
| `halium-boot-droidian-btwifi-v5.img` | `v0.1.0-alpha.1` | 18,665,472 | Recovery / stateless testing. Same kernel and fixes as `v7`, but uses a 1.5 GiB `tmpfs` (RAM) overlay (does not mount `userdata`) and does not expose `anbox-*` binder nodes. |
| `halium-boot-initrd.img` | `v0.1.0-alpha.1` | 17,039,360 | Inspect early userspace with a gzip initramfs. This is the smaller `out/halium-boot.img` renamed for clarity. A compatible root filesystem is needed for a full OS boot. |
| `halium-boot-kernel-only.img` | `v0.1.0-alpha.1` | 11,911,168 | Kernel and device tree in an Android boot container. No ramdisk. For kernel comparison or repacking only. |

Do not flash these in sequence. The top-level development file named `halium-boot.img` was excluded because it exceeds the recorded 32 MiB boot partition. The boot releases contain no vbmeta, vendor, system or userdata images. The [Droidian system image](SYSTEM-GUIDE.md) is available separately.

> **Droidian v7 warning** — Its init script expects an ext4 Droidian system on `mmcblk0p37`, vendor on `p36`, and mounts `userdata` (`mmcblk0p40`) as a persistent writable overlay, plus cache (`p39`) and persist (`p16`) read-write. It starts an unauthenticated Telnet shell. Use only an isolated test device and trusted USB host with networking disconnected. Never expose it to a shared network. If `v7` fails to boot after an unclean shutdown, boot `v5` (`tmpfs` overlay) to inspect or recover `mmcblk0p40`.

> **Droidian v5 warning** — Its init script expects an ext4 Droidian system on `mmcblk0p37` and vendor on `p36`. It layers a 1.5 GiB writable `tmpfs` (RAM) overlay on top (changes are lost on reboot; `userdata` `p40` is not mounted) and mounts cache (`p39`) and persist (`p16`) read-write. It starts an unauthenticated Telnet shell.

> **Waydroid / `binderfs` note** — Kernel `4.9.117` uses static binder nodes instead of `binderfs`. On **`v5`**, only `binder`, `hwbinder`, and `vndbinder` exist, so Waydroid should not be installed there. On **`v7`**, the extra cmdline parameter `binder.devices=binder,hwbinder,vndbinder,anbox-binder,anbox-hwbinder,anbox-vndbinder` enables Waydroid in `HALIUM_9` mode (see [WAYDROID.md](WAYDROID.md)).

## 2. Verify the download

Download your chosen image and `SHA256SUMS` from **Assets**. The automatic source archives do not contain images. In the download directory, check the exact filename and digest. For example, in PowerShell run

```powershell
$file = 'halium-boot-initrd.img'
$hash = (Get-FileHash -Algorithm SHA256 -LiteralPath $file).Hash.ToLowerInvariant()
if ((Get-Content .\SHA256SUMS) -cnotcontains "$hash  $file") { throw 'Checksum mismatch' }
"Verified $file"
```

On Linux with all three files, run `sha256sum -c SHA256SUMS`. Stop if verification fails. Checksums detect file changes and cannot establish hardware compatibility.

## 3. Check the target before testing

Use a spare, already unlocked device with a verified backup of personal data, matching stock firmware and a working recovery procedure. Keep the original stock boot image off the phone. If any of these are missing, limit testing to offline inspection.

Install [Android SDK Platform-Tools](https://developer.android.com/tools/releases/platform-tools). With only the test phone attached in bootloader mode, run

```text
fastboot devices
fastboot getvar product
fastboot getvar partition-size:boot
```

Expect one device, product `oppo6765_19581` and a static boot partition of 33,554,432 bytes (`0x02000000`). Stop on a mismatch or unknown result. Confirm the partition map independently before using v5. A retail model name alone is insufficient. Keep device serial numbers and logs private.

To inspect a downloaded image offline from a source checkout, run `python scripts/extract_bootinfo.py path/to/halium-boot-initrd.img`. Expect an Android v1 header and 2048-byte pages.

## 4. Temporary test and recovery

For the initrd image only, if the device supports [fastboot boot](https://android.googlesource.com/platform/system/core/+/refs/heads/main/fastboot/fastboot.cpp) and the checks above pass, run from the download directory

```text
fastboot boot halium-boot-initrd.img
```

This requests a temporary boot without flashing the boot partition. The running software can still write to storage. If the bootloader rejects the command, stop. Do not substitute a flash command or disable verified boot. A missing root filesystem may prevent the OS from starting.

If still in fastboot, use `fastboot reboot`. If the phone hangs, use its documented hardware restart procedure. A restart does not undo filesystem changes. Because `v5` uses a `tmpfs` overlay, it can also be booted to inspect or recover `userdata` (`mmcblk0p40`) if a persistent-overlay image fails to boot after an unclean shutdown. If normal startup fails, use the recovery procedure for your exact firmware. These images are unsuitable for stock recovery.
