Gesture 3D (Offline)

This app loads two 3D models and lets you control them with hand gestures via your camera.

Requirements
- Python 3.9+
- Offline install: you need local wheels for these packages

Install
- If you want to recreate the environment: create a venv with Python 3.11 and run pip install -r requirements.txt

Run
- Use run.bat (double-click). You'll see a launcher with Start and Settings.
- Settings lets you adjust rotate/translate/scale sensitivity (middle = default).
- After Start, choose two models in the file pickers
- Or run: .venv\Scripts\python.exe main.py left_model.glb right_model.glb
- Optional: --bg white (default is black)
- Optional: --camera 0
- Optional: --no-launcher (skip the launcher UI)
- Optional: --rotate-sensitivity 1.0 --translate-sensitivity 1.0 --scale-sensitivity 1.0

Controls
- Two fists: scale both models together as a single group
- Left fist: rotate left model
- Right fist: rotate right model
- Left open hand: translate left model
- Right open hand: translate right model
- A: toggle background black/white
- S: toggle camera window
- Q: quit

Notes
- Supported formats depend on Open3D, common ones include glb/gltf/obj/ply/stl/off/pcd.
- Very large models may be slow; consider converting or decimating them.
- Only the 3D models are shown; the camera feed is optional.
- The hand model file is stored at models\hand_landmarker.task.
