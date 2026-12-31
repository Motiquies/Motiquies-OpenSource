"""Small media-free model study. One device per control. No desktop capture, no audio."""

import quiet
import subprocess
import sys
from pathlib import Path
import math
from controls import mouse
from pen import surface, white, gate, line, grad, dot, alpha, curve, box

W, H = 1280, 720
COUNT = 360
ACCENT = 0xFF0F9EAA
DARK = 0xFF1B3858


def render(c, i):
    t = i / 60
    c.drawPaint(grad(0, 0, W, H, 0xFFF9FCFF, 0xFFE8F4FC, 0xFFF8FFFE))
    q = gate(t, 0, 0.75)
    wave = math.sin(t * 1.3)
    curve(c, [(-20, 516), (370, 440, 753, 160 + wave * 25, 1305, 202)], 0xFFD9EBF6, 106, q)
    curve(c, [(-20, 537), (430, 470, 862, 225 + wave * 25, 1305, 234)], white, 3, q)
    for n, (side, onset) in enumerate([("left", 1.02), ("right", 2.29), ("wheel", 3.57)]):
        x = 254 + 386 * n
        local = t - onset
        entry = gate(t, 0.05 + n * 0.10, 0.73 + n * 0.10)
        emphasis = gate(local, -0.24, 0.1) * (
            1 - gate(local, 1.02 if n == 2 else 0.78, 1.48 if n == 2 else 1.17)
        )
        c.save()
        c.translate(0, (1 - entry) * 52)
        c.saveLayerAlpha(None, int(255 * entry))
        for r in range(7, 0, -1):
            box(c, x - 166 - r * 1.25, 95 - r, 332 + 2 * r * 1.25, 548 + r * 2, 42, 0x03173C53)
        box(c, x - 166, 87, 332, 548, 41, 0xFFFBFDFF)
        curve(c, [(x - 78, 140), (x + 78, 140)], 0xFFDDEAF3, 6)
        if emphasis > 0:
            curve(c, [(x - 78, 140), (x + 78, 140)], ACCENT, 6, emphasis)
        mouse(
            c,
            x,
            355,
            238,
            side,
            local,
            (0.22, 0.6) if n == 0 else (0.39,),
            gate(local, 0, 1.16) * 1.03,
            0,
            label=False,
        )
        for j in range(3):
            dot(c, x - 25 + 25 * j, 579, 6 if j == n else 4, ACCENT if j == n else 0xFFCCDFED)
        c.restore()
        c.restore()
    y = 673
    line(c, (87, y), (1193, y), 0xFFD0E3F2, 2.6)
    line(c, (87, y), (1193, y), DARK, 2.6, i / (COUNT - 1))
    dot(c, 87 + 1106 * i / (COUNT - 1), y, 6, ACCENT)
    c.drawColor(alpha(white, 1 - gate(t, 0, 0.28) + gate(t, 5.45, 5.98)))


def main(dest):
    b, s, c = surface(W, H)
    args = [
        "ffmpeg",
        "-nostdin",
        "-v",
        "error",
        "-n",
        "-f",
        "rawvideo",
        "-pixel_format",
        "bgra",
        "-video_size",
        f"{W}x{H}",
        "-framerate",
        "60",
        "-i",
        "pipe:0",
        "-an",
        "-filter_threads",
        "1",
        "-pix_fmt",
        "yuv420p",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-threads",
        "2",
        "-movflags",
        "+faststart",
        dest,
    ]
    with subprocess.Popen(args, stdin=subprocess.PIPE) as process:
        for frame in range(COUNT):
            render(c, frame)
            process.stdin.write(b.data)
        process.stdin.close()
        if process.wait():
            raise RuntimeError("Preview encoding failed")
    print("Rendered", dest)


if __name__ == "__main__":
    main(Path(sys.argv[1]))
