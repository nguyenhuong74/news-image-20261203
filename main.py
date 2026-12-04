#!/usr/bin/env python3
"""Draw a one-page newspaper front page for Thursday 3 December 2026.

Standard library only. The PNG encoder, bitmap font, shapes and icons are
all defined in this file; output is deterministic.
"""
import os
import struct
import zlib

W = 1024
H = 1024
PIX = bytearray(W * H * 3)

CREAM = (247, 242, 230)
PAPER = (255, 253, 247)
INK = (24, 28, 38)
NAVY = (18, 42, 78)
RED = (178, 34, 42)
ORANGE = (222, 112, 28)
TEAL = (12, 116, 120)
GOLD = (196, 138, 20)
GREEN = (38, 122, 66)
PURPLE = (94, 58, 140)
BROWN = (122, 74, 38)
GREY = (96, 102, 112)
LIGHT = (232, 226, 210)
WHITE = (255, 255, 255)
SKY = (174, 214, 235)
SEA = (38, 112, 160)


def put(x, y, colour):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        PIX[i:i + 3] = bytes(colour)


def rect(x, y, w, h, colour):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    row = bytes(colour) * max(0, x1 - x0)
    for yy in range(y0, y1):
        i = (yy * W + x0) * 3
        PIX[i:i + len(row)] = row


def frame(x, y, w, h, colour, t=3):
    rect(x, y, w, t, colour)
    rect(x, y + h - t, w, t, colour)
    rect(x, y, t, h, colour)
    rect(x + w - t, y, t, h, colour)


def circle(cx, cy, r, colour):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                put(xx, yy, colour)


def ring(cx, cy, r, colour, t=4):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            d2 = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 < d2 <= r * r:
                put(xx, yy, colour)


def line(x0, y0, x1, y1, colour, t=3):
    steps = max(abs(x1 - x0), abs(y1 - y0), 1)
    for s in range(steps + 1):
        x = round(x0 + (x1 - x0) * s / steps)
        y = round(y0 + (y1 - y0) * s / steps)
        rect(x - t // 2, y - t // 2, t, t, colour)


def tri(x0, y0, x1, y1, x2, y2, colour):
    minx, maxx = min(x0, x1, x2), max(x0, x1, x2)
    miny, maxy = min(y0, y1, y2), max(y0, y1, y2)
    den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
    if den == 0:
        return
    for yy in range(miny, maxy + 1):
        for xx in range(minx, maxx + 1):
            a = ((y1 - y2) * (xx - x2) + (x2 - x1) * (yy - y2)) / den
            b = ((y2 - y0) * (xx - x2) + (x0 - x2) * (yy - y2)) / den
            c = 1 - a - b
            if a >= 0 and b >= 0 and c >= 0:
                put(xx, yy, colour)


# Tiny 5x7 bitmap font, drawn for this entry. Rows are top to bottom.
FONT = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
}

