# VisionCraft: Minecraft Hand Controller 🎮✋

Control Minecraft (and other FPS games) using only your hand gestures and a webcam! This project uses Google's MediaPipe for robust hand tracking and gesture recognition to map physical movements to keyboard and mouse inputs.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![MediaPipe](https://img.shields.io/badge/MediaPipe-Vision-orange)
![OpenCV](https://img.shields.io/badge/OpenCV-Computer%20Vision-green)

## ✨ Features

- **Mouse Look**: Pinch your index finger and thumb to grab the camera and look around.
- **Movement**: Intuitive gestures for walking, jumping, and crouching.
- **Actions**: Attack, place blocks, and scroll through your inventory with hand signs.
- **Smoothing**: Built-in mouse smoothing for a jitter-free experience.
- **Auto-Model Download**: Automatically fetches the required AI models on first run.

## 🕹️ Controls

| Gesture | Action | Minecraft Key |
| :--- | :--- | :--- |
| **✋ Open Palm** | Walk Forward | `W` |
| **👎 Thumb Down** | Walk Backward | `S` |
| **✊ Closed Fist** | Attack / Mine | `Left Click` (Hold) |
| **☝️ Pointing Up** | Jump | `Space` |
| **✌️ Victory (Peace)** | Place Block | `Right Click` |
| **👍 Thumb Up** | Crouch | `Shift` |
| **🤟 I Love You** | Next Item | `Scroll Up` |
| **👌 Pinch (Index+Thumb)** | Look Around | `Mouse Movement` |

> **Note:** To look around, pinch your fingers and move your hand away from the center of the screen. The further you move, the faster you turn (like a virtual joystick).

## 🧠 How It Works

1.  **Video Capture**: We use `OpenCV` to capture a live feed from the webcam.
2.  **Hand Tracking**: The frame is passed to `MediaPipe Gesture Recognizer`, which detects hands and identifies specific gestures (like "Open_Palm" or "Victory") and hand landmarks (coordinates of joints).
3.  **Logic Layer**:
    *   **Gestures**: Mapped to boolean flags (e.g., `is_walking`). We track state to ensure keys are held down properly and released when the gesture stops.
    *   **Mouse Control**: We track the position of the index finger tip. When a "Pinch" is detected, we calculate the distance from the center of the frame. This delta is converted into mouse movement commands.
4.  **Input Simulation**: We use `pydirectinput` to send hardware-level input commands. This is crucial because standard libraries like `pyautogui` often fail with DirectX games like Minecraft.

## 📚 Learnings & Challenges

Building this project provided several key insights into Computer Vision and Game Development:

*   **DirectX Input vs. Windows API**: We initially tried using `pyautogui`, but it failed to control the camera in Minecraft. We learned that 3D games often read "Raw Input" directly from the hardware driver, ignoring high-level Windows API calls. Switching to `pydirectinput` (which simulates DirectX inputs) solved this.
*   **Absolute vs. Relative Mouse Movement**: Mapping a 2D hand position to a 3D camera is difficult. You can't just map "Hand X" to "Screen X" because FPS games use infinite mouse scrolling (deltas). We implemented a "virtual joystick" method: holding your hand at the edge of the screen spins the camera, while holding it in the center stops it.
*   **Jitter & Smoothing**: Raw landmark data from webcams is noisy. Without smoothing, the camera view would shake uncontrollably. We applied an exponential smoothing algorithm (`current = prev * alpha + new * (1-alpha)`) to make the movement feel organic.
*   **State Management**: Simply checking `if gesture == "fist": click()` results in thousands of clicks per second. We had to implement state flags (`mining = True/False`) to handle "holding down" keys versus "pressing" them.

## 🚀 Installation

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/yourusername/VisionCraft.git
    cd VisionCraft
    ```

2.  **Install dependencies:**
    It is recommended to use a virtual environment.
    ```bash
    pip install -r requirements.txt
    ```

## 🏃 Usage

1.  Run the script:
    ```bash
    python minecraft_controller.py
    ```
2.  Wait for the webcam window to appear.
3.  Switch to your Minecraft window.
4.  **Important:** Ensure the game is active. The script uses `pydirectinput` which simulates hardware inputs directly to the active window.
5.  Press `q` in the webcam window to quit.

## ⚙️ Configuration

You can adjust the sensitivity and smoothing at the top of `minecraft_controller.py`:

```python
# Smoothing factor (0.0 to 1.0). Higher = smoother but more laggy.
SMOOTHING = 0.6

# ... inside the loop ...
HEAD_SENSITIVITY_X = 30
HEAD_SENSITIVITY_Y = 23
```

## 🛠️ Technologies Used

*   **Python**: Core logic.
*   **MediaPipe**: AI-powered hand tracking and gesture recognition.
*   **OpenCV**: Image processing and camera handling.
*   **PyDirectInput**: Hardware-level input simulation for games.

## 📄 License

This project is open source. Feel free to modify and distribute it.
