"""Benchmarks for the virtual keyboard.

fps       measures end-to-end pipeline throughput (capture -> tracking ->
          gesture detection -> rendering) over a fixed duration.

accuracy  measures gesture-classification accuracy with a prompted
          protocol: the screen alternates between asking you to PINCH and
          to hold an OPEN hand, and each trial is scored against what the
          detector reported during the scoring window.
"""

import argparse
import statistics
import time

import cv2

from gestures import INDEX_TIP, PinchDetector, pinch_ratio
from hand_tracker import HandTracker
from keyboard_layout import build_layout, key_at
from main import draw_keys

FONT = cv2.FONT_HERSHEY_SIMPLEX


def run_fps(camera, seconds):
    cap = cv2.VideoCapture(camera)
    ok, frame = cap.read()
    if not ok:
        raise SystemExit(f"could not read from camera {camera}")
    h, w = frame.shape[:2]
    keys = build_layout(w, h)
    tracker = HandTracker(max_hands=1)
    pinch = PinchDetector()

    frame_times = []
    end = time.perf_counter() + seconds
    while time.perf_counter() < end:
        t0 = time.perf_counter()
        ok, frame = cap.read()
        if not ok:
            break
        frame = cv2.flip(frame, 1)
        hands = tracker.process(frame)
        hover = None
        ratio = None
        if hands:
            tip = hands[0][INDEX_TIP]
            hover = key_at(keys, tip[0], tip[1])
            ratio = pinch_ratio(hands[0])
        pinch.update(ratio)
        draw_keys(frame, keys, hover)
        cv2.imshow("fps benchmark", frame)
        cv2.waitKey(1)
        frame_times.append(time.perf_counter() - t0)

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()

    fps = [1.0 / t for t in frame_times if t > 0]
    print(f"frames:     {len(frame_times)}")
    print(f"mean fps:   {statistics.mean(fps):.1f}")
    print(f"median fps: {statistics.median(fps):.1f}")
    print(f"p5 fps:     {sorted(fps)[len(fps) // 20]:.1f}")


def run_accuracy(camera, trials):
    cap = cv2.VideoCapture(camera)
    ok, frame = cap.read()
    if not ok:
        raise SystemExit(f"could not read from camera {camera}")
    tracker = HandTracker(max_hands=1)

    prep_s, score_s = 1.0, 1.5
    results = {"PINCH": [0, 0], "OPEN": [0, 0]}  # correct, total

    for trial in range(trials):
        target = "PINCH" if trial % 2 == 0 else "OPEN"
        pinch = PinchDetector()  # fresh state each trial
        saw_pinch = False
        phase_end = time.perf_counter() + prep_s
        scoring = False

        while True:
            now = time.perf_counter()
            if now >= phase_end:
                if scoring:
                    break
                scoring = True
                phase_end = now + score_s

            ok, frame = cap.read()
            if not ok:
                break
            frame = cv2.flip(frame, 1)
            hands = tracker.process(frame)
            ratio = pinch_ratio(hands[0]) if hands else None
            pinch.update(ratio)
            if scoring and pinch.pinched:
                saw_pinch = True

            color = (0, 255, 0) if scoring else (0, 200, 255)
            label = target if scoring else f"get ready: {target}"
            cv2.putText(frame, label, (40, 80), FONT, 1.6, color, 3)
            cv2.putText(frame, f"trial {trial + 1}/{trials}", (40, 130),
                        FONT, 0.8, (255, 255, 255), 2)
            cv2.imshow("accuracy benchmark", frame)
            if cv2.waitKey(1) & 0xFF in (ord("q"), 27):
                cap.release()
                cv2.destroyAllWindows()
                return

        correct = saw_pinch if target == "PINCH" else not saw_pinch
        results[target][1] += 1
        results[target][0] += int(correct)

    tracker.close()
    cap.release()
    cv2.destroyAllWindows()

    total_correct = sum(c for c, _ in results.values())
    total = sum(n for _, n in results.values())
    for target, (c, n) in results.items():
        if n:
            print(f"{target:5s}: {c}/{n} ({100.0 * c / n:.1f}%)")
    print(f"overall: {total_correct}/{total} ({100.0 * total_correct / total:.1f}%)")


def main():
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("mode", choices=["fps", "accuracy"])
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--seconds", type=int, default=15, help="fps mode: duration")
    parser.add_argument("--trials", type=int, default=40, help="accuracy mode: trial count")
    args = parser.parse_args()

    if args.mode == "fps":
        run_fps(args.camera, args.seconds)
    else:
        run_accuracy(args.camera, args.trials)


if __name__ == "__main__":
    main()
