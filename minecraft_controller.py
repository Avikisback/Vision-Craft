import cv2
import mediapipe as mp
import numpy as np
import pydirectinput
import pyautogui
import time
import ctypes
from mediapipe.tasks import python
from mediapipe.tasks.python import vision

# --- CONFIGURATION ---
MOUSEEVENTF_MOVE = 0x0001
# Smoothing factor (0.0 to 1.0). Higher = smoother but more laggy.
SMOOTHING = 0.6

# --- SETUP ---
pydirectinput.FAILSAFE = True 
pydirectinput.PAUSE = 0 

# State variables for smoothing
prev_mouse_x = 0
prev_mouse_y = 0

# Download models
import os
import urllib.request
models = {
    'gesture_recognizer.task': 'https://storage.googleapis.com/mediapipe-models/gesture_recognizer/gesture_recognizer/float16/1/gesture_recognizer.task'
}

for name, url in models.items():
    if not os.path.exists(name):
        urllib.request.urlretrieve(url, name)

# Initialize Detectors
base_options_gest = python.BaseOptions(model_asset_path='gesture_recognizer.task')
options_gest = vision.GestureRecognizerOptions(base_options=base_options_gest, num_hands=2)
recognizer = vision.GestureRecognizer.create_from_options(options_gest)

cap = cv2.VideoCapture(0)

# State variables to prevent spamming keys
walking_forward = False
walking_backward = False
mining = False
crouching = False
jumping = False
placing = False

print("--- MINECRAFT HAND CONTROLLER ---")
print("CURSOR CONTROL (PINCH):")
print("  Pinch Index & Thumb together to control the mouse.")
print("  Move your pinched hand from the CENTER to look around.")
print("\nHAND GESTURES (ACTIONS):")
print("  ✋ Open Palm   = Walk Forward (W)")
print("  👎 Thumb Down  = Walk Backward (S)")
print("  ✊ Closed Fist = Attack (Left Click)")
print("  ☝️ Pointing Up = Jump (Space)")
print("  ✌️ Victory     = Place Block (Right Click)")
print("  👍 Thumb Up    = Crouch (Shift)")
print("\nPress 'q' in the camera window to stop.")

