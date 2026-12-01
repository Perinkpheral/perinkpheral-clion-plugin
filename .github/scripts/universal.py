#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Joins thin Mach-O executables into one universal (fat) file, as lipo -create does: a big-endian
fat header, one entry per slice and each slice aligned to 2^14 bytes. The project's runners are
Linux, where zig builds the macOS slices and there is no lipo.

    universal.py <output> <thin> [<thin> ...]
"""
import struct
import sys

FAT_MAGIC = 0xCAFEBABE
THIN_MAGIC_64 = 0xFEEDFACF
ALIGN = 14  # 16 KiB, the page size of arm64 macOS


def thin_slice(path):
    data = open(path, "rb").read()
    magic, cputype, cpusubtype = struct.unpack_from("<III", data)
    if magic != THIN_MAGIC_64:
        sys.exit(f"{path}: not a thin 64-bit Mach-O file")
    return cputype, cpusubtype, data


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    slices = [thin_slice(path) for path in sys.argv[2:]]
    if len({cputype for cputype, _, _ in slices}) != len(slices):
        sys.exit("two slices of one architecture")
    header = struct.pack(">II", FAT_MAGIC, len(slices))
    offset = len(header) + 20 * len(slices)
    entries, bodies = b"", []
    for cputype, cpusubtype, data in slices:
        offset = (offset + (1 << ALIGN) - 1) & ~((1 << ALIGN) - 1)
        entries += struct.pack(">iiIII", cputype, cpusubtype, offset, len(data), ALIGN)
        bodies.append((offset, data))
        offset += len(data)
    out = bytearray(header + entries)
    for at, data in bodies:
        out += b"\0" * (at - len(out)) + data
    with open(sys.argv[1], "wb") as file:
        file.write(out)


if __name__ == "__main__":
    main()
