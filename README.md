# virtual-keyboard

Type in the air with your webcam. MediaPipe tracks 21 hand landmarks per
frame, an on-screen QWERTY keyboard is drawn over the camera feed with
OpenCV, and you type by pointing at a key with your index finger and
pinching your thumb and index finger together to press it.

## How it works

- `hand_tracker.py` wraps MediaPipe Hands (lite model) and converts the
  normalized landmarks to pixel coordinates.
- `keyboard_layout.py` lays a QWERTY grid plus space/backspace over the
  frame and does hit testing against the index fingertip.
- `gestures.py` classifies the pinch. The thumb-index distance is divided
  by palm size (wrist to middle knuckle), so the signal doesn't change as
  the hand moves toward or away from the camera. A small state machine
  turns that noisy per-frame value into clean press events: separate
  on/off thresholds (hysteresis) so the state can't flicker at the
  boundary, a three-frame confirmation before a press fires, and a
  cooldown so one pinch can't register twice.
- `main.py` ties it together: hover highlighting, a text buffer at the
  bottom of the screen, and an FPS counter. With `--type` it also sends
  real key presses to the OS through pynput.

## Setup

```
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

MediaPipe currently needs Python 3.9–3.12.

## Run

```
python main.py                # on-screen text buffer only
python main.py --type         # also type into whatever app has focus
python main.py --camera 1     # pick a different webcam
```

Point at a key with your index finger, pinch to press. `q` or Esc quits.
On macOS the `--type` flag needs accessibility permission for your
terminal (System Settings > Privacy & Security > Accessibility).

## Benchmarks

```
python benchmark.py fps               # end-to-end pipeline throughput
python benchmark.py accuracy          # prompted gesture-classification test
```

The FPS benchmark measures the full loop (capture, tracking, gesture
detection, rendering) and reports mean/median/p5. The accuracy benchmark
alternates between prompting for a pinch and an open hand (40 trials by
default) and scores the detector's output against the prompt for each
trial.

Results on an M4 Pro MacBook Pro with the built-in webcam: 29.9 fps
median (28.8 mean) for the full pipeline.

## Tests

The gesture state machine and layout geometry are covered by unit tests:

```
pytest
```
