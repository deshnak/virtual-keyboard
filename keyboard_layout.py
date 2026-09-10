ROWS = [
    list("1234567890"),
    list("QWERTYUIOP"),
    list("ASDFGHJKL"),
    list("ZXCVBNM"),
]

GAP = 12


class Key:
    def __init__(self, label, x, y, w, h):
        self.label = label
        self.x = x
        self.y = y
        self.w = w
        self.h = h

    def contains(self, px, py):
        return self.x <= px < self.x + self.w and self.y <= py < self.y + self.h


def build_layout(frame_w, frame_h):
    """Lay the keyboard out over the lower two thirds of the frame, each row
    centered. Returns a flat list of Key objects."""
    kw = (frame_w - GAP * 12) // 11
    kh = min(int(kw * 0.9), int(frame_h * 0.11))
    y0 = int(frame_h * 0.32)

    keys = []
    for r, row in enumerate(ROWS):
        row_w = len(row) * kw + (len(row) - 1) * GAP
        x0 = (frame_w - row_w) // 2
        y = y0 + r * (kh + GAP)
        for i, label in enumerate(row):
            keys.append(Key(label, x0 + i * (kw + GAP), y, kw, kh))

    # bottom row: space bar and backspace
    space_w = kw * 5 + GAP * 4
    del_w = kw * 2 + GAP
    y = y0 + len(ROWS) * (kh + GAP)
    x0 = (frame_w - (space_w + GAP + del_w)) // 2
    keys.append(Key("SPACE", x0, y, space_w, kh))
    keys.append(Key("DEL", x0 + space_w + GAP, y, del_w, kh))
    return keys


def key_at(keys, px, py):
    for key in keys:
        if key.contains(px, py):
            return key
    return None
