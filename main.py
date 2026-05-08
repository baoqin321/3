import argparse
import ctypes
import math
import os
import shutil
import sys
import time

import cv2
from mediapipe import Image, ImageFormat
from mediapipe.tasks import python as mp_tasks
from mediapipe.tasks.python import vision as mp_vision
import numpy as np
import open3d as o3d
import tkinter as tk
from tkinter import filedialog, messagebox

try:
    from PIL import Image as PILImage
    from PIL import ImageDraw, ImageFont
except Exception:
    PILImage = None
    ImageDraw = None
    ImageFont = None


UI_BG = "#101624"
UI_PANEL = "#172033"
UI_CARD = "#1f2a44"
UI_CARD_ALT = "#263552"
UI_BORDER = "#33415f"
UI_ACCENT = "#5aa9ff"
UI_ACCENT_DARK = "#2f7dd1"
UI_TEXT = "#f7fbff"
UI_MUTED = "#a9b7cc"
UI_SUCCESS = "#71d99e"

I18N = {
    "zh": {
        "app_title": "Gesture 3D 手势交互",
        "hero_title": "Gesture 3D",
        "hero_subtitle": "离线手势识别驱动的 3D 模型交互工具",
        "language": "语言",
        "step_mode": "选择模式",
        "step_models": "选择模型",
        "step_ready": "设置并开始",
        "mode_title": "选择交互模式",
        "mode_subtitle": "先决定这次要控制一个模型还是两个模型，后续仍然可以返回修改。",
        "single_model": "单模型",
        "single_model_desc": "用右手控制一个 3D 模型，双拳缩放。",
        "dual_model": "双模型",
        "dual_model_desc": "左右手分别控制左右模型，双拳整体缩放。",
        "gesture_guide_title": "手势操作说明",
        "gesture_two_fists_title": "双手握拳",
        "gesture_two_fists_body": "拉开双手：放大模型\n靠近双手：缩小模型",
        "gesture_one_fist_title": "单手握拳",
        "gesture_one_fist_body": "移动手掌：旋转对应模型\n单模型模式：默认用右手控制模型旋转\n双模型模式：左手控制左模型，右手控制右模型",
        "gesture_open_hand_title": "单手张开",
        "gesture_open_hand_body": "移动手掌：平移对应模型\n单模型模式：默认用右手移动模型\n双模型模式：左手移动左模型，右手移动右模型",
        "gesture_shortcuts_title": "快捷键",
        "gesture_shortcuts_body": "A：切换黑色 / 白色背景\nS：显示 / 隐藏摄像头窗口\nQ：退出程序\nEsc：返回启动器重新选择模型",
        "selected": "已选择",
        "choose": "选择",
        "next": "下一步",
        "back": "上一步",
        "start": "开始交互",
        "cancel": "取消",
        "model_title": "选择 3D 模型文件",
        "model_subtitle": "文件选择完成后会回到本页展示文件名，不会立刻跳走。",
        "model_single": "模型",
        "model_left": "左侧模型",
        "model_right": "右侧模型",
        "not_selected": "未选择",
        "reselect": "重新选择",
        "clear": "清空",
        "supported_formats": "支持 glb / gltf / obj / ply / stl / off / pcd 等 Open3D 可读取格式。",
        "settings_title": "最后确认",
        "settings_subtitle": "调整手势灵敏度后进入 3D 窗口。中间值为默认。",
        "rotate": "旋转",
        "translate": "平移",
        "scale": "缩放",
        "slider_hint": "0 = 更稳 · 50 = 默认 · 100 = 更快",
        "summary": "当前选择",
        "mode_summary": "模式",
        "file_summary": "文件",
        "warning": "提示",
        "missing_model": "请先选择需要加载的模型文件。",
        "missing_right_model": "双模型模式需要选择左右两个模型文件。",
        "select_model_dialog": "选择模型",
        "select_left_model_dialog": "选择左侧模型",
        "select_right_model_dialog": "选择右侧模型",
        "loading_title": "正在准备 Gesture 3D",
        "loading_subtitle": "请稍等，程序正在检查模型、摄像头和手势识别模块。",
        "loading_model": "加载 3D 模型",
        "loading_viewer": "创建 3D 窗口",
        "loading_camera": "打开摄像头",
        "loading_hand": "加载手势识别模型",
        "loading_ready": "准备完成",
        "error_title": "运行失败",
        "error_model": "模型加载失败：{error}",
        "error_camera": "摄像头打开失败，请检查是否被其他软件占用，或尝试切换摄像头编号。",
        "error_hand_model": "手势识别模型加载失败，请确认 models\\hand_landmarker.task 存在。",
        "camera_mode_single": "单模型",
        "camera_mode_dual": "双模型",
        "camera_title": "Gesture 3D  |  {mode}",
        "camera_tips": "握拳：旋转   张手：移动   双拳：缩放",
        "camera_keys": "A：背景   S：摄像头   Q：退出",
        "camera_action_idle": "当前动作：等待手势",
        "camera_action_scale": "当前动作：双拳缩放",
        "camera_action_rotate": "当前动作：旋转",
        "camera_action_move": "当前动作：移动",
        "hand_left": "左手",
        "hand_right": "右手",
        "hand_generic": "手 {index}",
        "kind_open": "张开",
        "kind_fist": "握拳",
        "kind_unknown": "未识别",
    },
    "en": {
        "app_title": "Gesture 3D",
        "hero_title": "Gesture 3D",
        "hero_subtitle": "Offline hand-tracking control for 3D models",
        "language": "Language",
        "step_mode": "Mode",
        "step_models": "Models",
        "step_ready": "Ready",
        "mode_title": "Select interaction mode",
        "mode_subtitle": "Choose whether this session controls one model or two models. You can go back later.",
        "single_model": "One Model",
        "single_model_desc": "Control one 3D model with the right hand. Use two fists to scale.",
        "dual_model": "Two Models",
        "dual_model_desc": "Control left and right models separately. Use two fists to scale the group.",
        "gesture_guide_title": "Gesture Controls",
        "gesture_two_fists_title": "Two fists",
        "gesture_two_fists_body": "Move hands apart: scale up\nMove hands closer: scale down",
        "gesture_one_fist_title": "One fist",
        "gesture_one_fist_body": "Move your hand: rotate the target model\nSingle-model mode: right hand controls the model by default\nTwo-model mode: left hand controls the left model, right hand controls the right model",
        "gesture_open_hand_title": "Open hand",
        "gesture_open_hand_body": "Move your hand: translate the target model\nSingle-model mode: right hand moves the model by default\nTwo-model mode: left hand moves the left model, right hand moves the right model",
        "gesture_shortcuts_title": "Shortcuts",
        "gesture_shortcuts_body": "A: toggle black / white background\nS: show / hide camera window\nQ: quit\nEsc: return to launcher and choose models again",
        "selected": "Selected",
        "choose": "Choose",
        "next": "Next",
        "back": "Back",
        "start": "Start",
        "cancel": "Cancel",
        "model_title": "Choose 3D model files",
        "model_subtitle": "After choosing files, you return here and see the selected filenames.",
        "model_single": "Model",
        "model_left": "Left model",
        "model_right": "Right model",
        "not_selected": "Not selected",
        "reselect": "Reselect",
        "clear": "Clear",
        "supported_formats": "Supports glb / gltf / obj / ply / stl / off / pcd and other Open3D-readable formats.",
        "settings_title": "Final check",
        "settings_subtitle": "Adjust gesture sensitivity before entering the 3D window. Middle is the default.",
        "rotate": "Rotate",
        "translate": "Translate",
        "scale": "Scale",
        "slider_hint": "0 = calmer · 50 = default · 100 = faster",
        "summary": "Current selection",
        "mode_summary": "Mode",
        "file_summary": "File",
        "warning": "Notice",
        "missing_model": "Please choose a model file first.",
        "missing_right_model": "Two-model mode needs both left and right model files.",
        "select_model_dialog": "Select model",
        "select_left_model_dialog": "Select left model",
        "select_right_model_dialog": "Select right model",
        "loading_title": "Preparing Gesture 3D",
        "loading_subtitle": "Checking models, camera, and hand tracking module.",
        "loading_model": "Loading 3D models",
        "loading_viewer": "Creating 3D window",
        "loading_camera": "Opening camera",
        "loading_hand": "Loading hand tracking model",
        "loading_ready": "Ready",
        "error_title": "Run failed",
        "error_model": "Failed to load model: {error}",
        "error_camera": "Failed to open camera. Check whether another app is using it, or try a different camera index.",
        "error_hand_model": "Failed to load the hand tracking model. Check models\\hand_landmarker.task.",
        "camera_mode_single": "Single model",
        "camera_mode_dual": "Two models",
        "camera_title": "Gesture 3D  |  {mode}",
        "camera_tips": "Fist: rotate   Open hand: move   Two fists: scale",
        "camera_keys": "A: background   S: camera   Q: quit",
        "camera_action_idle": "Action: waiting",
        "camera_action_scale": "Action: scale",
        "camera_action_rotate": "Action: rotate",
        "camera_action_move": "Action: move",
        "hand_left": "Left",
        "hand_right": "Right",
        "hand_generic": "Hand {index}",
        "kind_open": "open",
        "kind_fist": "fist",
        "kind_unknown": "unknown",
    },
}


