#!/usr/bin/env python3
"""Build TWRP/OrangeFox recovery-flashable ZIPs for Oppo A31 (oppo6765_19581).

Creates in out/recovery-zips/:
  1. droidian-oppo-a31-v7-boot-recovery.zip  (flashes boot partition with v7 only)
  2. droidian-oppo-a31-v7-full-recovery.zip  (flashes boot v7 + Droidian system)

Uses pure-Python Android sparse -> raw gzip streaming so recovery only needs
standard shell tools (unzip, gzip, dd) — no simg2img or ZIP64 >4 GiB entries.
"""

from __future__ import annotations

import gzip
import hashlib
import struct
import time
import zipfile
from pathlib import Path

REPO = Path(r"C:\Users\Unrealmac\source\repos\oppo-a31-halium")
BOOT_IMG = REPO / "out" / "halium-boot-droidian-btwifi-v7.img"
SYSTEM_SIMG = REPO / "out" / "system-release" / "droidian-oppo.simg"
WAYDROID_SH = REPO / "scripts" / "setup_waydroid_oppo.sh"
OPT_SH = REPO / "scripts" / "optimize_oppo.sh"
SETUP_ALL_SH = REPO / "scripts" / "setup_all_oppo.sh"
WAYDROID_MD = REPO / "WAYDROID.md"
OUT_DIR = REPO / "out" / "recovery-zips"

BOOT_PART_SIZE = 33554432       # 32 MiB (mmcblk0p30)
SYSTEM_PART_SIZE = 6442450944   # 6 GiB  (mmcblk0p37)

SPARSE_MAGIC = 0xED26FF3A
CHUNK_RAW = 0xCAC1
CHUNK_FILL = 0xCAC2
CHUNK_DONT_CARE = 0xCAC3
CHUNK_CRC32 = 0xCAC4


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for buf in iter(lambda: f.read(4 * 1024 * 1024), b""):
            h.update(buf)
    return h.hexdigest()


