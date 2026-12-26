# Oppo A31 (2020) boot image guide

[Download the v0.1.0-alpha.1 assets](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v0.1.0-alpha.1) · [Device configuration](deviceinfo) · [Build notes](README.md)

**Experimental developer builds for `oppo6765_19581` (OP4C7D).** These files contain no complete phone OS or stock recovery image. The release checks covered header layout, sizes, ramdisk contents where present and SHA-256 hashes. See the [current hardware status and device photos](README.md#hardware-status) for results from the test device. These results have not been verified for each image in this release.

## 1. Choose one image

| Asset | Bytes | Intended use |
| --- | ---: | --- |
| `halium-boot-initrd.img` | 17,039,360 | Inspect early userspace with a gzip initramfs. This is the smaller `out/halium-boot.img` renamed for clarity. A compatible root filesystem is needed for a full OS boot. |
| `halium-boot-droidian-btwifi-v6.img` | 18,665,472 | For an existing matching Droidian setup only. Tested on the reference device with persistent `userdata` overlay, Wi-Fi 2.4/5 GHz, Bluetooth 5.0, slot 1 4G LTE auto-init, MDP/CMDQ camera ioctl fix, and non-blocking power-key screen-off toggle. |
| `halium-boot-kernel-only.img` | 11,911,168 | Kernel and device tree in an Android boot container. No ramdisk. For kernel comparison or repacking only. |

Do not flash these in sequence. The top-level development file named `halium-boot.img` was excluded because it exceeds the recorded 32 MiB boot partition. The boot release contains no vbmeta, vendor, system or userdata images. The [Droidian system image](SYSTEM-GUIDE.md) is available separately.

> **Droidian v6 warning** — Its init script expects an ext4 Droidian system on `mmcblk0p37` and vendor on `p36`. It mounts a persistent ext4 overlay on userdata (`p40`, falling back to a 1.5 GiB `tmpfs` overlay if `p40` fails to mount) and mounts cache (`p39`) and persist (`p16`) read-write. It starts an unauthenticated Telnet shell. Use only an isolated test device and trusted USB host with networking disconnected. Never expose it to a shared network. Even a temporary boot can change stored data.

> **Known limitation (`binderfs` / `waydroid`)** — Kernel `4.9.117` uses static `/dev/binder`, `/dev/hwbinder`, and `/dev/vndbinder` nodes rather than `binderfs`. Packages that require `binderfs` (such as `waydroid`) fail to configure and should not be installed; leaving a half-configured package can cause subsequent `apt` actions to error.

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

Expect one device, product `oppo6765_19581` and a static boot partition of 33,554,432 bytes (`0x02000000`). Stop on a mismatch or unknown result. Confirm the partition map independently before using v6. A retail model name alone is insufficient. Keep device serial numbers and logs private.

To inspect a downloaded image offline from a source checkout, run `python scripts/extract_bootinfo.py path/to/halium-boot-initrd.img`. Expect an Android v1 header and 2048-byte pages.

## 4. Temporary test and recovery

For the initrd image only, if the device supports [fastboot boot](https://android.googlesource.com/platform/system/core/+/refs/heads/main/fastboot/fastboot.cpp) and the checks above pass, run from the download directory

```text
fastboot boot halium-boot-initrd.img
```

This requests a temporary boot without flashing the boot partition. The running software can still write to storage. If the bootloader rejects the command, stop. Do not substitute a flash command or disable verified boot. A missing root filesystem may prevent the OS from starting.

If still in fastboot, use `fastboot reboot`. If the phone hangs, use its documented hardware restart procedure. A restart does not undo filesystem changes. If `v6` fails to boot after an unclean shutdown on `userdata` (`mmcblk0p40`), boot a `tmpfs`-overlay image (such as `v5`) to mount and recover `mmcblk0p40` (and remove any broken symlinks under `droidian-overlay/upper`) without deleting installed files. If normal startup fails, use the recovery procedure for your exact firmware. These images are unsuitable for stock recovery.