def _t(language, key, **kwargs):
    text = I18N.get(language, I18N["zh"]).get(key, I18N["zh"].get(key, key))
    return text.format(**kwargs) if kwargs else text


def _dist(a, b):
    return float(np.linalg.norm(a - b))


def _vec(lm):
    return np.array([lm.x, lm.y, lm.z], dtype=np.float32)


def _hand_center(landmarks):
    wrist = _vec(landmarks[0])
    middle_mcp = _vec(landmarks[9])
    return (wrist + middle_mcp) * 0.5


def _finger_extended(landmarks, tip_idx, pip_idx):
    wrist = _vec(landmarks[0])
    tip = _vec(landmarks[tip_idx])
    pip = _vec(landmarks[pip_idx])
    return _dist(tip, wrist) > (_dist(pip, wrist) + 0.02)


def _classify_hand(landmarks):
    extended = 0
    if _finger_extended(landmarks, 8, 6):
        extended += 1
    if _finger_extended(landmarks, 12, 10):
        extended += 1
    if _finger_extended(landmarks, 16, 14):
        extended += 1
    if _finger_extended(landmarks, 20, 18):
        extended += 1

    thumb_extended = _finger_extended(landmarks, 4, 3)
    if thumb_extended:
        extended += 1

    if extended >= 4:
        return "open"
    if extended <= 1:
        return "fist"
    return "unknown"


def _hand_label(handedness):
    if not handedness:
        return None
    cat = handedness[0]
    label = getattr(cat, "category_name", None) or getattr(cat, "display_name", None)
    if not label:
        return None
    label = label.lower()
    if "left" in label:
        return "left"
    if "right" in label:
        return "right"
    return None


def _load_model(path):
    if not os.path.exists(path):
        raise FileNotFoundError(path)

    ext = os.path.splitext(path)[1].lower()
    if ext == ".obj":
        obj_geom = _load_obj_basic(path)
        if obj_geom is not None:
            return obj_geom

    mesh = o3d.io.read_triangle_mesh(path, enable_post_processing=True)
    if mesh is not None and mesh.has_triangles():
        mesh.compute_vertex_normals()
        if not mesh.has_vertex_colors() and not mesh.has_textures():
            mesh.paint_uniform_color([0.7, 0.7, 0.7])
        return mesh

    if ext in {".pcd", ".ply", ".xyz", ".xyzn", ".xyzrgb", ".pts"}:
        pcd = o3d.io.read_point_cloud(path)
        if pcd is not None and len(pcd.points) > 0:
            if not pcd.has_colors():
                pcd.paint_uniform_color([0.7, 0.7, 0.7])
            return pcd

    if mesh is not None and mesh.has_vertices() and not mesh.has_triangles():
        raise ValueError("Model has no triangles. Please triangulate and re-export.")
    raise ValueError("Unsupported or empty model")


def _load_obj_basic(path):
    points = []
    faces = []
    with open(path, "r", encoding="utf-8", errors="ignore") as handle:
        for line in handle:
            if line.startswith("v "):
                parts = line.strip().split()
                if len(parts) < 4:
                    continue
                try:
                    x = float(parts[1])
                    y = float(parts[2])
                    z = float(parts[3])
                except ValueError:
                    continue
                points.append([x, y, z])
            elif line.startswith("f "):
                parts = line.strip().split()[1:]
                idx = []
                for token in parts:
                    raw = token.split("/")[0]
                    if not raw:
                        continue
                    try:
                        vi = int(raw)
                    except ValueError:
                        continue
                    if vi < 0:
                        vi = len(points) + vi + 1
                    idx.append(vi - 1)
                if len(idx) >= 3:
                    faces.append(idx)

    if not points:
        return None

    if faces:
        triangles = []
        for face in faces:
            if len(face) == 3:
                triangles.append(face)
                continue
            base = face[0]
            for i in range(1, len(face) - 1):
                triangles.append([base, face[i], face[i + 1]])

        mesh = o3d.geometry.TriangleMesh()
        mesh.vertices = o3d.utility.Vector3dVector(np.asarray(points, dtype=np.float64))
        mesh.triangles = o3d.utility.Vector3iVector(np.asarray(triangles, dtype=np.int32))
        mesh.compute_vertex_normals()
        mesh.paint_uniform_color([0.7, 0.7, 0.7])
        return mesh

    pcd = o3d.geometry.PointCloud()
    pcd.points = o3d.utility.Vector3dVector(np.asarray(points, dtype=np.float64))
    print("OBJ has no faces; showing point cloud from vertices.")
    return pcd


def _hand_model_path():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    return os.path.join(script_dir, "models", "hand_landmarker.task")

def _ensure_ascii_model_path(model_path):
    try:
        model_path.encode("ascii")
        return model_path
    except UnicodeEncodeError:
        pass

    temp_root = os.environ.get("TEMP") or os.environ.get("TMP") or os.getcwd()
    safe_dir = os.path.join(temp_root, "mediapipe_models")
    os.makedirs(safe_dir, exist_ok=True)
    safe_path = os.path.join(safe_dir, "hand_landmarker.task")

    try:
        src_stat = os.stat(model_path)
        dst_stat = os.stat(safe_path) if os.path.exists(safe_path) else None
        if dst_stat is None or dst_stat.st_size != src_stat.st_size:
            shutil.copy2(model_path, safe_path)
    except OSError:
        shutil.copy2(model_path, safe_path)

    print("Model path contains non-ASCII characters.")
    print("Using ASCII-safe copy:")
    print(safe_path)
    return safe_path


def _load_hand_landmarker():
    model_path = _hand_model_path()
    if not os.path.exists(model_path):
        print("Hand model not found. Expected:")
        print(model_path)
        print("Please download the MediaPipe hand_landmarker.task model file.")
        return None

    model_path = _ensure_ascii_model_path(model_path)

    options = mp_vision.HandLandmarkerOptions(
        base_options=mp_tasks.BaseOptions(model_asset_path=model_path),
        running_mode=mp_vision.RunningMode.VIDEO,
        num_hands=2,
        min_hand_detection_confidence=0.6,
        min_hand_presence_confidence=0.6,
        min_tracking_confidence=0.6,
    )
    return mp_vision.HandLandmarker.create_from_options(options)


