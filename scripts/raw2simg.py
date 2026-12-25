#!/usr/bin/env python3
"""Convert a raw ext4 image to Android sparse image v1.0 (zero external dependencies)."""

from __future__ import annotations

import argparse
import struct
import sys
from pathlib import Path

SPARSE_HEADER_MAGIC = 0xED26FF3A
CHUNK_TYPE_RAW = 0xCAC1
CHUNK_TYPE_FILL = 0xCAC2
CHUNK_TYPE_DONT_CARE = 0xCAC3
FILE_HDR_SIZE = 28
CHUNK_HDR_SIZE = 12


def convert_raw_to_sparse(src: Path, dst: Path, block_size: int = 4096) -> None:
    total_size = src.stat().st_size
    if total_size % block_size != 0:
        raise ValueError(f"Input size {total_size} is not a multiple of block_size {block_size}")
    total_blocks = total_size // block_size
    zero_block = b"\x00" * block_size

    # Collect runs of zero vs non-zero blocks, streaming RAW payloads to a temp file
    chunks: list[tuple[int, int, int]] = []  # (chunk_type, num_blocks, data_len)
    payload_tmp = dst.with_suffix(dst.suffix + ".rawtmp")

    with src.open("rb") as fin, payload_tmp.open("wb") as fraw:
        cur_zero = False
        cur_blocks = 0
        raw_buf = bytearray()

        def flush_raw() -> None:
            nonlocal raw_buf, cur_blocks
            if cur_blocks > 0:
                chunks.append((CHUNK_TYPE_RAW, cur_blocks, len(raw_buf)))
                fraw.write(struct.pack("<HHII", CHUNK_TYPE_RAW, 0, cur_blocks, CHUNK_HDR_SIZE + len(raw_buf)))
                fraw.write(raw_buf)
                raw_buf = bytearray()
                cur_blocks = 0

        def flush_zero() -> None:
            nonlocal cur_blocks
            if cur_blocks > 0:
                # Use FILL(0) instead of DONT_CARE so MediaTek LK explicitly zeroes
                # empty ext4 metadata/inode blocks instead of leaving stale flash data.
                chunks.append((CHUNK_TYPE_FILL, cur_blocks, 4))
                fraw.write(struct.pack("<HHIII", CHUNK_TYPE_FILL, 0, cur_blocks, CHUNK_HDR_SIZE + 4, 0))
                cur_blocks = 0

        for _ in range(total_blocks):
            blk = fin.read(block_size)
            is_zero = blk == zero_block
            if cur_blocks == 0:
                cur_zero = is_zero
            elif is_zero != cur_zero:
                if cur_zero:
                    flush_zero()
                else:
                    flush_raw()
                cur_zero = is_zero
            cur_blocks += 1
            if not is_zero:
                raw_buf.extend(blk)
                # Split very large RAW chunks at 64 MiB so fastboot resparse stays fast
                if len(raw_buf) >= 64 * 1024 * 1024:
                    flush_raw()

        if cur_zero:
            flush_zero()
        else:
            flush_raw()

    with dst.open("wb") as fout, payload_tmp.open("rb") as fraw:
        hdr = struct.pack(
            "<IHHHHIIII",
            SPARSE_HEADER_MAGIC,
            1,
            0,
            FILE_HDR_SIZE,
            CHUNK_HDR_SIZE,
            block_size,
            total_blocks,
            len(chunks),
            0,
        )
        fout.write(hdr)
        while True:
            buf = fraw.read(4 * 1024 * 1024)
            if not buf:
                break
            fout.write(buf)
    payload_tmp.unlink()
    print(f"Wrote sparse image {dst}: {dst.stat().st_size} bytes ({len(chunks)} chunks, {total_blocks} blocks)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--block-size", type=int, default=4096)
    args = parser.parse_args()
    convert_raw_to_sparse(args.input, args.output, args.block_size)
    return 0


if __name__ == "__main__":
    sys.exit(main())
