import os
import struct
import zlib

W = 1024
H = 1024

PAPER = (246, 242, 232)
INK = (22, 26, 40)
NAVY = (16, 28, 54)
RED = (178, 34, 52)
TEAL = (0, 108, 108)
GOLD = (198, 152, 44)
MUTED = (96, 100, 114)
CARD = (255, 253, 247)
LINE = (206, 198, 178)
WHITE = (255, 255, 255)

GLYPHS = {
    "A": [".###.", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "B": ["####.", "#...#", "#...#", "####.", "#...#", "#...#", "####."],
    "C": [".####", "#....", "#....", "#....", "#....", "#....", ".####"],
    "D": ["####.", "#...#", "#...#", "#...#", "#...#", "#...#", "####."],
    "E": ["#####", "#....", "#....", "####.", "#....", "#....", "#####"],
    "F": ["#####", "#....", "#....", "####.", "#....", "#....", "#...."],
    "G": [".####", "#....", "#....", "#.###", "#...#", "#...#", ".###."],
    "H": ["#...#", "#...#", "#...#", "#####", "#...#", "#...#", "#...#"],
    "I": [".###.", "..#..", "..#..", "..#..", "..#..", "..#..", ".###."],
    "J": ["..###", "...#.", "...#.", "...#.", "...#.", "#..#.", ".##.."],
    "K": ["#...#", "#..#.", "#.#..", "##...", "#.#..", "#..#.", "#...#"],
    "L": ["#....", "#....", "#....", "#....", "#....", "#....", "#####"],
    "M": ["#...#", "##.##", "#.#.#", "#.#.#", "#...#", "#...#", "#...#"],
    "N": ["#...#", "##..#", "#.#.#", "#..##", "#...#", "#...#", "#...#"],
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
    "1": ["..#..", ".##..", "#.#..", "..#..", "..#..", "..#..", ".###."],
    "2": [".###.", "#...#", "....#", "...#.", "..#..", ".#...", "#####"],
    "3": ["####.", "....#", "....#", ".###.", "....#", "....#", "####."],
    "4": ["...#.", "..##.", ".#.#.", "#..#.", "#####", "...#.", "...#."],
    "5": ["#####", "#....", "####.", "....#", "....#", "#...#", ".###."],
    "6": [".###.", "#....", "#....", "####.", "#...#", "#...#", ".###."],
    "7": ["#####", "....#", "...#.", "..#..", "..#..", "..#..", "..#.."],
    "8": [".###.", "#...#", "#...#", ".###.", "#...#", "#...#", ".###."],
    "9": [".###.", "#...#", "#...#", ".####", "....#", "....#", ".###."],
    " ": [".....", ".....", ".....", ".....", ".....", ".....", "....."],
    ".": [".....", ".....", ".....", ".....", ".....", ".##..", ".##.."],
    ",": [".....", ".....", ".....", ".....", ".##..", ".##..", ".#..."],
    ":": [".....", ".##..", ".##..", ".....", ".##..", ".##..", "....."],
    "-": [".....", ".....", ".....", "#####", ".....", ".....", "....."],
    "/": ["....#", "....#", "...#.", "..#..", ".#...", "#....", "#...."],
    "'": [".##..", ".##..", ".#...", ".....", ".....", ".....", "....."],
    "+": [".....", "..#..", "..#..", "#####", "..#..", "..#..", "....."],
    "%": ["##..#", "##.#.", "...#.", "..#..", ".#...", ".#.##", "#..##"],
    "(": ["...##", "..#..", ".#...", ".#...", ".#...", "..#..", "...##"],
    ")": ["##...", "..#..", "...#.", "...#.", "...#.", "..#..", "##..."],
    "&": [".##..", "#..#.", "#.#..", ".#...", "#.#.#", "#..#.", ".##.#"],
    "!": ["..#..", "..#..", "..#..", "..#..", "..#..", ".....", "..#.."],
    "?": [".###.", "#...#", "....#", "...#.", "..#..", ".....", "..#.."],
    "=": [".....", ".....", "#####", ".....", "#####", ".....", "....."],
}

px = bytearray(W * H * 3)


def put(x, y, color):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        px[i] = color[0]
        px[i + 1] = color[1]
        px[i + 2] = color[2]


def rect(x0, y0, x1, y1, color):
    x0 = max(0, x0)
    y0 = max(0, y0)
    x1 = min(W, x1)
    y1 = min(H, y1)
    for y in range(y0, y1):
        base = (y * W + x0) * 3
        for x in range(x0, x1):
            i = base + (x - x0) * 3
            px[i] = color[0]
            px[i + 1] = color[1]
            px[i + 2] = color[2]


def frame(x0, y0, x1, y1, color, t=2):
    rect(x0, y0, x1, y0 + t, color)
    rect(x0, y1 - t, x1, y1, color)
    rect(x0, y0, x0 + t, y1, color)
    rect(x1 - t, y0, x1, y1, color)


def disc(cx, cy, r, color):
    for y in range(cy - r, cy + r + 1):
        for x in range(cx - r, cx + r + 1):
            if (x - cx) * (x - cx) + (y - cy) * (y - cy) <= r * r:
                put(x, y, color)


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, color):
    cx = x
    for ch in s.upper():
        glyph = GLYPHS.get(ch, GLYPHS["?"])
        for row in range(7):
            line = glyph[row]
            for col in range(5):
                if line[col] == "#":
                    rect(cx + col * scale, y + row * scale,
                         cx + col * scale + scale, y + row * scale + scale, color)
        cx += 6 * scale
    return cx


