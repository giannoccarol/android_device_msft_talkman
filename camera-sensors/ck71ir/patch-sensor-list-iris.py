#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Make the camera daemon probe libmmcamera_ck71ir.so after the front camera.

The daemon's sensor list is a pointer array in the proprietary
libmmcamera2_sensor_modules.so (file offset 0x37988 in the Nexus 5X copy
the Lumia 950 uses, eight entries ending ..., "ov4688", "imx258", "ov5693").
The daemon probes the names in that order and the kernel registers the
camera nodes in probe order, so the iris must come after vs6955 or it would
take HAL id 1. The strings are all six characters long: "imx258" and "ov5693"
(not fitted here) become "vs6955" and "ck71ir".
"""
import argparse
import hashlib
import struct
import sys
from pathlib import Path

INPUT_SHA256 = "32a4838ef42826f027536a736c1050baa8e5c0af14128e3fedb6a664948a38d9"
ARRAY_OFFSET = 0x37988
ENTRIES = 8
OLD = b"ov4688\0imx258\0ov5693\0"
NEW = b"ov4688\0vs6955\0ck71ir\0"


def segments(data):
    phoff = struct.unpack_from("<I", data, 0x1c)[0]
    phnum = struct.unpack_from("<H", data, 0x2c)[0]
    out = []
    for i in range(phnum):
        kind, offset, vaddr, _, size, _ = struct.unpack_from("<IIIIII", data, phoff + 32 * i)
        if kind == 1:
            out.append((offset, vaddr, size))
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    data = bytearray(args.input.read_bytes())
    digest = hashlib.sha256(data).hexdigest()
    if digest != INPUT_SHA256:
        parser.exit(1, "Unexpected libmmcamera2_sensor_modules.so: %s\n" % digest)
    if data.count(OLD) != 1:
        parser.exit(1, "Sensor name block not found exactly once\n")
    where = data.find(OLD)
    # The last two array slots must point at "imx258" and "ov5693".
    base = [(o, v, s) for o, v, s in segments(data) if o <= where < o + s][0]
    first = where + 7 - base[0] + base[1]
    second = where + 14 - base[0] + base[1]
    slots = struct.unpack_from("<%dI" % ENTRIES, data, ARRAY_OFFSET)
    if slots[-2] != first or slots[-1] != second:
        parser.exit(1, "Sensor pointer array does not end with imx258, ov5693\n")
    if args.output.resolve() == args.input.resolve():
        parser.exit(1, "Refusing to overwrite the vendor input\n")
    data[where:where + len(OLD)] = NEW
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(bytes(data))
    print("patched %s -> %s" % (args.input, args.output))


if __name__ == "__main__":
    sys.dont_write_bytecode = True
    main()