def _pick_model_path(title="Select 3D model", parent=None):
    root = None
    if parent is None:
        root = tk.Tk()
        root.withdraw()
        root.attributes("-topmost", True)
    path = filedialog.askopenfilename(
        parent=parent or root,
        title=title,
        filetypes=[
            ("3D models", "*.glb;*.gltf;*.obj;*.ply;*.stl;*.off;*.pcd"),
            ("All files", "*.*"),
        ],
    )
    if root is not None:
        root.destroy()
    return path


def _ensure_camera_window(state):
    if state["cam_visible"]:
        return
    cv2.namedWindow(state["cam_window_name"], cv2.WINDOW_NORMAL)
    viewer_rect = _viewer_rect_from_state(state)
    state["viewer_rect"] = viewer_rect
    cv2.resizeWindow(
        state["cam_window_name"],
        state["cam_window_width"],
        state["cam_window_height"],
    )
    cv2.moveWindow(
        state["cam_window_name"],
        viewer_rect["x"] + state["cam_margin"],
        viewer_rect["y"] + state["cam_margin"] + state["cam_title_offset"],
    )
    try:
        cv2.setWindowProperty(state["cam_window_name"], cv2.WND_PROP_TOPMOST, 1)
    except cv2.error:
        pass
    _set_window_topmost(state["cam_window_name"], True)
    state["cam_visible"] = True
    state["cam_window_last_size"] = None
    _clamp_camera_window_to_viewer(state)


def _hide_camera_window(state):
    if not state["cam_visible"]:
        return
    cv2.destroyWindow(state["cam_window_name"])
    state["cam_visible"] = False
    state["cam_window_last_size"] = None


def _toggle_camera_window(state):
    if state["cam_visible"]:
        _hide_camera_window(state)
    else:
        _ensure_camera_window(state)


def _enforce_camera_aspect(state):
    if not state["cam_visible"] or state["cam_aspect"] is None:
        return
    try:
        _, _, width, height = cv2.getWindowImageRect(state["cam_window_name"])
    except cv2.error:
        return

    last = state["cam_window_last_size"]
    if last is None:
        state["cam_window_last_size"] = (width, height)
        _clamp_camera_window_to_viewer(state)
        return

    if (width, height) == last:
        _clamp_camera_window_to_viewer(state)
        return

    last_w, last_h = last
    dw = abs(width - last_w)
    dh = abs(height - last_h)
    if dw >= dh:
        height = max(1, int(round(width / state["cam_aspect"])))
    else:
        width = max(1, int(round(height * state["cam_aspect"])))

    cv2.resizeWindow(state["cam_window_name"], width, height)
    state["cam_window_last_size"] = (width, height)
    _clamp_camera_window_to_viewer(state)


def _clamp_camera_window_to_viewer(state):
    if not state["cam_visible"]:
        return

    viewer_rect = _viewer_rect_from_state(state)
    state["viewer_rect"] = viewer_rect
    margin = state["cam_margin"]
    title_offset = state["cam_title_offset"]

    try:
        cam_x, cam_y, cam_width, cam_height = cv2.getWindowImageRect(state["cam_window_name"])
    except cv2.error:
        return

    if cam_width <= 0 or cam_height <= 0:
        return

    max_width = max(180, viewer_rect["width"] - margin * 2)
    max_height = max(140, viewer_rect["height"] - margin * 2 - title_offset)
    next_width = min(cam_width, max_width)
    next_height = min(cam_height, max_height)

    if state["cam_aspect"] is not None and next_width != cam_width:
        next_height = max(1, int(round(next_width / state["cam_aspect"])))
    if state["cam_aspect"] is not None and next_height > max_height:
        next_height = max_height
        next_width = max(1, int(round(next_height * state["cam_aspect"])))

    min_x = viewer_rect["x"] + margin
    min_y = viewer_rect["y"] + margin + title_offset
    max_x = viewer_rect["x"] + viewer_rect["width"] - next_width - margin
    max_y = viewer_rect["y"] + viewer_rect["height"] - next_height - margin

    next_x = min(max(cam_x, min_x), max(min_x, max_x))
    next_y = min(max(cam_y, min_y), max(min_y, max_y))

    if (
        abs(next_x - cam_x) > 2
        or abs(next_y - cam_y) > 2
        or abs(next_width - cam_width) > 2
        or abs(next_height - cam_height) > 2
    ):
        _move_resize_window(state["cam_window_name"], next_x, next_y, next_width, next_height)

    try:
        cv2.setWindowProperty(state["cam_window_name"], cv2.WND_PROP_TOPMOST, 1)
    except cv2.error:
        pass
    _set_window_topmost(state["cam_window_name"], True)


def _center_geometry(geom):
    geom.translate(-geom.get_center())
    return geom


def _initial_offsets(geom_left, geom_right):
    bbox_left = geom_left.get_axis_aligned_bounding_box()
    bbox_right = geom_right.get_axis_aligned_bounding_box()
    x_left = float(bbox_left.get_extent()[0])
    x_right = float(bbox_right.get_extent()[0])
    center_distance = max(1.0, (x_left + x_right) * 0.7)
    return -center_distance * 0.5, center_distance * 0.5


def _group_center(geom_left, geom_right):
    return (geom_left.get_center() + geom_right.get_center()) * 0.5


def _smooth_vec(prev, current, alpha):
    if prev is None:
        return current
    return prev * (1.0 - alpha) + current * alpha


def _slider_to_multiplier(value):
    value = int(max(0, min(100, value)))
    if value <= 50:
        return 0.2 + (value / 50.0) * 0.8
    return 1.0 + ((value - 50.0) / 50.0) * 1.0


