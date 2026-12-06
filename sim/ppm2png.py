"""Convert the ASCII PPM (P3) frames written by the testbenches to PNG.

Usage: python sim/ppm2png.py sim/out/frame.ppm [more.ppm ...]
Writes frame.png next to each input. Standard library only.
"""
import struct
import sys
import zlib


def ppm_to_png(src: str) -> str:
    tokens = open(src).read().split()
    if tokens[0] != "P3":
        raise ValueError(f"{src}: not an ASCII PPM (P3) file")
    width, height, maxval = int(tokens[1]), int(tokens[2]), int(tokens[3])
    values = [int(t) * 255 // maxval for t in tokens[4:4 + width * height * 3]]
    raw = b"".join(
        b"\x00" + bytes(values[row * width * 3:(row + 1) * width * 3]) for row in range(height)
    )

    def chunk(kind: bytes, data: bytes) -> bytes:
        crc = zlib.crc32(kind + data) & 0xFFFFFFFF
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", crc)

    png = (
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(raw, 9))
        + chunk(b"IEND", b"")
    )
    dst = src.rsplit(".", 1)[0] + ".png"
    with open(dst, "wb") as f:
        f.write(png)
    return dst


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    for path in sys.argv[1:]:
        print(ppm_to_png(path))
