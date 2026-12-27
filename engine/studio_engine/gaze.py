"""Gaze samples for rough_cut (flagged): is the speaker looking at the camera, a few times per second.

Off unless STUDIO_ENGINE_GAZE_DETECTION=1 and the job asks for it (params.gazeDetection). Uses MediaPipe Face
Landmarker (pinned asset `face-landmarker`, Apache-2.0, CPU). Frames are decoded at SAMPLE_FPS, scaled down and
dropped right after: per frame only a yes/no is kept. No landmarks, no face representation and no identity are
stored or returned (surveillance and identity recognition are out of scope in the model cards).

The thresholds are a first calibration on talking-head footage: they only send a phrase to `review`.
"""

from __future__ import annotations

import importlib
import math
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

from studio_engine import assets, media
from studio_engine.config import Config
from studio_engine.errors import EngineError

SAMPLE_FPS = 4
SHORT_SIDE = 480
# Looking at the camera: head turned less than this, and eyes not clearly to a side, down or up.
YAW_MAX_DEG = 25.0
SIDE_GAZE_MAX = 0.40
DOWN_GAZE_MAX = 0.55
UP_GAZE_MAX = 0.45
# Closing the eyes also raises the "look down" scores: a blink is not looking away.
BLINK_MIN = 0.35

Sample = tuple[int, bool | None]


def looking_at_camera(yaw_deg: float, side: float, down: float, up: float, blink: float) -> bool:
    if abs(yaw_deg) > YAW_MAX_DEG or abs(side) > SIDE_GAZE_MAX or up > UP_GAZE_MAX:
        return False
    return not (down > DOWN_GAZE_MAX and blink < BLINK_MIN)


def signals(blendshapes: dict[str, float], matrix: Sequence[Sequence[float]]) -> tuple[float, float, float, float,
                                                                                     float]:
    """(yaw degrees, sideways gaze -1..1, down, up, blink) from one face's blendshapes and transform matrix."""
    yaw = math.degrees(math.atan2(-matrix[2][0], math.hypot(matrix[2][1], matrix[2][2])))
    side = ((blendshapes.get("eyeLookOutLeft", 0.0) + blendshapes.get("eyeLookInRight", 0.0))
            - (blendshapes.get("eyeLookInLeft", 0.0) + blendshapes.get("eyeLookOutRight", 0.0))) / 2
    down = (blendshapes.get("eyeLookDownLeft", 0.0) + blendshapes.get("eyeLookDownRight", 0.0)) / 2
    up = (blendshapes.get("eyeLookUpLeft", 0.0) + blendshapes.get("eyeLookUpRight", 0.0)) / 2
    blink = (blendshapes.get("eyeBlinkLeft", 0.0) + blendshapes.get("eyeBlinkRight", 0.0)) / 2
    return yaw, side, down, up, blink


def frame_size(width: int, height: int, rotation: int) -> tuple[int, int]:
    """Decoded size after autorotation, scaled so the short side is SHORT_SIDE (even numbers)."""
    if rotation in (90, 270):
        width, height = height, width
    scale = SHORT_SIDE / min(width, height)
    return max(2, round(width * scale / 2) * 2), max(2, round(height * scale / 2) * 2)


def windows(width: int, height: int) -> list[tuple[int, int]]:
    """Horizontal (x0, side) windows to look in. The detector is a close-range model: in a wide frame the face is
    small, so a landscape frame is searched in square windows (centre first), like the current editor."""
    if width <= height * 1.2:
        return [(0, width)]
    side = height
    return [((width - side) // 2, side), (0, side), (width - side, side)]


def _landmarker(model: Path) -> Any:
    try:
        mp = importlib.import_module("mediapipe")
        vision = importlib.import_module("mediapipe.tasks.python.vision")
        base = importlib.import_module("mediapipe.tasks.python")
    except ImportError:
        raise EngineError("internal", "gaze detection is not installed") from None
    opts = vision.FaceLandmarkerOptions(
        base_options=base.BaseOptions(model_asset_path=str(model)), running_mode=vision.RunningMode.IMAGE,
        num_faces=1, output_face_blendshapes=True, output_facial_transformation_matrixes=True,
        min_face_detection_confidence=0.4, min_face_presence_confidence=0.4)
    return mp, vision.FaceLandmarker.create_from_options(opts)


def analyze(cfg: Config, src: Path, width: int, height: int, rotation: int, duration_ms: int, deadline: float,
            log: Callable[[str], None], progress: Callable[[float], None]) -> list[Sample]:
    model = assets.ensure(cfg.models_dir, "face-landmarker", cfg.asset_downloads, log)
    np = importlib.import_module("numpy")
    mp, det = _landmarker(model / "face_landmarker.task")
    w, h = frame_size(width, height, rotation)
    looks = windows(w, h)
    args = [*media.ffmpeg_head(cfg), "-i", str(src), "-map", "0:v:0", "-an", "-sn",
            "-vf", f"fps={SAMPLE_FPS},scale={w}:{h}", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    out: list[Sample] = []
    total = max(1, duration_ms * SAMPLE_FPS // 1000)
    try:
        for n, buf in enumerate(media.stream_frames(args, w * h * 3, deadline)):
            frame = np.frombuffer(buf, np.uint8).reshape(h, w, 3)
            looking: bool | None = None
            for x0, side in looks:
                crop = np.ascontiguousarray(frame[:, x0:x0 + side])
                res = det.detect(mp.Image(image_format=mp.ImageFormat.SRGB, data=crop))
                if res.face_landmarks:
                    bs = {c.category_name: float(c.score) for c in res.face_blendshapes[0]}
                    looking = looking_at_camera(*signals(bs, res.facial_transformation_matrixes[0].tolist()))
                    break
            out.append((n * 1000 // SAMPLE_FPS, looking))
            if n % (SAMPLE_FPS * 10) == 0:
                progress(min(1.0, n / total))
    finally:
        det.close()
    return out