def _configure_dialog(window, title, width, height, resizable=False):
    window.title(title)
    window.configure(bg=UI_BG)
    window.resizable(resizable, resizable)
    window.update_idletasks()
    screen_width = window.winfo_screenwidth()
    screen_height = window.winfo_screenheight()
    x = max(0, (screen_width - width) // 2)
    y = max(0, (screen_height - height) // 2)
    window.geometry(f"{width}x{height}+{x}+{y}")


def _make_panel(parent, **pack_options):
    panel = tk.Frame(parent, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
    panel.pack(**pack_options)
    return panel


def _make_button(parent, text, command, variant="secondary", width=18):
    if variant == "primary":
        bg = UI_ACCENT
        active_bg = UI_ACCENT_DARK
        fg = "#07111f"
    else:
        bg = UI_CARD_ALT
        active_bg = UI_CARD
        fg = UI_TEXT

    return tk.Button(
        parent,
        text=text,
        command=command,
        width=width,
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground=fg,
        relief="flat",
        bd=0,
        cursor="hand2",
        font=("Segoe UI", 11, "bold"),
        padx=16,
        pady=10,
    )


if os.name == "nt":
    class _WinRect(ctypes.Structure):
        _fields_ = [
            ("left", ctypes.c_long),
            ("top", ctypes.c_long),
            ("right", ctypes.c_long),
            ("bottom", ctypes.c_long),
        ]
else:
    _WinRect = None


def _get_screen_size():
    if os.name == "nt":
        user32 = ctypes.windll.user32
        return user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)

    root = tk.Tk()
    root.withdraw()
    try:
        return root.winfo_screenwidth(), root.winfo_screenheight()
    finally:
        root.destroy()


def _find_window(title):
    if os.name != "nt":
        return 0
    return ctypes.windll.user32.FindWindowW(None, title)


def _get_window_rect(hwnd):
    if os.name != "nt" or not hwnd:
        return None

    rect = _WinRect()
    if not ctypes.windll.user32.GetWindowRect(hwnd, ctypes.byref(rect)):
        return None
    return {
        "x": int(rect.left),
        "y": int(rect.top),
        "width": int(rect.right - rect.left),
        "height": int(rect.bottom - rect.top),
    }


def _maximize_window(title):
    if os.name != "nt":
        return 0

    hwnd = 0
    for _ in range(20):
        hwnd = _find_window(title)
        if hwnd:
            break
        time.sleep(0.05)

    if hwnd:
        ctypes.windll.user32.ShowWindow(hwnd, 3)
        ctypes.windll.user32.SetForegroundWindow(hwnd)
    return hwnd


def _set_window_topmost(title, topmost=True):
    if os.name != "nt":
        return

    hwnd = _find_window(title)
    if not hwnd:
        return

    hwnd_insert_after = -1 if topmost else -2
    flags = 0x0001 | 0x0002 | 0x0010
    ctypes.windll.user32.SetWindowPos(hwnd, hwnd_insert_after, 0, 0, 0, 0, flags)


def _move_resize_window(title, x, y, width, height):
    try:
        cv2.resizeWindow(title, width, height)
        cv2.moveWindow(title, x, y)
    except cv2.error:
        return

    _set_window_topmost(title, True)


def _viewer_rect_from_state(state):
    hwnd = state.get("viewer_hwnd")
    rect = _get_window_rect(hwnd)
    if rect:
        return rect

    cached = state.get("viewer_rect")
    if cached:
        return cached

    screen_width, screen_height = _get_screen_size()
    return {"x": 0, "y": 0, "width": screen_width, "height": screen_height}


_FONT_CACHE = {}


def _get_overlay_font(size, bold=False):
    if PILImage is None or ImageDraw is None or ImageFont is None:
        return None

    key = (size, bold)
    if key in _FONT_CACHE:
        return _FONT_CACHE[key]

    candidates = [
        "C:\\Windows\\Fonts\\msyhbd.ttc" if bold else "C:\\Windows\\Fonts\\msyh.ttc",
        "C:\\Windows\\Fonts\\simhei.ttf",
        "C:\\Windows\\Fonts\\arialbd.ttf" if bold else "C:\\Windows\\Fonts\\arial.ttf",
    ]
    for path in candidates:
        if path and os.path.exists(path):
            try:
                font = ImageFont.truetype(path, size)
                _FONT_CACHE[key] = font
                return font
            except Exception:
                continue

    font = ImageFont.load_default()
    _FONT_CACHE[key] = font
    return font


def _draw_frame_texts(frame, items):
    if PILImage is None or ImageDraw is None or ImageFont is None:
        for item in items:
            text, x, y, size, color, bold = item
            cv2.putText(
                frame,
                text.encode("ascii", errors="ignore").decode("ascii"),
                (x, y + size),
                cv2.FONT_HERSHEY_SIMPLEX,
                max(0.45, size / 28.0),
                color,
                2 if bold else 1,
                cv2.LINE_AA,
            )
        return

    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
    image = PILImage.fromarray(rgb)
    draw = ImageDraw.Draw(image)
    for text, x, y, size, color, bold in items:
        font = _get_overlay_font(size, bold)
        rgb_color = (int(color[2]), int(color[1]), int(color[0]))
        draw.text((x, y), text, font=font, fill=rgb_color)
    frame[:, :] = cv2.cvtColor(np.asarray(image), cv2.COLOR_RGB2BGR)


def _add_info_row(parent, label, value, bg=UI_PANEL):
    row = tk.Frame(parent, bg=bg)
    row.pack(fill="x", padx=22, pady=5)
    tk.Label(row, text=label, bg=bg, fg=UI_MUTED, font=("Segoe UI", 10)).pack(side="left")
    tk.Label(row, text=value, bg=bg, fg=UI_TEXT, font=("Segoe UI", 10, "bold")).pack(side="right")


def _localized_hand(language, label, index):
    if label == "left":
        return _t(language, "hand_left")
    if label == "right":
        return _t(language, "hand_right")
    return _t(language, "hand_generic", index=index)


def _localized_kind(language, kind):
    if kind == "open":
        return _t(language, "kind_open")
    if kind == "fist":
        return _t(language, "kind_fist")
    return _t(language, "kind_unknown")


def _camera_action_text(language, hands):
    fists = [hand for hand in hands if hand["kind"] == "fist"]
    if len(fists) >= 2:
        return _t(language, "camera_action_scale")
    if any(hand["kind"] == "fist" for hand in hands):
        return _t(language, "camera_action_rotate")
    if any(hand["kind"] == "open" for hand in hands):
        return _t(language, "camera_action_move")
    return _t(language, "camera_action_idle")


def _draw_camera_overlay(frame, hands, mode, language, mirrored=False):
    height, width = frame.shape[:2]
    overlay = frame.copy()
    cv2.rectangle(overlay, (0, 0), (width, 74), (12, 18, 30), -1)
    cv2.rectangle(overlay, (0, max(0, height - 58)), (width, height), (12, 18, 30), -1)
    cv2.addWeighted(overlay, 0.58, frame, 0.42, 0, frame)

    mode_label = _t(language, "camera_mode_single" if mode == "single" else "camera_mode_dual")
    title = _t(language, "camera_title", mode=mode_label)
    text_items = [
        (title, 18, 12, 21, (255, 255, 255), True),
        (_t(language, "camera_tips"), 18, 44, 16, (185, 210, 245), False),
        (_camera_action_text(language, hands), 18, 80, 16, (110, 217, 158), False),
        (_t(language, "camera_keys"), 18, height - 38, 16, (170, 225, 190), False),
    ]

    for index, hand in enumerate(hands[:2]):
        center = hand["center"]
        x = int(max(0, min(1, center[0])) * width)
        y = int(max(0, min(1, center[1])) * height)
        if mirrored:
            x = width - 1 - x
        label = _localized_hand(language, hand["hand"], index + 1)
        kind = hand["kind"]
        color = (110, 217, 158) if kind == "open" else (90, 169, 255) if kind == "fist" else (190, 190, 190)
        cv2.circle(frame, (x, y), 9, color, -1, cv2.LINE_AA)
        text_items.append(
            (
                f"{label}: {_localized_kind(language, kind)}",
                min(width - 160, x + 12),
                max(94, y - 18),
                15,
                color,
                False,
            )
        )

    _draw_frame_texts(frame, text_items)


def _request_exit(state):
    state["restart"] = False
    state["running"] = False


def _request_restart(state, allow_restart):
    if allow_restart:
        state["restart"] = True
    state["running"] = False


def _handle_runtime_key(key, state, allow_restart):
    if key in (ord("a"), ord("A")):
        state["bg_white"] = not state["bg_white"]
        return "background"
    if key in (ord("s"), ord("S")):
        _toggle_camera_window(state)
        return "camera"
    if key in (ord("q"), ord("Q")):
        _request_exit(state)
        return "exit"
    if key in (27, 256):
        _request_restart(state, allow_restart)
        return "restart"
    return None


def _open_launcher():
    root = tk.Tk()
    root.title(_t("zh", "app_title"))
    root.configure(bg=UI_BG)
    root.minsize(860, 560)
    try:
        root.state("zoomed")
    except tk.TclError:
        root.attributes("-zoomed", True)
    root.resizable(True, True)

    started = {"value": False}
    selected_mode = {"value": "dual"}
    current_step = {"value": 0}
    language_var = tk.StringVar(value="zh")
    model_paths = {"left": "", "right": ""}
    rotate_var = tk.IntVar(value=50)
    translate_var = tk.IntVar(value=50)
    scale_var = tk.IntVar(value=50)

    root_frame = tk.Frame(root, bg=UI_BG)
    root_frame.pack(fill="both", expand=True)

    def language():
        return language_var.get()

    def clear(frame):
        for child in frame.winfo_children():
            child.destroy()

    def filename(path):
        return os.path.basename(path) if path else _t(language(), "not_selected")

    def set_step(next_step):
        current_step["value"] = max(0, min(2, next_step))
        render()

    def set_language(next_language):
        language_var.set(next_language)
        root.title(_t(language(), "app_title"))
        render()

    def choose_mode(mode):
        selected_mode["value"] = mode
        render()

    def choose_model(slot):
        title_key = "select_model_dialog"
        if slot == "left" and selected_mode["value"] == "dual":
            title_key = "select_left_model_dialog"
        elif slot == "right":
            title_key = "select_right_model_dialog"
        path = _pick_model_path(_t(language(), title_key), parent=root)
        if path:
            model_paths[slot] = path
            render()

    def validate_models():
        if selected_mode["value"] == "single":
            if not model_paths["left"]:
                messagebox.showwarning(_t(language(), "warning"), _t(language(), "missing_model"), parent=root)
                return False
            return True

        if not model_paths["left"] or not model_paths["right"]:
            messagebox.showwarning(_t(language(), "warning"), _t(language(), "missing_right_model"), parent=root)
            return False
        return True

    def begin():
        if not validate_models():
            return
        started["value"] = True
        root.destroy()

    def render_language_buttons(parent):
        box = tk.Frame(parent, bg=UI_BG)
        box.pack(side="right")
        tk.Label(box, text=_t(language(), "language"), bg=UI_BG, fg=UI_MUTED, font=("Segoe UI", 10)).pack(
            side="left", padx=(0, 8)
        )
        _make_button(box, "中文", lambda: set_language("zh"), "primary" if language() == "zh" else "secondary", width=6).pack(
            side="left", padx=3
        )
        _make_button(box, "EN", lambda: set_language("en"), "primary" if language() == "en" else "secondary", width=6).pack(
            side="left", padx=3
        )

    def render_stepper(parent):
        steps = ["step_mode", "step_models", "step_ready"]
        stepper = tk.Frame(parent, bg=UI_BG)
        stepper.pack(fill="x", pady=(28, 18))
        for index, key in enumerate(steps):
            active = index == current_step["value"]
            done = index < current_step["value"]
            color = UI_ACCENT if active else UI_SUCCESS if done else UI_BORDER
            fg = UI_TEXT if active or done else UI_MUTED
            item = tk.Frame(stepper, bg=UI_BG)
            item.pack(side="left", expand=True, fill="x")
            tk.Label(
                item,
                text=str(index + 1),
                bg=color,
                fg="#07111f" if active or done else UI_MUTED,
                width=3,
                font=("Segoe UI", 10, "bold"),
            ).pack(side="left")
            tk.Label(item, text=_t(language(), key), bg=UI_BG, fg=fg, font=("Segoe UI", 10, "bold")).pack(
                side="left", padx=8
            )

    def render_mode_card(parent, mode, title_key, desc_key):
        active = selected_mode["value"] == mode
        bg = UI_CARD if active else UI_PANEL
        border = UI_ACCENT if active else UI_BORDER
        card = tk.Frame(parent, bg=bg, highlightthickness=1, highlightbackground=border)
        card.pack(side="left", expand=True, fill="both", padx=8, pady=4)
        tk.Label(card, text=_t(language(), title_key), bg=bg, fg=UI_TEXT, font=("Segoe UI", 16, "bold")).pack(
            anchor="w", padx=22, pady=(20, 8)
        )
        tk.Label(
            card,
            text=_t(language(), desc_key),
            bg=bg,
            fg=UI_MUTED,
            font=("Segoe UI", 10),
            wraplength=280,
            justify="left",
        ).pack(anchor="w", padx=22, pady=(0, 20))
        _make_button(
            card,
            _t(language(), "selected" if active else "choose"),
            lambda: choose_mode(mode),
            "primary" if active else "secondary",
            width=12,
        ).pack(anchor="w", padx=22, pady=(0, 22))

    def render_gesture_guide(parent):
        guide = tk.Frame(parent, bg=UI_PANEL)
        guide.pack(fill="x", padx=28, pady=(6, 8))
        tk.Label(
            guide,
            text=_t(language(), "gesture_guide_title"),
            bg=UI_PANEL,
            fg=UI_TEXT,
            font=("Segoe UI", 13, "bold"),
        ).pack(anchor="w", pady=(0, 10))

        cards = tk.Frame(guide, bg=UI_PANEL)
        cards.pack(fill="x")
        card_specs = [
            ("gesture_two_fists_title", "gesture_two_fists_body"),
            ("gesture_one_fist_title", "gesture_one_fist_body"),
            ("gesture_open_hand_title", "gesture_open_hand_body"),
            ("gesture_shortcuts_title", "gesture_shortcuts_body"),
        ]
        for index, (title_key, body_key) in enumerate(card_specs):
            card = tk.Frame(cards, bg=UI_CARD, highlightthickness=1, highlightbackground=UI_BORDER)
            card.pack(side="left", expand=True, fill="both", padx=(0 if index == 0 else 8, 0))
            tk.Label(
                card,
                text=_t(language(), title_key),
                bg=UI_CARD,
                fg=UI_TEXT,
                font=("Segoe UI", 10, "bold"),
            ).pack(anchor="w", padx=14, pady=(12, 6))
            tk.Label(
                card,
                text=_t(language(), body_key),
                bg=UI_CARD,
                fg=UI_MUTED,
                font=("Segoe UI", 9),
                justify="left",
                wraplength=300,
            ).pack(anchor="w", padx=14, pady=(0, 12))

    def render_model_row(parent, slot, label_key):
        row = tk.Frame(parent, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        row.pack(fill="x", padx=22, pady=8)
        info = tk.Frame(row, bg=UI_PANEL)
        info.pack(side="left", fill="x", expand=True, padx=18, pady=14)
        tk.Label(info, text=_t(language(), label_key), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 11, "bold")).pack(
            anchor="w"
        )
        tk.Label(
            info,
            text=filename(model_paths[slot]),
            bg=UI_PANEL,
            fg=UI_SUCCESS if model_paths[slot] else UI_MUTED,
            font=("Segoe UI", 10),
            wraplength=500,
            justify="left",
        ).pack(anchor="w", pady=(5, 0))
        actions = tk.Frame(row, bg=UI_PANEL)
        actions.pack(side="right", padx=18)
        _make_button(
            actions,
            _t(language(), "reselect" if model_paths[slot] else "choose"),
            lambda: choose_model(slot),
            "primary" if not model_paths[slot] else "secondary",
            width=10,
        ).pack(side="left", padx=(0, 8))
        _make_button(actions, _t(language(), "clear"), lambda: (model_paths.__setitem__(slot, ""), render()), "secondary", width=8).pack(
            side="left"
        )

    def render_slider(parent, label_key, variable):
        row = tk.Frame(parent, bg=UI_PANEL)
        row.pack(fill="x", padx=22, pady=8)
        tk.Label(row, text=_t(language(), label_key), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 10, "bold"), width=10, anchor="w").pack(
            side="left"
        )
        slider = tk.Scale(
            row,
            from_=0,
            to=100,
            orient="horizontal",
            variable=variable,
            length=360,
            bg=UI_PANEL,
            fg=UI_MUTED,
            activebackground=UI_ACCENT,
            troughcolor=UI_CARD,
            highlightthickness=0,
            relief="flat",
            showvalue=True,
        )
        slider.pack(side="left", fill="x", expand=True, padx=(12, 0))

    def render_content(parent):
        card = tk.Frame(parent, bg=UI_PANEL, highlightthickness=1, highlightbackground=UI_BORDER)
        card.pack(fill="both", expand=True)

        if current_step["value"] == 0:
            tk.Label(card, text=_t(language(), "mode_title"), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 22, "bold")).pack(
                anchor="w", padx=28, pady=(28, 8)
            )
            tk.Label(
                card,
                text=_t(language(), "mode_subtitle"),
                bg=UI_PANEL,
                fg=UI_MUTED,
                font=("Segoe UI", 11),
                wraplength=720,
                justify="left",
            ).pack(anchor="w", padx=28, pady=(0, 24))
            cards = tk.Frame(card, bg=UI_PANEL)
            cards.pack(fill="both", expand=True, padx=20, pady=(0, 12))
            render_mode_card(cards, "single", "single_model", "single_model_desc")
            render_mode_card(cards, "dual", "dual_model", "dual_model_desc")
            render_gesture_guide(card)
            footer = tk.Frame(card, bg=UI_PANEL)
            footer.pack(fill="x", padx=28, pady=(8, 24))
            _make_button(footer, _t(language(), "next"), lambda: set_step(1), "primary", width=12).pack(side="right")
            return

        if current_step["value"] == 1:
            tk.Label(card, text=_t(language(), "model_title"), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 22, "bold")).pack(
                anchor="w", padx=28, pady=(28, 8)
            )
            tk.Label(
                card,
                text=_t(language(), "model_subtitle"),
                bg=UI_PANEL,
                fg=UI_MUTED,
                font=("Segoe UI", 11),
                wraplength=760,
                justify="left",
            ).pack(anchor="w", padx=28, pady=(0, 14))
            if selected_mode["value"] == "single":
                render_model_row(card, "left", "model_single")
            else:
                render_model_row(card, "left", "model_left")
                render_model_row(card, "right", "model_right")
            tk.Label(card, text=_t(language(), "supported_formats"), bg=UI_PANEL, fg=UI_MUTED, font=("Segoe UI", 10)).pack(
                anchor="w", padx=28, pady=(8, 0)
            )
            footer = tk.Frame(card, bg=UI_PANEL)
            footer.pack(fill="x", padx=28, pady=(24, 24))
            _make_button(footer, _t(language(), "back"), lambda: set_step(0), "secondary", width=12).pack(side="left")
            _make_button(
                footer,
                _t(language(), "next"),
                lambda: set_step(2) if validate_models() else None,
                "primary",
                width=12,
            ).pack(side="right")
            return

        tk.Label(card, text=_t(language(), "settings_title"), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 22, "bold")).pack(
            anchor="w", padx=28, pady=(28, 8)
        )
        tk.Label(
            card,
            text=_t(language(), "settings_subtitle"),
            bg=UI_PANEL,
            fg=UI_MUTED,
            font=("Segoe UI", 11),
            wraplength=760,
            justify="left",
        ).pack(anchor="w", padx=28, pady=(0, 14))
        summary = tk.Frame(card, bg=UI_CARD, highlightthickness=1, highlightbackground=UI_BORDER)
        summary.pack(fill="x", padx=22, pady=(0, 16))
        tk.Label(summary, text=_t(language(), "summary"), bg=UI_CARD, fg=UI_TEXT, font=("Segoe UI", 12, "bold")).pack(
            anchor="w", padx=18, pady=(14, 6)
        )
        _add_info_row(
            summary,
            _t(language(), "mode_summary"),
            _t(language(), "single_model" if selected_mode["value"] == "single" else "dual_model"),
            UI_CARD,
        )
        _add_info_row(summary, _t(language(), "file_summary"), filename(model_paths["left"]), UI_CARD)
        if selected_mode["value"] == "dual":
            _add_info_row(summary, _t(language(), "model_right"), filename(model_paths["right"]), UI_CARD)

        render_slider(card, "rotate", rotate_var)
        render_slider(card, "translate", translate_var)
        render_slider(card, "scale", scale_var)
        tk.Label(card, text=_t(language(), "slider_hint"), bg=UI_PANEL, fg=UI_MUTED, font=("Segoe UI", 10)).pack(
            anchor="w", padx=28, pady=(4, 0)
        )

        footer = tk.Frame(card, bg=UI_PANEL)
        footer.pack(fill="x", padx=28, pady=(20, 24))
        _make_button(footer, _t(language(), "back"), lambda: set_step(1), "secondary", width=12).pack(side="left")
        _make_button(footer, _t(language(), "start"), begin, "primary", width=14).pack(side="right")

    def render():
        clear(root_frame)
        language_code = language()
        root.title(_t(language_code, "app_title"))

        container = tk.Frame(root_frame, bg=UI_BG)
        container.pack(fill="both", expand=True, padx=64, pady=40)

        header = tk.Frame(container, bg=UI_BG)
        header.pack(fill="x")
        title_box = tk.Frame(header, bg=UI_BG)
        title_box.pack(side="left", fill="x", expand=True)
        tk.Label(title_box, text=_t(language_code, "hero_title"), bg=UI_BG, fg=UI_TEXT, font=("Segoe UI", 30, "bold")).pack(
            anchor="w"
        )
        tk.Label(title_box, text=_t(language_code, "hero_subtitle"), bg=UI_BG, fg=UI_MUTED, font=("Segoe UI", 12)).pack(
            anchor="w", pady=(4, 0)
        )
        render_language_buttons(header)
        render_stepper(container)
        render_content(container)

    root.bind("<F11>", lambda _e: root.attributes("-fullscreen", not root.attributes("-fullscreen")))
    root.bind("<Escape>", lambda _e: root.attributes("-fullscreen", False))

    render()
    root.mainloop()

    if not started["value"]:
        return None

    return {
        "mode": selected_mode["value"],
        "model_paths": [model_paths["left"]] if selected_mode["value"] == "single" else [model_paths["left"], model_paths["right"]],
        "language": language(),
        "rotate": _slider_to_multiplier(rotate_var.get()),
        "translate": _slider_to_multiplier(translate_var.get()),
        "scale": _slider_to_multiplier(scale_var.get()),
    }


