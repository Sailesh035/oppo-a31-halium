# Halium 10.0 (`halium-10.0`) Bring-Up Skeleton — Oppo A31 (`CPH2015` / `OP4C7D`)

**Status: Path A source skeleton (unbuilt, unbooted).** For the daily working build, keep using **Halium 9 / Droidian 101 [`v1.1.0`](https://github.com/Sailesh035/oppo-a31-halium/releases/tag/v1.1.0)**.

## Why Local `repo sync` Was Not Run Here
- `C:` only has **40.0 GB** free (WSL `AndroidBuild` virtual disk is backed by `C:`).
- A full `halium-10.0` source tree + build output needs **100–150 GB** free disk space (external SSD or cloud VM / GitHub Actions runner).

## What Is Already Prepared Here
| Path | Origin / Status |
| --- | --- |
| `deviceinfo` | Halium 10 metadata (`oppo6765_19581`, verified `boot.img` header v1 offsets, static binder nodes) |
| `halium-10-op4c7d.config` | Kernel `4.9.117` fragment fixing real gaps from `Halium/halium-boot/check-kernel-config` against our compiled `out/.config` (`BPF_JIT`, `NET_CLS_BPF`, `NET_ACT_BPF`, `XT_TARGET_CHECKSUM`, `DEFAULT_DEADLINE`, unsetting `ANDROID_LOW_MEMORY_KILLER`, `RT_GROUP_SCHED`, `FW_LOADER_USER_HELPER`) |
| `device/oppo/CPH2015/BoardConfig.mk` | Static non-A/B partition sizes, verified boot offsets, `PRODUCT_FULL_TREBLE_OVERRIDE`, `VNDK 28` compatibility target |
| `device/oppo/CPH2015/device.mk`, `halium_CPH2015.mk`, `AndroidProducts.mk` | Minimal Halium 10 product/device makefiles |
| `device/oppo/CPH2015/fstab.mt6765` | Extracted directly from stock A31 `vendor.bin` (`debugfs`) |
| `device/oppo/CPH2015/manifest.xml` | Extracted directly from stock A31 `vendor.bin` (737 lines, `target-level="3"`) |
| `vendor/oppo/CPH2015/proprietary-files.txt` | **1,730** real blob paths extracted from stock A31 `vendor.bin` (`security_patch=2022-01-05`) |
| `local_manifests/cph2015.xml` | `repo` local manifest pointing at `oppo-source/A31` |
| `scripts/check_h10_kernel.sh` | Re-runs Halium's `check-kernel-config` + BPF/I/O summary |

## Build via GitHub Actions (Recommended — No Local Disk Needed)
Workflow: [`.github/workflows/halium-10.yml`](../.github/workflows/halium-10.yml) (manual `workflow_dispatch`):
- **`mode: kernel`** (default, runs on standard free `ubuntu-22.04` runners): clones `oppo-source/A31`, merges `halium-10-op4c7d.config`, runs `olddefconfig` + `check-kernel-config`, builds `Image.gz-dtb`, and uploads the artifact.
- **`mode: full-halium10`** (for a large/self-hosted runner with `≥ 120 GB` free disk): syncs `Halium/android -b halium-10.0`, copies the `CPH2015` skeleton in, and runs `breakfast CPH2015` + `mka halium-boot systemimage`. *(Requires `CPH2015-vendor.mk` and extracted blobs before full system image builds succeed.)*

## Build Steps (on a Linux box / cloud VM with ≥ 150 GB free)
1. **Sync `halium-10.0`**:
   ```bash
   mkdir -p ~/halium-10 && cd ~/halium-10
   repo init -u https://github.com/Halium/android -b halium-10.0 --depth=1
   mkdir -p .repo/local_manifests
   cp /path/to/oppo-a31-halium/halium-10/local_manifests/cph2015.xml .repo/local_manifests/
   repo sync -c --no-clone-bundle --no-tags -j"$(nproc)"
   ```
2. **Copy device/vendor skeletons into the tree**:
   ```bash
   cp -r /path/to/oppo-a31-halium/halium-10/device/oppo/CPH2015 device/oppo/
   cp -r /path/to/oppo-a31-halium/halium-10/vendor/oppo/CPH2015 vendor/oppo/
   cp /path/to/oppo-a31-halium/halium-10/halium-10-op4c7d.config \
     kernel/oppo/CPH2015/kernel-4.9/arch/arm64/configs/
   ```
3. **Apply A31's MDP/CMDQ camera fix** to `kernel/oppo/CPH2015/kernel-4.9/` (same transplant used in Halium 9 `v5`/`v7`).
4. **Extract proprietary blobs** from your stock A31 `vendor.bin` into `vendor/oppo/CPH2015/proprietary/` using `proprietary-files.txt`, and generate `CPH2015-vendor.mk` (e.g. via LineageOS `extract-utils`).
5. **Merge & validate kernel config**:
   ```bash
   cd kernel/oppo/CPH2015/kernel-4.9
   ARCH=arm64 scripts/kconfig/merge_config.sh -m \
     arch/arm64/configs/oppo6765_19581_defconfig \
     arch/arm64/configs/halium-10-op4c7d.config
   bash /path/to/oppo-a31-halium/halium-10/scripts/check_h10_kernel.sh .config
   ```
6. **Build Halium 10**:
   ```bash
   cd ~/halium-10
   source build/envsetup.sh
   breakfast CPH2015
   mka halium-boot systemimage
   ```

## Remaining Bring-Up Work (After First Build)
- Add `vendor/oppo/CPH2015/CPH2015-vendor.mk` (generated from real `vendor.bin` blobs).
- Verify PowerVR Rogue GE8320 (`rogueddk 1.10`, `libEGL_mtk`, `hwcomposer@2.1`) and `VNDK 28` shims inside the `halium-10` container.
- Re-port `libhwbinder` / `libhidltransport` SELinux-disabled patch (`oppo-patch-hwbinder.py`) if needed on API 29.
- Test RIL (`mtkfusionrild`), Wi-Fi/BT (`wmt_drv`), audio, `camerahalserver`, and Waydroid (`HALIUM_10` / `waydroid-vendor-29`).
- Pair with a Halium 10 rootfs (e.g. Droidian `api29` or Ubuntu Touch `halium-10`).
