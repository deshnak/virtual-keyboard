import itertools

from keyboard_layout import ROWS, build_layout, key_at


def test_all_keys_present():
    keys = build_layout(1280, 720)
    labels = [k.label for k in keys]
    expected = [c for row in ROWS for c in row] + ["SPACE", "DEL"]
    assert labels == expected


def test_keys_inside_frame():
    for w, h in [(1280, 720), (1920, 1080), (640, 480)]:
        for key in build_layout(w, h):
            assert key.x >= 0 and key.y >= 0
            assert key.x + key.w <= w
            assert key.y + key.h <= h


def test_keys_do_not_overlap():
    keys = build_layout(1280, 720)
    for a, b in itertools.combinations(keys, 2):
        overlap_x = a.x < b.x + b.w and b.x < a.x + a.w
        overlap_y = a.y < b.y + b.h and b.y < a.y + a.h
        assert not (overlap_x and overlap_y), (a.label, b.label)


def test_key_at_hit_and_miss():
    keys = build_layout(1280, 720)
    q = next(k for k in keys if k.label == "Q")
    assert key_at(keys, q.x + q.w / 2, q.y + q.h / 2) is q
    assert key_at(keys, 0, 0) is None
