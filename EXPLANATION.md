Project Explanation

Overview
This project is an offline, gesture-controlled 3D viewer. It loads a 3D model using Open3D and controls scale, rotation, and translation based on hand gestures detected from the camera using MediaPipe Tasks.

How It Was Built
1) 3D Viewer
- Open3D is used to load a mesh/point cloud and render it in a window.
- The viewer updates the model's transform each frame based on gesture state.

2) Gesture Detection
- OpenCV captures camera frames.
- MediaPipe Tasks (HandLandmarker) detects 21 hand landmarks per hand.
- Simple rules classify the hand state:
  - Open hand: most fingers extended.
  - Fist: most fingers folded.

3) Gesture-to-Action Mapping
- Two fists: the distance between hand centers controls scale.
- One fist: hand movement controls model rotation (pitch/yaw).
- One open hand: hand movement controls model translation (x/y).

4) Background Toggle
- Press A to toggle black/white background.

Hand Gesture Recognition Details
- MediaPipe HandLandmarker returns 21 landmarks per detected hand.
- Each landmark has x/y/z coordinates in normalized image space.
- The code uses a simple distance-based rule to decide if a finger is extended:
  - If the fingertip is sufficiently farther from the wrist than the PIP joint, the finger is treated as extended.
- This is lightweight and fast, suitable for real-time control without a heavy ML pipeline.

Why MediaPipe Tasks (not mediapipe.solutions)
- The installed mediapipe package on this machine exposes Tasks APIs rather than the legacy solutions module.
- Tasks APIs require a model file (hand_landmarker.task) stored locally for offline use.

Large Model (LLM) Integration
Adding a large model can help with higher-level control and robustness, but it is optional.

Potential Benefits
- Natural language commands, for example:
  - "Reset model" or "Center model" or "Switch to white background".
- Smarter gesture interpretation (debounce, intent recognition).
- Adaptive sensitivity per user.

Costs/Tradeoffs
- Adds latency (network or local inference).
- Requires a runtime for the model (API or local server).
- Increases complexity and cost if using a hosted API.

Typical API Call Flow (Optional)
1) Collect gesture summary and user command text.
2) Send a compact JSON payload to the LLM API.
3) Receive action intent (rotate/scale/translate/toggle/reset).
4) Apply action in the viewer.

Example JSON Request
{
  "gesture_state": {
    "left": "fist",
    "right": "open",
    "motion": {"dx": 0.12, "dy": -0.04}
  },
  "text_command": "center the model"
}

Example JSON Response
{
  "action": "center_model",
  "params": {}
}

If you want, I can add an optional LLM adapter module that can be toggled on/off.
