from gestures import INDEX_TIP, MIDDLE_MCP, PinchDetector, THUMB_TIP, WRIST, pinch_ratio


def make_hand(thumb, index, wrist=(0, 0), middle_mcp=(0, 100)):
    hand = [(0, 0)] * 21
    hand[WRIST] = wrist
    hand[MIDDLE_MCP] = middle_mcp
    hand[THUMB_TIP] = thumb
    hand[INDEX_TIP] = index
    return hand


def test_pinch_ratio_scale_invariant():
    near = pinch_ratio(make_hand((0, 0), (30, 0), middle_mcp=(0, 100)))
    far = pinch_ratio(make_hand((0, 0), (15, 0), middle_mcp=(0, 50)))
    assert abs(near - far) < 1e-9


def test_pinch_ratio_degenerate_hand():
    assert pinch_ratio(make_hand((0, 0), (30, 0), middle_mcp=(0, 0))) is None


def feed(det, ratios):
    return [det.update(r) for r in ratios]


def test_single_pinch_fires_once():
    det = PinchDetector(min_frames=2, cooldown=0)
    events = feed(det, [0.6, 0.6, 0.2, 0.2, 0.2, 0.2, 0.6, 0.6])
    assert events.count(True) == 1
    assert events[3] is True  # second frame below threshold


def test_hysteresis_no_flicker():
    # ratio oscillating between the on and off thresholds after a press
    det = PinchDetector(on_ratio=0.30, off_ratio=0.45, min_frames=1, cooldown=0)
    events = feed(det, [0.2, 0.35, 0.28, 0.40, 0.32])
    assert events.count(True) == 1


def test_release_then_repress():
    det = PinchDetector(min_frames=1, cooldown=0)
    events = feed(det, [0.2, 0.6, 0.2, 0.6])
    assert events.count(True) == 2


def test_cooldown_blocks_rapid_repress():
    det = PinchDetector(min_frames=1, cooldown=10)
    events = feed(det, [0.2, 0.6, 0.2, 0.6, 0.2])
    assert events.count(True) == 1


def test_lost_hand_resets_state():
    det = PinchDetector(min_frames=2, cooldown=0)
    feed(det, [0.2])           # one frame below, not enough to fire
    feed(det, [None])          # hand lost
    events = feed(det, [0.2])  # counter must have reset
    assert events == [False]


def test_open_hand_never_fires():
    det = PinchDetector()
    events = feed(det, [0.6] * 50)
    assert not any(events)
