from cvzone.HandTrackingModule import HandDetector
import cv2
from time import sleep
from pynput.keyboard import Controller

cap = cv2.VideoCapture(1)
success, img = cap.read()
fh, fw = img.shape[:2]

cv2.namedWindow("Image", cv2.WINDOW_NORMAL)
cv2.resizeWindow("Image", fw, fh)

detector = HandDetector(detectionCon=0.8)
FinalText = ""
keyboard = Controller()


class Button():
    def __init__(self, pos, text, size):
        self.pos = pos
        self.text = text
        self.size = size

    def draw(self, img, hover=False):
        x, y = self.pos
        w, h = self.size
        color = (200, 200, 200) if hover else (0, 0, 0)  # lighter when hovered
        cv2.rectangle(img, self.pos, (x + w, y + h), color, cv2.FILLED)
        (text_width, text_height), _ = cv2.getTextSize(self.text, cv2.FONT_HERSHEY_SIMPLEX, 2.5, 5)
        text_x = x + (w - text_width) // 2
        text_y = y + (h + text_height) // 2
        cv2.putText(img, self.text, (text_x, text_y), cv2.FONT_HERSHEY_SIMPLEX, 2.5, (0, 0, 255), 5)


rows = [
    ['1','2','3','4','5','6','7','8','9','0'],
    ['Q','W','E','R','T','Y','U','I','O','P'],
    ['A','S','D','F','G','H','J','K','L'],
    ['Z','X','C','V','B','N','M']
]

num_rows = len(rows)
maxk = max(len(r) for r in rows)

scale = 0.7
bw = int(fw // (maxk + 2)*scale)
bh = int(fh // (num_rows + 2)*scale)
buttonList = []
hs = 20
vs = bh + 40  # space between rows
start_y = fh - vs * num_rows - 200  # starting Y

for row_idx, row_keys in enumerate(rows):
    row_len = len(row_keys)
    total_row_width = bw * row_len + hs * (row_len - 1)  # 10 px spacing between keys
    start_x = (fw - total_row_width) // 2
    for i, key in enumerate(row_keys):
        x = start_x + i * (bw + hs)
        y = start_y + row_idx * vs
        buttonList.append(Button((x, y), key, (bw, bh)))
delayCounter = 0
delayThreshold = 10
lastPressedButton = None

while True:
    success, img = cap.read()
    img = cv2.flip(img, 1)
    hands, img = detector.findHands(img)

    if hands:
        lmList = hands[0]['lmList']
    else:
        lmList = None

    for button in buttonList:
        if lmList:
            x, y = button.pos
            w, h = button.size
            # Check if index finger tip is inside button bounds
            if x < lmList[8][0] < x + w and y < lmList[8][1] < y + h:
                button.draw(img, hover=True)
                # Detect pinch (distance between tip and thumb)
                length, _, _ = detector.findDistance(lmList[8][:2], lmList[4][:2], img)
                if length < 75:
                    if delayCounter == 0 or lastPressedButton != button:
                        keyboard.press(button.text)
                        FinalText += button.text
                        delayCounter = 1
                        lastPressedButton = button
            else:
                button.draw(img)
        else:
            button.draw(img)
    if delayCounter != 0:
        delayCounter += 1
        if delayCounter > delayThreshold:
            delayCounter = 0
            lastPressedButton = None


        # Default draw (not hovered)
        button.draw(img)

    cv2.imshow("Image", img)
    cv2.waitKey(1)