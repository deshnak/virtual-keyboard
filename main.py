import argparse
import time

import cv2

from gestures import INDEX_TIP, PinchDetector, pinch_ratio
from hand_tracker import HandTracker
from keyboard_layout import build_layout, key_at

FONT = cv2.FONT_HERSHEY_SIMPLEX


def draw_keys(frame, keys, hover):
    overlay = frame.copy()
    for key in keys:
        color = (80, 80, 80)
        if hover is not None and key is hover:
            color = (0, 170, 255)
        cv2.rectangle(overlay, (key.x, key.y), (key.x + key.w, key.y + key.h), color, -1)
        scale = 0.9 if len(key.label) == 1 else 0.6
        (tw, th), _ = cv2.getTextSize(key.label, FONT, scale, 2)
        cv2.putText(overlay, key.label,
                    (key.x + (key.w - tw) // 2, key.y + (key.h + th) // 2),
                    FONT, scale, (255, 255, 255), 2)
    # keep the camera image visible through the keys
    cv2.addWeighted(overlay, 0.6, frame, 0.4, 0, frame)


def draw_hud(frame, typed, fps):
    h, w = frame.shape[:2]
    cv2.rectangle(frame, (0, h - 60), (w, h), (30, 30, 30), -1)
    cv2.putText(frame, typed[-48:], (16, h - 20), FONT, 0.9, (255, 255, 255), 2)
    cv2.putText(frame, f"{fps:4.1f} fps", (w - 130, 30), FONT, 0.7, (0, 255, 0), 2)


def apply_key(label, typed):
    if label == "SPACE":
        return typed + " "
    if label == "DEL":
        return typed[:-1]
    return typed + label


def main():
    parser = argparse.ArgumentParser(description="Hand-tracking virtual keyboard")
    parser.add_argument("--camera", type=int, default=0, help="camera index")
    parser.add_argument("--type", action="store_true",
                        help="also send real key presses to the OS (needs pynput)")
    args = parser.parse_args()

    os_keyboard = None
    if args.type:
        from pynput.keyboard import Controller, Key as OSKey
        os_keyboard = Controller()
        os_special = {"SPACE": OSKey.space, "DEL": OSKey.backspace}

    cap = cv2.VideoCapture(args.camera)
    ok, frame = cap.read()
    if not ok:
        raise SystemExit(f"could not read from camera {args.camera}")
    h, w = frame.shape[:2]

    keys = build_layout(w, h)
    tracker = HandTracker(max_hands=1)
    pinch = PinchDetector()

    typed = ""
    fps = 0.0
    prev = time.perf_counter()

    while True:
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)

        hands = tracker.process(frame)
        hover = None
        ratio = None
        tip = None
        if hands:
            tip = hands[0][INDEX_TIP]
            hover = key_at(keys, tip[0], tip[1])
            ratio = pinch_ratio(hands[0])

        if pinch.update(ratio) and hover is not None:
            typed = apply_key(hover.label, typed)
            if os_keyboard is not None:
                os_keyboard.tap(os_special.get(hover.label, hover.label.lower()))

        draw_keys(frame, keys, hover)
        if tip is not None:
            cv2.circle(frame, (int(tip[0]), int(tip[1])), 8,
                       (0, 0, 255) if pinch.pinched else (0, 255, 0), -1)

        now = time.perf_counter()
        fps = 0.9 * fps + 0.1 * (1.0 / max(now - prev, 1e-6))
        prev = now
        draw_hud(frame, typed, fps)

        cv2.imshow("virtual keyboard", frame)
        if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
            break

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()


if __name__ == "__main__":
    main()