while cap.isOpened():
    ret, frame = cap.read()
    if not ret:
        break

    # Flip frame for mirror effect (easier for user)
    frame = cv2.flip(frame, 1)
    rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    mp_image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb_frame)

    # Run recognition
    result = recognizer.recognize(mp_image)

    active_gestures = []
    if result.gestures:
        for hand_gestures in result.gestures:
            if hand_gestures:
                active_gestures.append(hand_gestures[0].category_name)

    gesture_name = ", ".join(active_gestures) if active_gestures else "None"
    
    # --- 1. MOVEMENT & ACTIONS ---
    
    # Walk Forward
    if "Open_Palm" in active_gestures:
        if not walking_forward:
            pydirectinput.keyDown('w')
            walking_forward = True
    else:
        if walking_forward:
            pydirectinput.keyUp('w')
            walking_forward = False

    # Walk Backward
    if "Thumb_Down" in active_gestures:
        if not walking_backward:
            pydirectinput.keyDown('s')
            walking_backward = True
    else:
        if walking_backward:
            pydirectinput.keyUp('s')
            walking_backward = False

    # Attack / Mine (Hold Left Click)
    if "Closed_Fist" in active_gestures:
        if not mining:
            pydirectinput.mouseDown()
            mining = True
    else:
        if mining:
            pydirectinput.mouseUp()
            mining = False

    # Crouch (Shift)
    if "Thumb_Up" in active_gestures:
        if not crouching:
            pydirectinput.keyDown('shift')
            crouching = True
    else:
        if crouching:
            pydirectinput.keyUp('shift')
            crouching = False

    # Jump (Press Space)
    if "Pointing_Up" in active_gestures:
        if not jumping:
            pydirectinput.keyDown('space')
            jumping = True
    else:
        if jumping:
            pydirectinput.keyUp('space')
            jumping = False
        
    # Place Block (Right Click)
    if "Victory" in active_gestures:
        if not placing:
            pydirectinput.mouseDown(button='right')
            placing = True
    else:
        if placing:
            pydirectinput.mouseUp(button='right')
            placing = False

    # Next Item (Scroll)
    if "ILoveYou" in active_gestures:
        pyautogui.scroll(120) # Scroll up (one "notch" is usually 120)
        time.sleep(0.2)

    # --- 2. PINCH TRACKING (LOOKING) ---
    PINCH_THRESHOLD = 0.05
    HEAD_DEADZONE = 0.05 # Using same deadzone logic
    HEAD_SENSITIVITY_X = 30
    HEAD_SENSITIVITY_Y = 23
    
    pinch_detected = False
    pinch_x, pinch_y = 0, 0

    if result.hand_landmarks and result.gestures:
        for hand_landmarks, gesture_list in zip(result.hand_landmarks, result.gestures):
            # Get the gesture category for this specific hand
            gesture_category = gesture_list[0].category_name if gesture_list else "None"
            
            # IGNORE "Closed_Fist" for pinch detection (prevents attacking from causing turning)
            if gesture_category == "Closed_Fist":
                continue

            # Get Index Tip (8) and Thumb Tip (4)
            index_tip = hand_landmarks[8]
            thumb_tip = hand_landmarks[4]
            
            # Calculate distance
            distance = np.sqrt((index_tip.x - thumb_tip.x)**2 + (index_tip.y - thumb_tip.y)**2)
            
            if distance < PINCH_THRESHOLD:
                pinch_detected = True
                # Use midpoint of pinch as cursor controller
                pinch_x = (index_tip.x + thumb_tip.x) / 2
                pinch_y = (index_tip.y + thumb_tip.y) / 2
                break # Only track one pinch

    if pinch_detected:
        x_offset = pinch_x - 0.5
        y_offset = pinch_y - 0.5
        
        target_move_x, target_move_y = 0, 0
        
        if abs(x_offset) > HEAD_DEADZONE:
            sign_x = 1 if x_offset > 0 else -1
            target_move_x = int((abs(x_offset) - HEAD_DEADZONE) * HEAD_SENSITIVITY_X * 10) * sign_x
            
        if abs(y_offset) > HEAD_DEADZONE:
            sign_y = 1 if y_offset > 0 else -1
            target_move_y = int((abs(y_offset) - HEAD_DEADZONE) * HEAD_SENSITIVITY_Y * 10) * sign_y
            
        # Apply Smoothing
        move_x = int(prev_mouse_x * SMOOTHING + target_move_x * (1 - SMOOTHING))
        move_y = int(prev_mouse_y * SMOOTHING + target_move_y * (1 - SMOOTHING))

        prev_mouse_x = move_x
        prev_mouse_y = move_y

        if move_x != 0 or move_y != 0:
            ctypes.windll.user32.mouse_event(MOUSEEVENTF_MOVE, move_x, move_y, 0, 0)
    else:
        # Reset smoothing when not pinching to prevent "drift" when starting next pinch
        prev_mouse_x = 0
        prev_mouse_y = 0

    # Draw info on screen
    cv2.putText(frame, f"Gesture: {gesture_name}", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    
    # Draw Center Box
    h, w, _ = frame.shape
    cv2.rectangle(frame, 
                  (int(w*(0.5-HEAD_DEADZONE)), int(h*(0.5-HEAD_DEADZONE))), 
                  (int(w*(0.5+HEAD_DEADZONE)), int(h*(0.5+HEAD_DEADZONE))), 
                  (255, 0, 0), 2)
                  
    if pinch_detected:
        nx, ny = int(pinch_x * w), int(pinch_y * h)
        
        # Color pinch point green if stopped, red if moving
        color = (0, 255, 0)
        if abs(pinch_x - 0.5) > HEAD_DEADZONE or abs(pinch_y - 0.5) > HEAD_DEADZONE:
            color = (0, 0, 255)
            
        cv2.circle(frame, (nx, ny), 8, color, -1)
        cv2.line(frame, (int(w*0.5), int(h*0.5)), (nx, ny), color, 2)
        cv2.putText(frame, "PINCH", (nx + 10, ny), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 2)

    cv2.imshow('Minecraft Hand Controller', frame)

    if cv2.waitKey(5) & 0xFF == ord('q'):
        break

cap.release()
cv2.destroyAllWindows()
