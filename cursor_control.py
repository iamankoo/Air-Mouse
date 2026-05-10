import cv2
import mediapipe as mp
import pyautogui
import math
import time


fist_counter = 0

# ===================== SCREEN =====================
screen_w, screen_h = pyautogui.size()

# ===================== CAMERA =====================
cam_w, cam_h = 640, 480

# ===================== SMOOTHING =====================
smoothening = 5
prev_x = 0
prev_y = 0
curr_x = 0
curr_y = 0

# ===================== CONTROL AREA =====================
frame_reduction = 100

# ===================== CLICK =====================
click_delay = 0

# ===================== SCROLL =====================
prev_scroll_y = 0

# ===================== RIGHT CLICK =====================
prev_middle_state = 0
last_right_click_time = 0

# ===================== SWIPE =====================
prev_hand_x = 0
prev_hand_y = 0
swipe_cooldown = 0

# ===================== LOCK SYSTEM =====================
prev_gesture = "other"
lock_cooldown = 0

# ===================== MEDIAPIPE =====================
mp_hands = mp.solutions.hands

hands = mp_hands.Hands(
    max_num_hands=1,
    min_detection_confidence=0.8,
    min_tracking_confidence=0.8
)

mp_draw = mp.solutions.drawing_utils

# ===================== WEBCAM =====================
cap = cv2.VideoCapture(0)
cap.set(3, cam_w)
cap.set(4, cam_h)

# ===================== FINGER TIP IDS =====================
tipIds = [4, 8, 12, 16, 20]

# ===================== MAIN LOOP =====================
while True:

    success, frame = cap.read()
    frame = cv2.flip(frame, 1)

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    result = hands.process(rgb)

    lmList = []

    # ===================== HAND DETECTION =====================
    if result.multi_hand_landmarks:

        for handLms in result.multi_hand_landmarks:

            mp_draw.draw_landmarks(frame, handLms, mp_hands.HAND_CONNECTIONS)

            h, w, c = frame.shape

            # ===================== LANDMARK EXTRACTION =====================
            for id, lm in enumerate(handLms.landmark):

                cx = int(lm.x * w)
                cy = int(lm.y * h)

                lmList.append((id, cx, cy))

            # ===================== FINGER DETECTION =====================
            if len(lmList) != 0:

                fingers = []

                # -------- THUMB --------
                if lmList[4][1] > lmList[5][1]:
                    fingers.append(1)
                else:
                    fingers.append(0)

                # -------- OTHER FINGERS --------
                for id in range(1, 5):

                    if lmList[tipIds[id]][2] < lmList[tipIds[id] - 2][2]:
                        fingers.append(1)
                    else:
                        fingers.append(0)

                # ===================== DEBUG DISPLAY =====================
                cv2.putText(frame, str(fingers), (10, 50),
                            cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)

                # ===================== LOCK SYSTEM =====================
                if fingers == [1, 1, 1, 1, 1]:
                    current_gesture = "palm"

                elif fingers == [0, 0, 0, 0, 0]:
                    current_gesture = "fist"

                else:
                    current_gesture = "other"

                # Detect PALM → FIST
                if prev_gesture == "palm" and current_gesture == "fist":

                    if lock_cooldown == 0:

                        pyautogui.hotkey('win', 'l')

                        lock_cooldown = 1

                        cv2.putText(frame, "LOCKED", (200, 250),
                                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 3)

                # Reset lock
                if current_gesture == "palm":
                    lock_cooldown = 0

                prev_gesture = current_gesture

                # ===================== SWIPE =====================
                if fingers == [1, 1, 1, 1, 1]:

                    hand_x = lmList[9][1]
                    hand_y = lmList[9][2]

                    if prev_hand_x != 0 and prev_hand_y != 0:

                        diff_x = hand_x - prev_hand_x
                        diff_y = hand_y - prev_hand_y

                        # Only horizontal movement
                        if abs(diff_x) > abs(diff_y):

                            # RIGHT SWIPE
                            if diff_x > 40 and swipe_cooldown == 0:

                                pyautogui.hotkey('alt', 'right')

                                swipe_cooldown = 1

                                cv2.putText(frame, "RIGHT SWIPE", (200, 200),
                                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

                            # LEFT SWIPE
                            if diff_x < -40 and swipe_cooldown == 0:

                                pyautogui.hotkey('alt', 'left')

                                swipe_cooldown = 1

                                cv2.putText(frame, "LEFT SWIPE", (200, 200),
                                            cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 3)

                    prev_hand_x = hand_x
                    prev_hand_y = hand_y

                # ===================== OTHER GESTURES =====================
                else:

                    prev_hand_x = 0
                    prev_hand_y = 0
                    swipe_cooldown = 0

                    # ===================== CURSOR =====================
                    if fingers[1] == 1 and fingers[2] == 0:

                        x1 = lmList[8][1]
                        y1 = lmList[8][2]

                        cv2.circle(frame, (x1, y1), 10, (255, 0, 255), cv2.FILLED)

                        screen_x = int((x1 - frame_reduction) * screen_w / (cam_w - 2 * frame_reduction))
                        screen_y = int((y1 - frame_reduction) * screen_h / (cam_h - 2 * frame_reduction))

                        if screen_x < 0:
                            screen_x = 0
                        if screen_x > screen_w:
                            screen_x = screen_w

                        if screen_y < 0:
                            screen_y = 0
                        if screen_y > screen_h:
                            screen_y = screen_h

                        curr_x = prev_x + (screen_x - prev_x) / smoothening
                        curr_y = prev_y + (screen_y - prev_y) / smoothening

                        pyautogui.moveTo(curr_x, curr_y)

                        prev_x = curr_x
                        prev_y = curr_y

                    # ===================== LEFT CLICK =====================
                    x_tip = lmList[8][1]
                    y_tip = lmList[8][2]

                    x_joint = lmList[6][1]
                    y_joint = lmList[6][2]

                    distance = math.hypot(x_joint - x_tip, y_joint - y_tip)

                    if distance < 30:
                        if click_delay == 0:
                            pyautogui.click()
                            click_delay = 1

                    if distance > 40:
                        click_delay = 0

                    # ===================== SCROLL =====================
                    if fingers[1] == 1 and fingers[2] == 1 and fingers != [1,1,1,1,1]:

                        y1 = lmList[8][2]

                        if prev_scroll_y != 0:

                            diff = y1 - prev_scroll_y

                            if abs(diff) > 2:

                                scroll_amount = int(diff * 10)

                                pyautogui.scroll(-scroll_amount)

                        prev_scroll_y = y1

                    else:
                        prev_scroll_y = 0

                    # ===================== RIGHT CLICK =====================
                    middle_state = fingers[2]

                    if fingers[1] == 1:

                        if prev_middle_state == 1 and middle_state == 0:

                            current_time = time.time()

                            if current_time - last_right_click_time > 0.3:

                                pyautogui.rightClick()

                                last_right_click_time = current_time

                    prev_middle_state = middle_state

    # ===================== UI =====================
    cv2.rectangle(frame,
                  (frame_reduction, frame_reduction),
                  (cam_w - frame_reduction, cam_h - frame_reduction),
                  (0, 255, 0), 2)

    cv2.imshow("Gesture Mouse", frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

# ===================== CLEANUP =====================
cap.release()
cv2.destroyAllWindows()