def draw_center(y, s, scale, color):
    draw_text((W - text_w(s, scale)) // 2, y, s, scale, color)


def wrap(s, max_chars):
    words = s.split()
    lines = []
    cur = ""
    for word in words:
        trial = word if not cur else cur + " " + word
        if len(trial) <= max_chars:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def icon(kind, x, y, color):
    if kind == 0:
        frame(x, y, x + 34, y + 26, color, 3)
        rect(x + 8, y + 8, x + 12, y + 18, color)
        rect(x + 22, y + 8, x + 26, y + 18, color)
    elif kind == 1:
        rect(x + 14, y, x + 20, y + 30, color)
        rect(x, y + 12, x + 34, y + 18, color)
        disc(x + 17, y + 15, 5, color)
    elif kind == 2:
        for i in range(5):
            rect(x + i * 7, y + 22 - i * 4, x + i * 7 + 4, y + 26, color)
    elif kind == 3:
        disc(x + 17, y + 15, 13, color)
        disc(x + 17, y + 15, 7, PAPER)
        rect(x + 15, y + 2, x + 19, y + 28, color)
    elif kind == 4:
        rect(x, y + 20, x + 34, y + 26, color)
        disc(x + 10, y + 20, 6, color)
        disc(x + 26, y + 20, 6, color)
        rect(x + 12, y + 6, x + 24, y + 20, color)
    elif kind == 5:
        frame(x + 4, y + 2, x + 30, y + 28, color, 3)
        rect(x + 4, y + 12, x + 30, y + 16, color)
    elif kind == 6:
        rect(x + 4, y + 18, x + 10, y + 26, color)
        rect(x + 14, y + 10, x + 20, y + 26, color)
        rect(x + 24, y + 2, x + 30, y + 26, color)
    elif kind == 7:
        disc(x + 17, y + 10, 7, color)
        rect(x + 6, y + 18, x + 28, y + 28, color)
    else:
        for r in range(4):
            for c in range(4):
                if (r + c) % 2 == 0:
                    rect(x + c * 8, y + r * 7, x + c * 8 + 8, y + r * 7 + 7, color)


HEROES = [
    ("GAMBIA COUNTS VOTES, RACE OPEN", "IEC - COUNTING", 0),
    ("UKRAINE DRONES HIT TVER PLANT", "KYIV INDEPENDENT - REPORTED", 1),
    ("JAPAN QUAKE 5.7, 22 INJURED", "JMA - REPORTED", 2),
    ("EU SEEKS 12.1B EUR DEFENCE LOANS", "EU COMMISSION - REPORTED", 3),
    ("F1 FINALE: HADJAR ON POLE", "FIA - TODAY 13:00 UTC", 4),
    ("DOHA FORUM DAY TWO", "DOHA FORUM - TODAY", 5),
    ("BITCOIN 42,958 USD, -3.7%", "BINANCE DATA - REPORTED", 6),
    ("PRABOWO ACCUSES EX-POLICE CHIEF", "SUNDAY SPEECH - REPORTED", 7),
    ("CHESS GAME 10: SINDAROV LEADS", "CHESS.COM - TODAY", 8),
]

ALSO = [
    ("BARRICK HALTS REKO DIQ WORK", "COMPANY - REPORTED"),
    ("TAIWAN PREMIER BLOCKS BILL", "LTN - REPORTED"),
    ("CHINA SATELLITE TEST OUT", "REUTERS - REPORTED"),
    ("OPENAI + ANTHROPIC FLAG CRYPTO", "VERGE - REPORTED"),
    ("US DEMOCRATS SEEK LEVERAGE", "AP - REPORTED"),
    ("FOREIGN EXECS CHINA FEARS", "REUTERS - REPORTED"),
    ("PHILIPPINES VP: 16-VOTE LINE", "PHIL STAR - REPORTED"),
    ("CHINA WATER CANNON VS CG", "PHIL STAR - REPORTED"),
    ("UK MET PROBE INTO LETBY DOCTOR", "SUNDAY PAPERS - REPORTED"),
    ("MI6 WARNS AI COULD SPEED WMD", "INDEPENDENT - REPORTED"),
    ("BANGLADESH: 5 MEASLES DEATHS", "DMV - REPORTED"),
    ("BOTSWANA: 41 ELEPHANTS DIE", "DMV - REPORTED"),
    ("MALAYSIA LEAKED SPM DEBATE", "NST - REPORTED"),
    ("ADELAIDE ACTIVIST BRAKES CUT", "SUNDAY MAIL - REPORTED"),
    ("KENYA: RUTO ELEVATES MUDAVADI", "SUNDAY NATION - REPORTED"),
    ("CHAMELEONE FUNERAL, KAMPALA", "MWANANCHI - TODAY"),
    ("INDIA: 879,234 SIT UPPSC EXAM", "PTI - TODAY"),
    ("LADAKH COUNCIL VOTES COUNTED", "PTI - TODAY"),
    ("MODI IN MADURAI", "PTI - TODAY"),
    ("POLICE CHIEFS MEET ENDS", "PTI - TODAY"),
    ("TOTTENHAM V ARSENAL", "PREMIER LEAGUE - TODAY"),
    ("NEWCASTLE V SUNDERLAND", "PREMIER LEAGUE - TODAY"),
    ("ATHLETIC V REAL MADRID", "LALIGA - TODAY"),
    ("SCHALKE V DORTMUND", "BUNDESLIGA - TODAY"),
    ("JUVENTUS V UDINESE", "SERIE A - TODAY"),
    ("AC MILAN V PARMA", "SERIE A - TODAY"),
    ("VENEZUELA OPPOSITION RALLY", "REPORTED - TODAY"),
    ("ATLETICO V REAL BETIS", "LALIGA - TODAY"),
    ("BEAVER CREEK GIANT SLALOM", "REUTERS - TODAY"),
    ("JINGLE BELL BALL NIGHT TWO", "CAPITAL - TODAY"),
    ("GHANA DJ AWARDS: MASTER QUE", "GHANAWEB - REPORTED"),
    ("RUTO MT KENYA TOUR ROLLS ON", "STANDARD - TODAY"),
    ("DOHA: YEMEN SESSION", "DOHA FORUM - TODAY"),
    ("DOHA: UN LIBYA ENVOY TALKS", "DOHA FORUM - TODAY"),
    ("DOHA: FOOD INFLATION PANEL", "DOHA FORUM - TODAY"),
    ("F1: ANTONELLI CROWNED TODAY", "FIA - TODAY"),
]

MAP = [
    "......####..................##########......................",
    "....########......######################....####............",
    "...##########....########################..######...........",
    "....########......####################......####....##......",
    ".....######........##################........##.....####....",
    "......####..........################..........#.....##.....",
    ".......###...........##############.................##.....",
    "........##............############.........................",
    "........##.............##########..........####............",
    ".......###..............########...........######..........",
    "......####...............######.............####...........",
    ".....#####................####...............##............",
    "....######.................##...............................",
    "....#####...................................................",
    "...####.....................................................",
    "...###......................................................",
]

PINS = [(29, 9), (37, 2), (53, 3), (30, 2), (40, 7), (38, 5), (16, 4), (49, 11), (44, 7)]


def build():
    rect(0, 0, W, H, PAPER)
    rect(0, 0, W, 124, NAVY)
    rect(0, 124, W, 130, RED)
    draw_center(14, "THE WORLD IN ONE DAY", 2, GOLD)
    draw_center(36, "SUNDAY 6 DECEMBER 2026", 5, WHITE)
    draw_center(92, "45 AUDITED STORIES - SOURCES + STATUS ON EVERY STORY", 2, WHITE)

    rect(16, 140, W - 16, 186, CARD)
    frame(16, 140, W - 16, 186, LINE, 2)
    draw_center(152, "GAMBIA COUNTS - JAPAN QUAKE - F1 FINALE TODAY", 2, RED)

    stats = [("45", "STORIES"), ("6", "CONTINENTS"), ("14", "REGIONS"),
             ("18", "FIELDS"), ("9", "PICTURED"), ("0", "YESTERDAY")]
    sw = (W - 32) // 6
    for i, (num, label) in enumerate(stats):
        x = 16 + i * sw
        rect(x, 194, x + sw - 6, 238, NAVY if i % 2 == 0 else TEAL)
        draw_text(x + 10, 200, num, 3, WHITE)
        draw_text(x + 10, 224, label, 1, WHITE)

    gx, gy = 16, 248
    cw = (W - 32 - 16) // 3
    ch = 100
    for idx, (head, tag, kind) in enumerate(HEROES):
        col = idx % 3
        row = idx // 3
        x = gx + col * (cw + 8)
        y = gy + row * (ch + 8)
        rect(x, y, x + cw, y + ch, CARD)
        frame(x, y, x + cw, y + ch, LINE, 2)
        disc(x + 24, y + 24, 15, RED)
        num = str(idx + 1)
        draw_text(x + 24 - text_w(num, 2) // 2, y + 18, num, 2, WHITE)
        icon(kind, x + cw - 46, y + 10, TEAL)
        lines = wrap(head, 24)[:3]
        for li, line in enumerate(lines):
            draw_text(x + 10, y + 48 + li * 17, line, 2, INK)
        draw_text(x + 10, y + ch - 16, tag, 1, MUTED)

    my = gy + 3 * (ch + 8) + 2
    rect(16, my, W - 16, my + 104, NAVY)
    draw_text(26, my + 8, "WHERE THE 9 PICTURED STORIES HAPPENED", 1, GOLD)
    cell = 7
    ox = 26
    oy = my + 24
    for r, row in enumerate(MAP):
        for c, ch2 in enumerate(row):
            if ch2 == "#":
                rect(ox + c * cell, oy + r * 4, ox + c * cell + 3, oy + r * 4 + 3, (120, 150, 190))
    for i, (c, r) in enumerate(PINS):
        cxp = ox + c * cell + 2
        cyp = oy + r * 4 + 2
        disc(cxp, cyp, 8, RED)
        draw_text(cxp - 3, cyp - 4, str(i + 1), 1, WHITE)
    draw_text(560, my + 30, "UTC TIMELINE", 2, WHITE)
    draw_text(560, my + 56, "00:36 EU LOANS - 00:41 TVER", 1, WHITE)
    draw_text(560, my + 70, "01:10 BTC - 13:00 F1 - 14:00 CHESS", 1, WHITE)
    draw_text(560, my + 84, "DERBIES ALL AFTERNOON", 1, WHITE)

    ay = my + 114
    draw_text(16, ay, "ALSO TODAY - 36 MORE DATED STORIES", 2, RED)
    ay += 22
    colw = (W - 32 - 16) // 3
    rowh = 18
    for i, (head, tag) in enumerate(ALSO):
        col = i // 12
        row = i % 12
        x = 16 + col * (colw + 8)
        y = ay + row * rowh
        num = str(i + 10)
        draw_text(x, y, num, 1, RED)
        draw_text(x + 26, y, head[:34], 1, INK)
        draw_text(x + 26, y + 9, tag[:36], 1, MUTED)

    fy = ay + 12 * rowh + 8
    rect(16, fy, 640, H - 14, CARD)
    frame(16, fy, 640, H - 14, RED, 2)
    draw_text(26, fy + 8, "DATE CHECK - EXCLUDED AS 5 DEC OR EARLIER", 1, RED)
    draw_text(26, fy + 24, "FORT HOOD EXECUTION - FUJIAN FIRE - REKO DIQ SIEGE END", 1, INK)
    draw_text(26, fy + 38, "WBBL FINAL - NZ RECOUNTS - BUFFETT 1 DEC - SWISS VOTE 29 NOV", 1, INK)
    draw_text(26, fy + 52, "ONLY 6 DEC EVENTS COUNTED ABOVE", 1, TEAL)
    rect(652, fy, W - 16, H - 14, NAVY)
    draw_text(662, fy + 8, "STATUS LEGEND", 1, GOLD)
    draw_text(662, fy + 24, "REPORTED = SOURCED 6 DEC", 1, WHITE)
    draw_text(662, fy + 38, "COUNTING = RESULT OPEN", 1, WHITE)
    draw_text(662, fy + 52, "TODAY = SCHEDULED 6 DEC", 1, WHITE)


def chunk(kind, data):
    body = kind + data
    return struct.pack(">I", len(data)) + body + struct.pack(">I", zlib.crc32(body) & 0xFFFFFFFF)


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)
        raw += px[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    build()
    data = png_bytes()
    target = "/output/entry.png"
    try:
        os.makedirs("/output", exist_ok=True)
        with open(target, "wb") as f:
            f.write(data)
    except OSError:
        with open("entry.png", "wb") as f:
            f.write(data)


if __name__ == "__main__":
    main()
