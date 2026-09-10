import math

# mediapipe hand landmark indices
WRIST = 0
THUMB_TIP = 4
INDEX_TIP = 8
MIDDLE_MCP = 9


def dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def pinch_ratio(landmarks):
    """Thumb-index distance normalized by palm size (wrist to middle-finger
    knuckle), so the value doesn't change with distance from the camera.
    Roughly: below ~0.3 the fingers are pinched, above ~0.5 the hand is open.
    """
    palm = dist(landmarks[WRIST], landmarks[MIDDLE_MCP])
    if palm < 1e-6:
        return None
    return dist(landmarks[THUMB_TIP], landmarks[INDEX_TIP]) / palm


class PinchDetector:
    """Turns the noisy per-frame pinch ratio into clean press events.

    Hysteresis (separate on/off thresholds) stops the state flickering at
    the boundary, the ratio has to stay low for a couple of frames before a
    press fires, and a cooldown keeps one pinch from registering twice.
    """

    def __init__(self, on_ratio=0.26, off_ratio=0.42, min_frames=3, cooldown=8):
        self.on_ratio = on_ratio
        self.off_ratio = off_ratio
        self.min_frames = min_frames
        self.cooldown = cooldown
        self.pinched = False
        self._below = 0
        self._cool = 0

    def update(self, ratio):
        """Feed one frame's ratio (None when no hand is visible). Returns
        True exactly once per pinch, on the frame the press fires."""
        if self._cool > 0:
            self._cool -= 1

        if ratio is None:
            self.pinched = False
            self._below = 0
            return False

        if self.pinched:
            if ratio > self.off_ratio:
                self.pinched = False
                self._below = 0
            return False

        if ratio < self.on_ratio:
            self._below += 1
            if self._below >= self.min_frames and self._cool == 0:
                self.pinched = True
                self._cool = self.cooldown
                return True
        else:
            self._below = 0
        return False