def _create_loading_window(language):
    root = tk.Tk()
    _configure_dialog(root, _t(language, "loading_title"), 520, 360)
    root.attributes("-topmost", True)

    card = _make_panel(root, fill="both", expand=True, padx=18, pady=18)
    tk.Label(card, text=_t(language, "loading_title"), bg=UI_PANEL, fg=UI_TEXT, font=("Segoe UI", 18, "bold")).pack(
        anchor="w", padx=24, pady=(24, 6)
    )
    tk.Label(
        card,
        text=_t(language, "loading_subtitle"),
        bg=UI_PANEL,
        fg=UI_MUTED,
        font=("Segoe UI", 10),
        wraplength=420,
        justify="left",
    ).pack(anchor="w", padx=24, pady=(0, 18))

    message_var = tk.StringVar(value="")
    tk.Label(card, textvariable=message_var, bg=UI_PANEL, fg=UI_ACCENT, font=("Segoe UI", 11, "bold")).pack(
        anchor="w", padx=24, pady=(0, 12)
    )

    step_keys = ["loading_model", "loading_viewer", "loading_camera", "loading_hand", "loading_ready"]
    labels = []
    for index, key in enumerate(step_keys):
        row = tk.Frame(card, bg=UI_PANEL)
        row.pack(fill="x", padx=24, pady=5)
        number = tk.Label(row, text=str(index + 1), bg=UI_CARD, fg=UI_MUTED, width=3, font=("Segoe UI", 10, "bold"))
        number.pack(side="left")
        label = tk.Label(row, text=_t(language, key), bg=UI_PANEL, fg=UI_MUTED, font=("Segoe UI", 10))
        label.pack(side="left", padx=10)
        labels.append((number, label, key))

    root.update_idletasks()
    root.update()
    return {"root": root, "message": message_var, "labels": labels, "language": language}


