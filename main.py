#!/usr/bin/env python3
"""news-image-20261204: a broadsheet front page summing up 4 December 2026.

Standard library only. The PNG is encoded by hand (zlib + struct) and all
text is drawn with a small 5x7 bitmap font defined below. No network, no
randomness, no timestamps, no files read: two runs are byte-identical.
"""

import os
import struct
import zlib

W, H = 1024, 1024

# ---------------------------------------------------------------- palette
PAPER = (250, 246, 236)
INK = (28, 28, 34)
RED = (178, 34, 34)
BLUE = (36, 84, 138)
SKY = (178, 214, 235)
SEA = (46, 110, 158)
SEA_DARK = (28, 78, 118)
SAND = (232, 214, 178)
GREY = (120, 116, 108)
LIGHT = (238, 232, 220)
ORANGE = (224, 122, 26)
YELLOW = (240, 196, 60)
GREEN = (46, 130, 74)
DARK_BLUE = (24, 52, 86)

# ---------------------------------------------------------------- 5x7 font
# Each glyph is 7 rows of 5 bits, written as strings of '0'/'1'.
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    'a': ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    'b': ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    'c': ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    'd': ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    'e': ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    'f': ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    'g': ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    'h': ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    'i': ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    'j': ("00010", "00000", "00110", "00010", "00010", "10010", "01100"),
    'k': ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    'l': ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    'm': ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    'n': ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    'o': ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    'p': ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    'q': ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    'r': ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    's': ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    't': ("01000", "01000", "11110", "01000", "01000", "01001", "00110"),
    'u': ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    'v': ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    'w': ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    'x': ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    'y': ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    'z': ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    ';': ("00000", "01100", "01100", "00000", "01100", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '$': ("00100", "01111", "10100", "01110", "00101", "11110", "00100"),
    '=': ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
}

# ---------------------------------------------------------------- canvas
px = bytearray(W * H * 3)
for _i in range(W * H):
    px[_i * 3:_i * 3 + 3] = bytes(PAPER)


def set_px(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i], px[i + 1], px[i + 2] = color


def fill_rect(x, y, w, h, color):
    x0, y0 = max(x, 0), max(y, 0)
    x1, y1 = min(x + w, W), min(y + h, H)
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = color


def hline(x, y, w, color, t=1):
    fill_rect(x, y, w, t, color)


def vline(x, y, h, color, t=1):
    fill_rect(x, y, t, h, color)


def border(x, y, w, h, color, t=1):
    hline(x, y, w, color, t)
    hline(x, y + h - t, w, color, t)
    vline(x, y, h, color, t)
    vline(x + w - t, y, h, color, t)


def circle(cx, cy, r, color):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) ** 2 + (yy - cy) ** 2 <= r * r:
                set_px(xx, yy, color)


def disc_outline(cx, cy, r, color, t=2):
    for yy in range(cy - r - t, cy + r + t + 1):
        for xx in range(cx - r - t, cx + r + t + 1):
            d = (xx - cx) ** 2 + (yy - cy) ** 2
            if (r - t) ** 2 <= d <= (r + t) ** 2:
                set_px(xx, yy, color)


def triangle(x0, y0, x1, y1, x2, y2, color):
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
                set_px(xx, yy, color)