FONT.update({
    "N": ["#...#", "##..#", "##..#", "#.#.#", "#..##", "#..##", "#...#"],
    "O": [".###.", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "P": ["####.", "#...#", "#...#", "####.", "#....", "#....", "#...."],
    "Q": [".###.", "#...#", "#...#", "#...#", "#.#.#", "#..#.", ".##.#"],
    "R": ["####.", "#...#", "#...#", "####.", "#.#..", "#..#.", "#...#"],
    "S": [".####", "#....", "#....", ".###.", "....#", "....#", "####."],
    "T": ["#####", "..#..", "..#..", "..#..", "..#..", "..#..", "..#.."],
    "U": ["#...#", "#...#", "#...#", "#...#", "#...#", "#...#", ".###."],
    "V": ["#...#", "#...#", "#...#", "#...#", "#...#", ".#.#.", "..#.."],
    "W": ["#...#", "#...#", "#...#", "#.#.#", "#.#.#", "##.##", "#...#"],
    "X": ["#...#", ".#.#.", "..#..", "..#..", "..#..", ".#.#.", "#...#"],
    "Y": ["#...#", "#...#", ".#.#.", "..#..", "..#..", "..#..", "..#.."],
    "Z": ["#####", "....#", "...#.", "..#..", ".#...", "#....", "#####"],
    "0": [".###.", "#..##", "#.#.#", "##..#", "#...#", "#...#", ".###."],
    "1": ["..#..", ".##..", "..#..", "..#..", "..#..", "..#..", "#####"],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["#####", "...#.", "..#..", "...#.", "....#", "#...#", ".###."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": ["....."] * 7,
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "'": ["..#..", "..#..", ".#...", ".....", ".....", ".....", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "%": ["##..#", "##.#.", "....#", "...#.", "..#..", ".#.##", "#..##"],
    "$": ["..#..", ".####", "#.#..", ".###.", "..#.#", "####.", "..#.."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "(": ["...#.", "..#..", ".#...", ".#...", ".#...", "..#..", "...#."],
    ")": [".#...", "..#..", "...#.", "...#.", "...#.", "..#..", ".#..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
})


def text_width(s, scale):
    return len(s) * 6 * scale - scale if s else 0


def draw_text(x, y, s, scale, colour, bold=False):
    cx = x
    for ch in s.upper():
        glyph = FONT.get(ch, FONT["?"])
        for ry, row in enumerate(glyph):
            for rx, cell in enumerate(row):
                if cell == "#":
                    rect(cx + rx * scale, y + ry * scale, scale, scale, colour)
                    if bold:
                        rect(cx + rx * scale + max(1, scale // 2),
                             y + ry * scale, scale, scale, colour)
        cx += 6 * scale
    return cx


def draw_centred(y, s, scale, colour, bold=False):
    x = (W - text_width(s, scale)) // 2
    draw_text(x, y, s, scale, colour, bold)


def icon_kyiv(x, y):
    rect(x + 8, y + 34, 62, 66, GREY)
    rect(x + 8, y + 26, 62, 10, NAVY)
    for wy in (46, 62, 78):
        for wx in (18, 34, 50):
            rect(x + wx, y + wy, 9, 9, SKY)
    # Blast star at the roof corner.
    cx, cy = x + 82, y + 28
    for dx, dy in ((0, -24), (17, -17), (24, 0), (17, 17),
                   (0, 24), (-17, 17), (-24, 0), (-17, -17)):
        line(cx, cy, cx + dx, cy + dy, ORANGE, 7)
    circle(cx, cy, 13, RED)
    circle(cx, cy, 6, GOLD)


def icon_tanker(x, y):
    rect(x + 4, y + 84, 104, 16, SEA)
    for wx in range(8, 104, 24):
        line(x + wx, y + 92, x + wx + 12, y + 92, WHITE, 3)
    tri(x + 12, y + 58, x + 96, y + 58, x + 82, y + 84, INK)
    rect(x + 12, y + 58, 84, 8, INK)
    rect(x + 66, y + 34, 22, 24, WHITE)
    frame(x + 66, y + 34, 22, 24, INK, 3)
    rect(x + 22, y + 46, 36, 12, RED)
    # Flame above the deck.
    tri(x + 38, y + 6, x + 24, y + 42, x + 54, y + 42, ORANGE)
    tri(x + 39, y + 20, x + 31, y + 42, x + 48, y + 42, GOLD)
    circle(x + 92, y + 96, 7, INK)  # sea mine hint in the water


def icon_bitcoin(x, y):
    circle(x + 42, y + 46, 36, GOLD)
    ring(x + 42, y + 46, 36, BROWN, 5)
    draw_text(x + 28, y + 28, "B", 5, WHITE, bold=True)
    # Falling chart arrow.
    line(x + 58, y + 18, x + 78, y + 44, RED, 7)
    line(x + 78, y + 44, x + 96, y + 38, RED, 7)
    line(x + 96, y + 38, x + 104, y + 72, RED, 7)
    tri(x + 92, y + 58, x + 112, y + 62, x + 102, y + 82, RED)


def icon_chip(x, y):
    for px in range(28, 84, 14):
        rect(x + px, y + 8, 6, 18, GREY)
        rect(x + px, y + 84, 6, 18, GREY)
    for py in range(28, 84, 14):
        rect(x + 8, y + py, 18, 6, GREY)
        rect(x + 84, y + py, 18, 6, GREY)
    rect(x + 26, y + 26, 58, 58, TEAL)
    frame(x + 26, y + 26, 58, 58, INK, 4)
    rect(x + 42, y + 42, 26, 26, SKY)
    draw_text(x + 47, y + 47, "?", 3, INK, bold=True)


def icon_elnino(x, y):
    circle(x + 34, y + 32, 20, ORANGE)
    ring(x + 34, y + 32, 20, RED, 4)
    for dx, dy in ((0, -30), (21, -21), (30, 0), (-21, -21), (-30, 0)):
        line(x + 34, y + 32, x + 34 + dx, y + 32 + dy, GOLD, 5)
    # Big ocean wave.
    rect(x + 4, y + 76, 104, 24, SEA)
    circle(x + 72, y + 62, 26, SEA)
    circle(x + 72, y + 62, 15, SKY)
    circle(x + 82, y + 54, 12, SEA)
    for wx in range(10, 104, 24):
        line(x + wx, y + 88, x + wx + 12, y + 88, WHITE, 3)


def icon_nepal(x, y):
    tri(x + 8, y + 52, x + 34, y + 24, x + 60, y + 52, BROWN)
    rect(x + 16, y + 52, 36, 34, PAPER)
    frame(x + 16, y + 52, 36, 34, INK, 3)
    rect(x + 29, y + 64, 10, 22, NAVY)
    tri(x + 58, y + 58, x + 80, y + 36, x + 102, y + 58, RED)
    rect(x + 64, y + 58, 32, 28, LIGHT)
    frame(x + 64, y + 58, 32, 28, INK, 3)
    rect(x + 2, y + 82, 108, 20, SEA)
    for wx in range(8, 104, 24):
        line(x + wx, y + 92, x + wx + 12, y + 92, WHITE, 3)


STORIES = [
    ("KYIV STRIKE", RED, icon_kyiv,
     ["RUSSIAN STRIKE ON", "SHOPPING CENTRE",
      "AT LEAST 4 KILLED", "MAYOR KLITSCHKO"]),
    ("HORMUZ TANKER", ORANGE, icon_tanker,
     ["OIL TANKER HIT", "SEA MINE, FIRE",
      "LEAVING STRAIT", "IRGC NAVY SAID"]),
    ("BITCOIN FALLS", GOLD, icon_bitcoin,
     ["DOWN NEARLY 14%", "BELOW $55,000",
      "TO ABOUT $50.9K", "IN ONE DAY"]),
    ("NVIDIA GRILLED", TEAL, icon_chip,
     ["CEO JENSEN HUANG", "SENATE BANKING",
      "COMMITTEE: CHINA", "CHIP SECURITY"]),
    ("EL NINO WARNING", GREEN, icon_elnino,
     ["WMO: NEAR 100%", "POWERFUL EL NINO",
      "THROUGH MAR 2027", "EXTREME WEATHER"]),
    ("NEPAL FLOODS", PURPLE, icon_nepal,
     ["NEARLY 4,000", "MISSING SINCE AUG",
      "FLOODS: DECLARED", "LEGALLY DEAD"]),
]

BRIEFS = [
    "ISRAEL: EISENKOT NEAR FORMING GOVERNMENT",
    "RIYADH: HOUTHI MISSILE DEBRIS HIT TOWER, 4 HURT",
    "FRANCE: HOTTEST YEAR ON RECORD IN 2026",
    "NOBEL: PEACE PRIZE COMMITTEE HEAD REMOVED",
]


def panel(x, y, w, h, title, colour, icon, lines):
    rect(x, y, w, h, PAPER)
    rect(x, y, w, 48, colour)
    frame(x, y, w, h, INK, 3)
    draw_text(x + 16, y + 10, title, 4, WHITE, bold=True)
    icon(x + 12, y + 78)
    ty = y + 76
    for ln in lines:
        draw_text(x + 140, ty, ln, 3, INK, bold=True)
        ty += 37


def render():
    rect(0, 0, W, H, CREAM)
    rect(0, 0, W, 12, RED)
    draw_centred(28, "THE WORLD IN ONE PAGE", 7, NAVY, bold=True)
    rect(24, 92, W - 48, 48, NAVY)
    draw_centred(102, "THURSDAY 3 DECEMBER 2026", 4, WHITE, bold=True)
    # Six story panels, two columns by three rows.
    pw, ph, gap = 482, 228, 12
    for idx, (title, colour, icon, lines) in enumerate(STORIES):
        px = 24 + (idx % 2) * (pw + gap)
        py = 152 + (idx // 2) * (ph + gap)
        panel(px, py, pw, ph, title, colour, icon, lines)
    # Briefs strip.
    by = 876
    rect(24, by, W - 48, 124, NAVY)
    frame(24, by, W - 48, 124, INK, 3)
    rect(24, by, 10, 124, RED)
    draw_text(48, by + 46, "BRIEFS", 3, GOLD, bold=True)
    ty = by + 18
    for ln in BRIEFS:
        draw_text(196, ty, ln, 2, WHITE, bold=True)
        ty += 24


def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data
            + struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    stride = W * 3
    for yy in range(H):
        raw.append(0)
        raw += PIX[yy * stride:(yy + 1) * stride]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9))
            + chunk(b"IEND", b""))


def main():
    render()
    out_dir = os.environ.get("OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "entry.png"), "wb") as fh:
        fh.write(png_bytes())


if __name__ == "__main__":
    main()