def _set_loading_step(state, step_index):
    if not state:
        return
    root = state["root"]
    labels = state["labels"]
    language = state["language"]
    if step_index < len(labels):
        state["message"].set(_t(language, labels[step_index][2]))

    for index, (number, label, _key) in enumerate(labels):
        if index < step_index:
            number.configure(bg=UI_SUCCESS, fg="#07111f")
            label.configure(fg=UI_SUCCESS)
        elif index == step_index:
            number.configure(bg=UI_ACCENT, fg="#07111f")
            label.configure(fg=UI_TEXT)
        else:
            number.configure(bg=UI_CARD, fg=UI_MUTED)
            label.configure(fg=UI_MUTED)

    root.update_idletasks()
    root.update()


def _close_loading_window(state):
    if not state:
        return
    try:
        state["root"].destroy()
    except tk.TclError:
        pass


def _show_error_message(language, message, parent=None):
    temp_root = None
    if parent is None:
        temp_root = tk.Tk()
        temp_root.withdraw()
        parent = temp_root
    try:
        messagebox.showerror(_t(language, "error_title"), message, parent=parent)
    finally:
        if temp_root is not None:
            temp_root.destroy()


def _run_viewer(
    model_paths,
    mode,
    rotate_multiplier,
    translate_multiplier,
    scale_multiplier,
    bg_color,
    camera_index,
    allow_restart,
    language,
):
    loading = _create_loading_window(language)
    try:
        _set_loading_step(loading, 0)
        geom_left = _load_model(model_paths[0])
        geom_right = None if mode == "single" else _load_model(model_paths[1])
    except Exception as exc:
        message = _t(language, "error_model", error=exc)
        print(message)
        _show_error_message(language, message, loading["root"] if loading else None)
        _close_loading_window(loading)
        return 1, False

    _center_geometry(geom_left)
    if mode == "dual":
        _center_geometry(geom_right)
        left_x, right_x = _initial_offsets(geom_left, geom_right)
        geom_left.translate([left_x, 0.0, 0.0], relative=True)
        geom_right.translate([right_x, 0.0, 0.0], relative=True)

    _set_loading_step(loading, 1)
    viewer_window_name = "Gesture 3D"
    screen_width, screen_height = _get_screen_size()
    vis = o3d.visualization.VisualizerWithKeyCallback()
    vis.create_window(window_name=viewer_window_name, width=screen_width, height=screen_height, left=0, top=0)
    vis.add_geometry(geom_left)
    if mode == "dual":
        vis.add_geometry(geom_right)
    viewer_hwnd = _maximize_window(viewer_window_name)
    viewer_rect = _get_window_rect(viewer_hwnd) or {"x": 0, "y": 0, "width": screen_width, "height": screen_height}

    state = {
        "bg_white": bg_color == "white",
        "running": True,
        "restart": False,
        "viewer_window_name": viewer_window_name,
        "viewer_hwnd": viewer_hwnd,
        "viewer_rect": viewer_rect,
        "cam_visible": False,
        "cam_window_name": "Camera",
        "cam_aspect": None,
        "cam_window_width": 380,
        "cam_window_height": 285,
        "cam_window_last_size": None,
        "cam_margin": 24,
        "cam_title_offset": 44,
    }

    def sync_background(vis_obj):
        color = [1.0, 1.0, 1.0] if state["bg_white"] else [0.0, 0.0, 0.0]
        vis_obj.get_render_option().background_color = np.asarray(color, dtype=np.float64)

    def on_key_a(vis_obj):
        _handle_runtime_key(ord("A"), state, allow_restart)
        sync_background(vis_obj)
        return False

    def on_key_q(vis_obj):
        _handle_runtime_key(ord("Q"), state, allow_restart)
        return False

    def on_key_s(vis_obj):
        _handle_runtime_key(ord("S"), state, allow_restart)
        return False

    def on_key_esc(vis_obj):
        _handle_runtime_key(256, state, allow_restart)
        return False

    vis.register_key_callback(ord("A"), on_key_a)
    vis.register_key_callback(ord("Q"), on_key_q)
    vis.register_key_callback(ord("S"), on_key_s)
    vis.register_key_callback(ord("a"), on_key_a)
    vis.register_key_callback(ord("q"), on_key_q)
    vis.register_key_callback(ord("s"), on_key_s)
    vis.register_key_callback(256, on_key_esc)
    vis.register_key_callback(27, on_key_esc)

    initial_bg = [1.0, 1.0, 1.0] if state["bg_white"] else [0.0, 0.0, 0.0]
    vis.get_render_option().background_color = np.asarray(initial_bg, dtype=np.float64)

    bbox_left = geom_left.get_axis_aligned_bounding_box()
    scene_scale_left = max(1.0, float(np.linalg.norm(bbox_left.get_extent())))
    scene_scale_right = scene_scale_left
    if mode == "dual":
        bbox_right = geom_right.get_axis_aligned_bounding_box()
        scene_scale_right = max(1.0, float(np.linalg.norm(bbox_right.get_extent())))

    cap_backend = cv2.CAP_DSHOW if os.name == "nt" else 0
    _set_loading_step(loading, 2)
    cap = cv2.VideoCapture(camera_index, cap_backend)
    if not cap.isOpened():
        message = _t(language, "error_camera")
        print(message)
        _show_error_message(language, message, loading["root"] if loading else None)
        _close_loading_window(loading)
        vis.destroy_window()
        return 1, False

    _set_loading_step(loading, 3)
    landmarker = _load_hand_landmarker()
    if landmarker is None:
        message = _t(language, "error_hand_model")
        _show_error_message(language, message, loading["root"] if loading else None)
        _close_loading_window(loading)
        cap.release()
        vis.destroy_window()
        return 1, False
    _set_loading_step(loading, 4)
    time.sleep(0.18)
    _close_loading_window(loading)

    prev_scale_dist = None
    prev_rot_pos = {"left": None, "right": None}
    prev_trans_pos = {"left": None, "right": None}
    smoothed_pos = {"left": None, "right": None}

    rotate_sensitivity = math.pi * 1.2 * rotate_multiplier
    translate_sensitivity = 0.8 * translate_multiplier
    smooth_alpha = 0.35
    deadzone = 0.004

    try:
        while state["running"]:
            ok, frame = cap.read()
            if not ok:
                time.sleep(0.01)
                continue

            if state["cam_aspect"] is None:
                h, w = frame.shape[:2]
                if h > 0:
                    state["cam_aspect"] = w / float(h)
                    state["cam_window_height"] = max(
                        1, int(round(state["cam_window_width"] / state["cam_aspect"]))
                    )
                _ensure_camera_window(state)

            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            mp_image = Image(image_format=ImageFormat.SRGB, data=frame_rgb)
            results = landmarker.detect_for_video(mp_image, int(time.time() * 1000))

            hands = []
            if results.hand_landmarks:
                for idx, hand_lms in enumerate(results.hand_landmarks):
                    kind = _classify_hand(hand_lms)
                    center = _hand_center(hand_lms)
                    label = None
                    if results.handedness and idx < len(results.handedness):
                        label = _hand_label(results.handedness[idx])
                    hands.append({"kind": kind, "center": center, "hand": label})

            if mode == "single":
                fists = [h for h in hands if h["kind"] == "fist"]
                if len(fists) >= 2:
                    p1 = fists[0]["center"]
                    p2 = fists[1]["center"]
                    dist = _dist(p1, p2)
                    if prev_scale_dist is None:
                        prev_scale_dist = dist
                    else:
                        if prev_scale_dist > 1e-6:
                            ratio = dist / prev_scale_dist
                            ratio = 1.0 + (ratio - 1.0) * scale_multiplier
                            max_step = 0.1 * scale_multiplier
                            ratio = max(1.0 - max_step, min(1.0 + max_step, ratio))
                            geom_left.scale(ratio, center=geom_left.get_center())
                    prev_scale_dist = dist
                    prev_rot_pos["right"] = None
                    prev_trans_pos["right"] = None
                    smoothed_pos["right"] = None
                else:
                    prev_scale_dist = None
                    right = next((h for h in hands if h["hand"] == "right"), None)
                    if right is None:
                        prev_rot_pos["right"] = None
                        prev_trans_pos["right"] = None
                        smoothed_pos["right"] = None
                    else:
                        smoothed = _smooth_vec(smoothed_pos["right"], right["center"], smooth_alpha)
                        smoothed_pos["right"] = smoothed
                        if right["kind"] == "fist":
                            pos = smoothed
                            if prev_rot_pos["right"] is not None:
                                delta = pos - prev_rot_pos["right"]
                                if _dist(delta, np.zeros(3, dtype=np.float32)) < deadzone:
                                    delta = np.zeros(3, dtype=np.float32)
                                rot_x = delta[1] * rotate_sensitivity
                                rot_y = delta[0] * rotate_sensitivity
                                R = o3d.geometry.get_rotation_matrix_from_xyz([rot_x, rot_y, 0.0])
                                geom_left.rotate(R, center=geom_left.get_center())
                            prev_rot_pos["right"] = pos
                            prev_trans_pos["right"] = None
                        elif right["kind"] == "open":
                            pos = smoothed
                            if prev_trans_pos["right"] is not None:
                                delta = pos - prev_trans_pos["right"]
                                if _dist(delta, np.zeros(3, dtype=np.float32)) < deadzone:
                                    delta = np.zeros(3, dtype=np.float32)
                                translation = np.array([-delta[0], -delta[1], 0.0], dtype=np.float64)
                                translation *= translate_sensitivity * scene_scale_left
                                geom_left.translate(translation, relative=True)
                            prev_trans_pos["right"] = pos
                            prev_rot_pos["right"] = None
            else:
                fists = [h for h in hands if h["kind"] == "fist"]
                if len(fists) >= 2:
                    p1 = fists[0]["center"]
                    p2 = fists[1]["center"]
                    dist = _dist(p1, p2)
                    if prev_scale_dist is None:
                        prev_scale_dist = dist
                    else:
                        if prev_scale_dist > 1e-6:
                            ratio = dist / prev_scale_dist
                            ratio = 1.0 + (ratio - 1.0) * scale_multiplier
                            max_step = 0.1 * scale_multiplier
                            ratio = max(1.0 - max_step, min(1.0 + max_step, ratio))
                            center = _group_center(geom_left, geom_right)
                            geom_left.scale(ratio, center=center)
                            geom_right.scale(ratio, center=center)
                    prev_scale_dist = dist
                    prev_rot_pos["left"] = None
                    prev_rot_pos["right"] = None
                    prev_trans_pos["left"] = None
                    prev_trans_pos["right"] = None
                    smoothed_pos["left"] = None
                    smoothed_pos["right"] = None
                else:
                    prev_scale_dist = None
                    present = set()
                    for hand in hands:
                        label = hand["hand"]
                        if label not in ("left", "right"):
                            continue
                        present.add(label)
                        target = geom_left if label == "left" else geom_right
                        smoothed = _smooth_vec(smoothed_pos[label], hand["center"], smooth_alpha)
                        smoothed_pos[label] = smoothed
                        if hand["kind"] == "fist":
                            pos = smoothed
                            if prev_rot_pos[label] is not None:
                                delta = pos - prev_rot_pos[label]
                                if _dist(delta, np.zeros(3, dtype=np.float32)) < deadzone:
                                    delta = np.zeros(3, dtype=np.float32)
                                rot_x = delta[1] * rotate_sensitivity
                                rot_y = delta[0] * rotate_sensitivity
                                R = o3d.geometry.get_rotation_matrix_from_xyz([rot_x, rot_y, 0.0])
                                target.rotate(R, center=target.get_center())
                            prev_rot_pos[label] = pos
                            prev_trans_pos[label] = None
                        elif hand["kind"] == "open":
                            pos = smoothed
                            if prev_trans_pos[label] is not None:
                                delta = pos - prev_trans_pos[label]
                                if _dist(delta, np.zeros(3, dtype=np.float32)) < deadzone:
                                    delta = np.zeros(3, dtype=np.float32)
                                translation = np.array([-delta[0], -delta[1], 0.0], dtype=np.float64)
                                scale = scene_scale_left if label == "left" else scene_scale_right
                                translation *= translate_sensitivity * scale
                                target.translate(translation, relative=True)
                            prev_trans_pos[label] = pos
                            prev_rot_pos[label] = None

                    for label in ("left", "right"):
                        if label not in present:
                            prev_rot_pos[label] = None
                            prev_trans_pos[label] = None
                            smoothed_pos[label] = None

            if state["cam_visible"]:
                display_frame = cv2.flip(frame, 1)
                _draw_camera_overlay(display_frame, hands, mode, language, mirrored=True)
                cv2.imshow(state["cam_window_name"], display_frame)
                _enforce_camera_aspect(state)
                key = cv2.waitKey(1) & 0xFF
                action = _handle_runtime_key(key, state, allow_restart)
                if action == "background":
                    sync_background(vis)

            vis.update_geometry(geom_left)
            if mode == "dual":
                vis.update_geometry(geom_right)
            if not vis.poll_events():
                break
            vis.update_renderer()
    finally:
        landmarker.close()
        cap.release()
        vis.destroy_window()

    return 0, state["restart"]


