# Droidian system image for the Oppo A31 (2020)

[Download the system prerelease](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/system-v0.1.0-alpha.1) · [Boot image guide](BOOT-GUIDE.md) · [Waydroid guide](WAYDROID.md) · [Hardware status](README.md#hardware-status)

**Developer build for OP4C7D (`oppo6765_19581`).** This is the Droidian API 28 ARM64 base filesystem prepared for the Oppo A31. The test phone may have additional changes in its writable overlay. The hardware status table describes that phone. A fresh installation of this exact download has not been tested.

The **default Droidian password** for this build is `1234`. Change it after first login with `passwd`. Changing the password does not secure the unauthenticated Telnet shell.

> **Security warning** — The included `oppo-entry.sh` starts an unauthenticated Telnet shell on port 23 when invoked. Keep the test phone isolated from networks and use a trusted USB host. Do not use this build with personal accounts or data.

## What to download

| File | Purpose |
| --- | --- |
| `droidian-oppo.simg.xz` | XZ archive containing the Android sparse system image |
| `SYSTEM-SHA256SUMS` | SHA-256 digests for the archive and extracted file |

The system image is separate from the [boot images](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.0.0). It contains no stock firmware, vendor partition, personal userdata or device-specific overlay backup. It cannot boot on its own. For Waydroid + Play Store changes applied on top of this base system image, see [WAYDROID.md](WAYDROID.md) and [scripts/setup_waydroid_oppo.sh](scripts/setup_waydroid_oppo.sh). For a combined TWRP/OrangeFox flashable ZIP, see `droidian-oppo-a31-v7-full-recovery.zip` in [v1.0.0](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.0.0) (built by [scripts/build_recovery_zip.py](scripts/build_recovery_zip.py)).

## Verify and unpack

Allow at least 6 GiB of free space for the archive and extracted sparse file. On Linux or WSL, download both files to one directory and run the following commands there. Stop on any error.

```sh
grep '  droidian-oppo.simg.xz$' SYSTEM-SHA256SUMS | sha256sum -c - &&
xz -dk droidian-oppo.simg.xz &&
sha256sum -c SYSTEM-SHA256SUMS
```

On Windows, compare `Get-FileHash .\droidian-oppo.simg.xz -Algorithm SHA256` with the matching line in `SYSTEM-SHA256SUMS`. Extract the archive with an XZ-compatible tool and repeat the check for `droidian-oppo.simg`.

| Format | Size in bytes |
| --- | ---: |
| Compressed download | 1,099,349,768 |
| Extracted Android sparse image | 3,946,846,468 |
| Expanded ext4 filesystem | 6,081,740,800 |

The extracted `.simg` uses Android sparse encoding. A raw block writer cannot interpret it. Never write the compressed archive to a partition or use either file as a boot image.

## Compatibility and checks

The reference device uses a static 6 GiB system partition. The Droidian `v7` (persistent `userdata` overlay + Waydroid binder nodes) and `v5` (`tmpfs` overlay recovery) boot images expect the system filesystem on `mmcblk0p37` and a compatible vendor partition on `mmcblk0p36`. Read the [boot image storage warnings](BOOT-GUIDE.md#1-choose-one-image) before testing. Replacing the system partition overwrites the existing OS. Keep a verified backup and a recovery method for the exact firmware.

The raw filesystem passed a read-only `e2fsck` check. All 9,527 sparse chunks were compared with the raw image. The project’s [build script](scripts/build_droidian_oppo_img.sh) describes how the base filesystem is prepared. This build uses the filename `/usr/local/sbin/bb` for BusyBox and references it in `oppo-entry.sh`.