def line(x0, y0, x1, y1, color, t=1):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for s in range(steps + 1):
        x = x0 + dx * s // steps
        y = y0 + dy * s // steps
        fill_rect(x - t // 2, y - t // 2, t, t, color)


# ---------------------------------------------------------------- text
def char_w(scale):
    return 6 * scale


def text_w(text, scale):
    return len(text) * char_w(scale) - scale


def draw_text(x, y, text, scale, color):
    cx = x
    for ch in text:
        glyph = FONT.get(ch, FONT['?'])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    fill_rect(cx + col * scale, y + row * scale,
                              scale, scale, color)
        cx += char_w(scale)
    return cx


def draw_text_centered(cx, y, text, scale, color):
    draw_text(cx - text_w(text, scale) // 2, y, text, scale, color)


def wrap(text, max_w, scale):
    """Greedy word wrap; returns a list of lines fitting max_w pixels."""
    lines, cur = [], ""
    for word in text.split(" "):
        trial = word if not cur else cur + " " + word
        if text_w(trial, scale) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def draw_para(x, y, text, max_w, scale, color, leading=None):
    if leading is None:
        leading = 7 * scale + 4
    for ln in wrap(text, max_w, scale):
        draw_text(x, y, ln, scale, color)
        y += leading
    return y


# ---------------------------------------------------------------- PNG encoder
def png_chunk(ctype, data):
    chunk = ctype + data
    return struct.pack(">I", len(data)) + chunk + struct.pack(
        ">I", zlib.crc32(chunk) & 0xFFFFFFFF)


def encode_png():
    raw = bytearray()
    for yy in range(H):
        raw.append(0)  # filter: none
        raw += px[yy * W * 3:(yy + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    out = bytearray(b"\x89PNG\r\n\x1a\n")
    out += png_chunk(b"IHDR", ihdr)
    out += png_chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    out += png_chunk(b"IEND", b"")
    return bytes(out)

# ---------------------------------------------------------------- story blocks
def story_block(x, y, w, kicker, headline, body, icon=None,
                 hscale=3, bscale=2, hlead=24, blead=16,
                 icon_h=46, kgap=20):
    """Kicker + headline + body; returns y just below the body."""
    if icon is not None:
        icon(x, y, w)
        y += icon_h
    draw_text(x, y, kicker, 2, RED)
    y += kgap
    y = draw_para(x, y, headline, w, hscale, INK, hlead)
    y += 6
    y = draw_para(x, y, body, w, bscale, INK, blead)
    return y


# ---------------------------------------------------------------- icons
def icon_sun_waves(x, y, w):
    cx = x + 24
    circle(cx, y + 14, 13, YELLOW)
    disc_outline(cx, y + 14, 13, ORANGE, 2)
    for dy, ww in ((30, 46), (36, 46)):
        hline(x + 2, y + dy, ww, BLUE, 3)
        hline(x + 8, y + dy + 3, ww - 16, BLUE, 2)


def icon_warning(x, y, w):
    cx = x + 24
    triangle(cx, y + 2, cx - 22, y + 40, cx + 22, y + 40, RED)
    draw_text(cx - 3, y + 20, "!", 2, PAPER)


def icon_parliament(x, y, w):
    cx = x + 24
    triangle(cx - 26, y + 14, cx, y + 2, cx + 26, y + 14, DARK_BLUE)
    fill_rect(cx - 24, y + 14, 48, 26, BLUE)
    for i in range(4):
        fill_rect(cx - 20 + i * 12, y + 18, 5, 18, PAPER)
    fill_rect(cx - 28, y + 40, 56, 4, DARK_BLUE)


def icon_document(x, y, w):
    cx = x + 24
    fill_rect(cx - 18, y + 2, 36, 40, PAPER)
    border(cx - 18, y + 2, 36, 40, INK, 2)
    for i in range(3):
        hline(cx - 12, y + 10 + i * 8, 24, GREY, 2)
    line(cx - 16, y + 4, cx + 16, y + 40, RED, 3)
    line(cx + 16, y + 4, cx - 16, y + 40, RED, 3)


# ---------------------------------------------------------------- lead scene
def draw_scene(x, y, w, h):
    # sky
    fill_rect(x, y, w, 92, SKY)
    circle(x + w - 40, y + 28, 20, YELLOW)
    fill_rect(x + 44, y + 18, 90, 14, PAPER)
    fill_rect(x + 84, y + 32, 60, 10, PAPER)
    fill_rect(x + w - 190, y + 12, 80, 12, PAPER)
    # sea
    fill_rect(x, y + 92, w, h - 92, SEA)
    hline(x + 20, y + 104, 180, (120, 170, 210), 3)
    hline(x + 300, y + 118, 220, (120, 170, 210), 3)
    hline(x + 60, y + 132, 140, (120, 170, 210), 2)
    # distant ship silhouette
    fill_rect(x + w - 100, y + 106, 90, 12, SEA_DARK)
    fill_rect(x + w - 70, y + 96, 20, 10, SEA_DARK)
    # tanker hull and cabin
    fill_rect(x + 74, y + 108, 240, 30, (150, 44, 44))
    fill_rect(x + 74, y + 108, 240, 5, (110, 30, 30))
    fill_rect(x + 264, y + 82, 64, 26, PAPER)
    border(x + 264, y + 82, 64, 26, INK, 2)
    for i in range(3):
        fill_rect(x + 272 + i * 20, y + 90, 12, 10, DARK_BLUE)
    fill_rect(x + 214, y + 80, 20, 28, INK)
    fill_rect(x + 214, y + 80, 20, 6, RED)
    circle(x + 218, y + 68, 8, GREY)
    circle(x + 206, y + 56, 6, GREY)
    # naval mine
    mx, my = x + 414, y + 122
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (-1, -1), (1, -1), (-1, 1)):
        line(mx, my, mx + dx * 16, my + dy * 16, INK, 2)
    circle(mx, my, 10, INK)
    circle(mx - 3, my - 3, 3, GREY)
    # explosion
    ex, ey = x + 484, y + 82
    circle(ex, ey, 26, ORANGE)
    circle(ex, ey, 16, YELLOW)
    circle(ex, ey, 8, RED)
    for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1),
                   (1, 1), (-1, -1), (1, -1), (-1, 1)):
        line(ex + dx * 20, ey + dy * 20, ex + dx * 32, ey + dy * 32,
             ORANGE, 3)
    # foam at the waterline
    fill_rect(x + 80, y + 138, 60, 4, PAPER)
    fill_rect(x + 300, y + 138, 40, 4, PAPER)


# ---------------------------------------------------------------- page
def draw_page():
    border(16, 16, 992, 992, INK, 3)

    # ---- header
    draw_text_centered(512, 34, "THE WORLD IN ONE PAGE", 5, INK)
    draw_text(28, 88, "EST. 2026", 2, GREY)
    draw_text(1024 - 28 - text_w("ONE PAGE ONLY", 2), 88,
              "ONE PAGE ONLY", 2, GREY)
    draw_text_centered(512, 82, "FRIDAY 4 DECEMBER 2026", 3, RED)
    hline(28, 116, 968, INK, 2)
    hline(28, 121, 968, INK, 1)

    # ---- lead story (left, big)
    border(28, 132, 608, 428, INK, 2)
    draw_scene(36, 140, 592, 150)
    draw_text(40, 302, "STRAIT OF HORMUZ - LEAD STORY", 2, RED)
    draw_text(40, 326, "THREE MORE TANKERS", 4, INK)
    draw_text(40, 362, "HIT BY NAVAL MINES", 4, INK)
    hline(40, 398, 584, INK, 2)
    draw_para(40, 412,
              "Iran's Revolutionary Guards said three tankers were "
              "struck by naval mines overnight. Tehran says no "
              "exceptions on its conditions to reopen the strait. "
              "Trump said further strikes on Iran would make sense.",
              584, 2, INK, 18)
    hline(40, 516, 584, GREY, 1)
    draw_text(40, 528, "Reported overnight, 4 December 2026.", 2, GREY)

    # ---- right column: three stories
    rx, rw = 660, 336
    vline(648, 132, 428, INK, 2)
    y = 132
    y = story_block(rx, y + 6, rw, "TECH - MARKETS",
                    "NVIDIA SHARES FALL",
                    "CEO Jensen Huang told the US Senate that Nvidia "
                    "chips are being smuggled to China.")
    hline(rx, y + 8, rw, INK, 1)
    y = story_block(rx, y + 18, rw, "RUSSIA",
                    "FIRE AT SAROV NUCLEAR CENTRE",
                    "Five people were killed in a fire at Russia's "
                    "Sarov nuclear weapons research centre.")
    hline(rx, y + 8, rw, INK, 1)
    y = story_block(rx, y + 18, rw, "UNITED STATES",
                    "US ECONOMY SHED 6,000 JOBS",
                    "The US economy lost 6,000 jobs in November, far "
                    "below the forecast gain of about 90,000.")

    # ---- middle band: four stories
    hline(28, 574, 968, INK, 2)
    cols = [(28, icon_sun_waves), (274, icon_warning),
            (520, icon_parliament), (766, icon_document)]
    stories = [
        ("CLIMATE", "STRONGEST EL NINO ON RECORD",
         "The UN weather agency says this is the strongest El Nino "
         "since 1950."),
        ("INDONESIA", "PAPUA RIOTS KILL AT LEAST 62",
         "Riots in Papua, Indonesia, killed at least 62 people; "
         "thousands displaced."),
        ("ISRAEL", "EISENKOT TO PRESENT NEW GOVERNMENT",
         "Eisenkot to present a new government next week, without "
         "Netanyahu."),
        ("UK - FRANCE - RUSSIA", "KREMLIN'S FAKE CALL",
         "Kremlin circulated a purported Burnham-Macron transcript, "
         "denounced as fake; Russia summoned both ambassadors."),
    ]
    for (cx, icon), (kicker, headline, body) in zip(cols, stories):
        story_block(cx, 578, 230, kicker, headline, body, icon=icon,
                    hlead=22, blead=15, kgap=18)
    for sx in (266, 512, 758):
        vline(sx, 582, 210, GREY, 1)

    # ---- bottom strip: two stories
    hline(28, 808, 968, INK, 2)
    border(28, 820, 472, 140, INK, 2)
    story_block(44, 828, 440, "VENEZUELA",
                "GONZALEZ BACK IN CARACAS",
                "Venezuela opposition leader Edmundo Gonzalez returned "
                "to Caracas after 27 months in exile.",
                hlead=22, blead=15, kgap=18)
    border(524, 820, 472, 140, INK, 2)
    story_block(540, 828, 440, "SENEGAL - EUROPE",
                "BOAT TRAGEDY OFF SENEGAL",
                "100+ migrants dead or missing off Senegal. The EU "
                "released 1.79bn euros for Ukraine's defence as "
                "Russia stepped up strikes on Kyiv.",
                hlead=22, blead=15, kgap=18)

    # ---- footer
    hline(28, 970, 968, INK, 2)
    draw_text_centered(
        512, 978,
        "All ten stories were reported on Friday 4 December 2026.",
        2, GREY)


def main():
    draw_page()
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(encode_png())


if __name__ == "__main__":
    main()