def main():
    parser = argparse.ArgumentParser(description="Gesture-controlled 3D viewer")
    parser.add_argument("models", nargs="*", help="Paths to up to two 3D model files")
    parser.add_argument("--bg", choices=["black", "white"], default="black")
    parser.add_argument("--camera", type=int, default=0)
    parser.add_argument("--no-launcher", action="store_true", help="Skip the launcher UI")
    parser.add_argument("--rotate-sensitivity", type=float, default=1.0)
    parser.add_argument("--translate-sensitivity", type=float, default=1.0)
    parser.add_argument("--scale-sensitivity", type=float, default=1.0)
    parser.add_argument("--language", choices=["zh", "en"], default="zh")
    args = parser.parse_args()

    base_model_paths = list(args.models)
    if len(base_model_paths) > 2:
        print("Please provide at most two model paths.")
        return 1

    while True:
        model_paths = list(base_model_paths)
        launcher_settings = None
        if not args.no_launcher and len(base_model_paths) == 0:
            launcher_settings = _open_launcher()
            if launcher_settings is None:
                return 0
            model_paths = list(launcher_settings.get("model_paths", []))

        rotate_multiplier = args.rotate_sensitivity
        translate_multiplier = args.translate_sensitivity
        scale_multiplier = args.scale_sensitivity
        language = args.language
        if launcher_settings:
            language = launcher_settings.get("language", language)
            if rotate_multiplier == 1.0:
                rotate_multiplier = launcher_settings["rotate"]
            if translate_multiplier == 1.0:
                translate_multiplier = launcher_settings["translate"]
            if scale_multiplier == 1.0:
                scale_multiplier = launcher_settings["scale"]

        mode = launcher_settings["mode"] if launcher_settings else None
        if mode is None:
            if args.no_launcher and len(model_paths) == 1:
                mode = "single"
            else:
                mode = "dual"

        if mode == "single":
            if len(model_paths) == 0:
                first = _pick_model_path("Select model")
                if not first:
                    print("No model selected.")
                    return 1
                model_paths = [first]
            elif len(model_paths) > 1:
                print("Please provide only one model for single-model mode.")
                return 1
        else:
            if len(model_paths) == 0:
                first = _pick_model_path("Select left model")
                if not first:
                    print("No model selected.")
                    return 1
                second = _pick_model_path("Select right model")
                if not second:
                    print("No second model selected.")
                    return 1
                model_paths = [first, second]
            elif len(model_paths) == 1:
                second = _pick_model_path("Select right model")
                if not second:
                    print("No second model selected.")
                    return 1
                model_paths.append(second)

        allow_restart = not args.no_launcher and len(base_model_paths) == 0
        exit_code, restart = _run_viewer(
            model_paths,
            mode,
            rotate_multiplier,
            translate_multiplier,
            scale_multiplier,
            args.bg,
            args.camera,
            allow_restart,
            language,
        )
        if exit_code != 0:
            return exit_code
        if not (restart and allow_restart):
            break

    return 0


if __name__ == "__main__":
    sys.exit(main())