def simg_to_raw_gz(simg_path: Path, gz_path: Path) -> tuple[int, str]:
    """Convert Android sparse image to raw gzipped image and return (raw_size, raw_sha256)."""
    t0 = time.time()
    h_raw = hashlib.sha256()
    written = 0
    zero_buf = b"\x00" * (1024 * 1024)

    with simg_path.open("rb") as fin, gzip.open(gz_path, "wb", compresslevel=3) as fout:
        hdr = fin.read(28)
        magic, major, minor, fhdr_sz, chdr_sz, blk_sz, total_blks, total_chunks, _ = struct.unpack(
            "<IHHHHIIII", hdr
        )
        assert magic == SPARSE_MAGIC, f"Bad sparse magic: {hex(magic)}"
        assert major == 1 and minor == 0, f"Unsupported sparse version {major}.{minor}"
        if fhdr_sz > 28:
            fin.seek(fhdr_sz - 28, 1)

        expected_raw = blk_sz * total_blks
        print(f"Sparse input: blk_sz={blk_sz}, total_blks={total_blks}, chunks={total_chunks}, raw={expected_raw:,} B")

        for idx in range(total_chunks):
            chdr = fin.read(chdr_sz)
            ctype, _, csz_blks, total_sz = struct.unpack("<HHII", chdr[:12])
            data_sz = total_sz - chdr_sz
            out_len = csz_blks * blk_sz

            if ctype == CHUNK_RAW:
                assert data_sz == out_len, f"chunk {idx}: raw size mismatch {data_sz} != {out_len}"
                rem = data_sz
                while rem > 0:
                    buf = fin.read(min(rem, 1024 * 1024))
                    assert buf, f"chunk {idx}: unexpected EOF"
                    fout.write(buf)
                    h_raw.update(buf)
                    written += len(buf)
                    rem -= len(buf)
            elif ctype == CHUNK_FILL:
                assert data_sz == 4, f"chunk {idx}: fill size != 4 ({data_sz})"
                fill = fin.read(4)
                pat = fill * (1024 * 1024 // 4) if fill != b"\x00\x00\x00\x00" else zero_buf
                rem = out_len
                while rem > 0:
                    n = min(rem, len(pat))
                    chunk = pat[:n]
                    fout.write(chunk)
                    h_raw.update(chunk)
                    written += n
                    rem -= n
            elif ctype == CHUNK_DONT_CARE:
                assert data_sz == 0, f"chunk {idx}: dont_care has payload"
                rem = out_len
                while rem > 0:
                    n = min(rem, len(zero_buf))
                    chunk = zero_buf[:n]
                    fout.write(chunk)
                    h_raw.update(chunk)
                    written += n
                    rem -= n
            elif ctype == CHUNK_CRC32:
                fin.read(data_sz)
            else:
                raise ValueError(f"chunk {idx}: unknown type {hex(ctype)}")

            if (idx + 1) % 2000 == 0 or (idx + 1) == total_chunks:
                print(f"  chunk {idx + 1}/{total_chunks} -> {written / (1024**3):.2f} GiB ({time.time() - t0:.1f}s)")

        assert written == expected_raw, f"raw size mismatch: {written} != {expected_raw}"

    gz_size = gz_path.stat().st_size
    print(f"Wrote {gz_path} ({gz_size:,} B, ratio {gz_size / written * 100:.1f}%, {time.time() - t0:.1f}s)")
    return written, h_raw.hexdigest()


def make_update_binary(flash_system: bool, boot_sha: str, sys_raw_size: int = 0) -> bytes:
    sys_block = ""
    if flash_system:
        sys_block = f'''
# Locate and validate system partition (6 GiB / mmcblk0p37)
SYS_DEV=""
for p in /dev/block/platform/bootdevice/by-name/system /dev/block/by-name/system /dev/block/mmcblk0p37; do
    if [ -e "$p" ]; then
        SYS_DEV="$p"
        break
    fi
done
if [ -z "$SYS_DEV" ]; then
    abort "Could not find system partition!"
fi
SYS_SIZE="$(blockdev --getsize64 "$SYS_DEV" 2>/dev/null || echo 0)"
ui_print "- System partition: $SYS_DEV ($SYS_SIZE bytes)"
if [ "$SYS_SIZE" != "{SYSTEM_PART_SIZE}" ]; then
    abort "Unexpected system partition size ($SYS_SIZE != {SYSTEM_PART_SIZE}). Aborting for safety."
fi

ui_print "- Unmounting system if mounted..."
umount /system 2>/dev/null || true
umount /system_root 2>/dev/null || true

ui_print "- Flashing Droidian system image (this takes ~1-3 minutes)..."
if command -v gzip >/dev/null 2>&1; then
    unzip -p "$ZIPFILE" system.img.gz | gzip -dc | dd of="$SYS_DEV" bs=1048576 || abort "Failed flashing system!"
else
    abort "gzip not found in recovery!"
fi
sync
ui_print "- System flashed OK."
'''

    mode_label = "FULL (boot v7 + Droidian system)" if flash_system else "BOOT ONLY (v7)"
    script = f'''#!/sbin/sh
# TWRP/OrangeFox flashable update-binary for Oppo A31 (oppo6765_19581 / OP4C7D)
OUTFD="$2"
ZIPFILE="$3"

ui_print() {{
    echo "ui_print $1" >> "/proc/self/fd/$OUTFD"
    echo "ui_print" >> "/proc/self/fd/$OUTFD"
}}

abort() {{
    ui_print "ERROR: $1"
    exit 1
}}

ui_print "=========================================="
ui_print " Oppo A31 (2020) Droidian 101 - v7"
ui_print " Mode: {mode_label}"
ui_print "=========================================="

# Locate and validate boot partition (32 MiB / mmcblk0p30)
BOOT_DEV=""
for p in /dev/block/platform/bootdevice/by-name/boot /dev/block/by-name/boot /dev/block/mmcblk0p30; do
    if [ -e "$p" ]; then
        BOOT_DEV="$p"
        break
    fi
done
if [ -z "$BOOT_DEV" ]; then
    abort "Could not find boot partition!"
fi
BOOT_SIZE="$(blockdev --getsize64 "$BOOT_DEV" 2>/dev/null || echo 0)"
ui_print "- Boot partition: $BOOT_DEV ($BOOT_SIZE bytes)"
if [ "$BOOT_SIZE" != "{BOOT_PART_SIZE}" ]; then
    abort "Unexpected boot partition size ($BOOT_SIZE != {BOOT_PART_SIZE}). Aborting for safety."
fi

# Verify boot.img hash when sha256sum is available
if command -v sha256sum >/dev/null 2>&1; then
    ui_print "- Verifying boot.img SHA-256..."
    ACTUAL_BOOT_SHA="$(unzip -p "$ZIPFILE" boot.img | sha256sum | awk '{{print $1}}')"
    if [ "$ACTUAL_BOOT_SHA" != "{boot_sha}" ]; then
        abort "boot.img SHA-256 mismatch ($ACTUAL_BOOT_SHA)!"
    fi
    ui_print "- boot.img verified."
fi

ui_print "- Flashing boot v7 (Waydroid binders + persistent userdata overlay)..."
unzip -p "$ZIPFILE" boot.img | dd of="$BOOT_DEV" bs=1048576 || abort "Failed flashing boot!"
sync
ui_print "- Boot flashed OK."
{sys_block}
# Copy post-boot setup scripts to /data/oppo-setup when /data is mounted
if [ -d /data ]; then
    mkdir -p /data/oppo-setup
    for f in setup_all_oppo.sh setup_waydroid_oppo.sh optimize_oppo.sh WAYDROID.md; do
        unzip -p "$ZIPFILE" "extras/$f" > "/data/oppo-setup/$f" 2>/dev/null || true
    done
    chmod 755 /data/oppo-setup/*.sh 2>/dev/null || true
    ui_print "- Copied setup scripts to /data/oppo-setup/"
fi
ui_print "=========================================="
ui_print " Done! Reboot to System."
ui_print " Default Droidian password: 1234"
ui_print " After boot, run:"
ui_print "   sudo sh /userdata/oppo-setup/setup_all_oppo.sh"
ui_print "=========================================="
exit 0
'''
    return script.replace("\r\n", "\n").encode("utf-8")


def write_recovery_zip(
    out_zip: Path,
    flash_system: bool,
    boot_sha: str,
    sys_gz: Path | None = None,
    sys_raw_size: int = 0,
) -> None:
    update_bin = make_update_binary(flash_system, boot_sha, sys_raw_size)
    updater_script = b"# Dummy script; logic lives in update-binary\n"

    with zipfile.ZipFile(out_zip, "w", allowZip64=False) as zf:
        zi_ub = zipfile.ZipInfo("META-INF/com/google/android/update-binary")
        zi_ub.external_attr = 0o100755 << 16
        zf.writestr(zi_ub, update_bin, compress_type=zipfile.ZIP_DEFLATED)

        zi_us = zipfile.ZipInfo("META-INF/com/google/android/updater-script")
        zi_us.external_attr = 0o100644 << 16
        zf.writestr(zi_us, updater_script, compress_type=zipfile.ZIP_DEFLATED)

        zf.write(BOOT_IMG, "boot.img", compress_type=zipfile.ZIP_STORED)
        zf.write(SETUP_ALL_SH, "extras/setup_all_oppo.sh", compress_type=zipfile.ZIP_DEFLATED)
        zf.write(WAYDROID_SH, "extras/setup_waydroid_oppo.sh", compress_type=zipfile.ZIP_DEFLATED)
        zf.write(OPT_SH, "extras/optimize_oppo.sh", compress_type=zipfile.ZIP_DEFLATED)
        zf.write(WAYDROID_MD, "extras/WAYDROID.md", compress_type=zipfile.ZIP_DEFLATED)

        if flash_system and sys_gz is not None:
            zf.write(sys_gz, "system.img.gz", compress_type=zipfile.ZIP_STORED)

    with zipfile.ZipFile(out_zip, "r") as zf:
        bad = zf.testzip()
        assert bad is None, f"ZIP integrity check failed on {bad}"
        names = zf.namelist()
    size = out_zip.stat().st_size
    digest = sha256_file(out_zip)
    print(f"Created {out_zip.name}: {size:,} B  sha256={digest}  entries={names}")


def main() -> int:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    boot_sha = sha256_file(BOOT_IMG)
    print(f"boot.img: {BOOT_IMG.stat().st_size:,} B  sha256={boot_sha}")

    # 1. Boot-only recovery zip (~18.7 MB)
    boot_zip = OUT_DIR / "droidian-oppo-a31-v7-boot-recovery.zip"
    write_recovery_zip(boot_zip, flash_system=False, boot_sha=boot_sha)

    # 2. Full recovery zip (boot v7 + gzipped raw ext4 system)
    sys_gz = OUT_DIR / "system.img.gz"
    sys_raw_size, sys_raw_sha = simg_to_raw_gz(SYSTEM_SIMG, sys_gz)
    print(f"system raw: {sys_raw_size:,} B  sha256={sys_raw_sha}")

    full_zip = OUT_DIR / "droidian-oppo-a31-v7-full-recovery.zip"
    write_recovery_zip(full_zip, flash_system=True, boot_sha=boot_sha, sys_gz=sys_gz, sys_raw_size=sys_raw_size)

    # Remove intermediate system.img.gz to save disk space
    sys_gz.unlink()

    # Write RECOVERY-SHA256SUMS
    sums = [
        f"{sha256_file(boot_zip)}  {boot_zip.name}",
        f"{sha256_file(full_zip)}  {full_zip.name}",
    ]
    sums_path = OUT_DIR / "RECOVERY-SHA256SUMS"
    sums_path.write_text("\n".join(sums) + "\n", encoding="utf-8", newline="\n")
    print("Wrote", sums_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
