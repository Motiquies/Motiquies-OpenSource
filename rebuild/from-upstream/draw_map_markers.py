"""Encode the project’s three original directional glyphs as vanilla map sprites."""

import struct
import zlib


GLYPHS = {
    "player": (
        "...##...",
        "...oo...",
        "..#oo#..",
        "..oooo..",
        ".#oooo#.",
        ".oo##oo.",
        ".##..##.",
        "........",
    ),
    "player_off_map": (
        "........",
        "...##...",
        "...oo...",
        "..#oo#..",
        "..oooo..",
        "..#..#..",
        "........",
        "........",
    ),
    "player_off_limits": (
        "........",
        "........",
        "...##...",
        "...oo...",
        "..#oo#..",
        "..#..#..",
        "........",
        "........",
    ),
}

PALETTE = {".": (0, 0, 0, 0), "#": (28, 33, 45, 245), "o": (247, 244, 228, 255)}
SPRITE_ROOT = "assets/minecraft/textures/map/decorations/"


def chunk(kind, data):
    """Wrap a PNG chunk payload with its big-endian length and CRC32 checksum."""
    return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))


def marker_files():
    """Yield deterministic RGBA PNG sprites for the three directional map markers."""
    for name, rows in GLYPHS.items():
        assert len(rows) == 8 and all(len(row) == 8 for row in rows)
        # Each scanline starts with filter byte 0; zlib level 9 keeps output stable.
        data = b"".join(b"\0" + bytes(component for pixel in row for component in PALETTE[pixel]) for row in rows)
        png = b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 8, 8, 8, 6, 0, 0, 0))
        png += chunk(b"IDAT", zlib.compress(data, 9)) + chunk(b"IEND", b"")
        yield SPRITE_ROOT + name + ".png", png
