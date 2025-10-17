import pyautogui
from typing import List, Tuple, Optional


class CursorController:
    """Cursor control with camera→screen mapping, smoothing, and simple gesture helpers."""

    def __init__(
        self,
        *,
        camera_width: int = 640,
        camera_height: int = 480,
        invert_y: bool = False,
        smoothing_alpha: float = 0.25,
    ) -> None:
        pyautogui.FAILSAFE = False
        screen_size = pyautogui.size()
        self.screen_width: int = int(screen_size[0])
        self.screen_height: int = int(screen_size[1])
        self.camera_width: int = camera_width
        self.camera_height: int = camera_height
        self.invert_y: bool = invert_y
        self.smoothing_alpha: float = max(0.0, min(1.0, smoothing_alpha))
        self._prev_x: Optional[int] = None
        self._prev_y: Optional[int] = None

    def _map_to_screen(self, x: int, y: int) -> Tuple[int, int]:
        mapped_x = int((x / max(1, self.camera_width)) * (self.screen_width - 1))
        y_source = (self.camera_height - y) if self.invert_y else y
        mapped_y = int((y_source / max(1, self.camera_height)) * (self.screen_height - 1))
        # Clamp to screen bounds
        mapped_x = max(0, min(self.screen_width - 1, mapped_x))
        mapped_y = max(0, min(self.screen_height - 1, mapped_y))
        return mapped_x, mapped_y

    def move_cursor(self, cam_x: int, cam_y: int) -> Tuple[int, int]:
        target_x, target_y = self._map_to_screen(cam_x, cam_y)
        if self._prev_x is None or self._prev_y is None:
            smoothed_x, smoothed_y = target_x, target_y
        else:
            a = self.smoothing_alpha
            smoothed_x = int(a * self._prev_x + (1.0 - a) * target_x)
            smoothed_y = int(a * self._prev_y + (1.0 - a) * target_y)

        self._prev_x, self._prev_y = smoothed_x, smoothed_y
        pyautogui.moveTo(smoothed_x, smoothed_y, duration=0)
        return smoothed_x, smoothed_y

    def click(self, button: str = "left") -> None:
        pyautogui.click(button=button)

    # --- Gesture helpers ---
    @staticmethod
    def is_index_finger_up(landmarks: List[Tuple[int, int]]) -> bool:
        # Require full set of 21 landmarks
        if not landmarks or len(landmarks) < 21:
            return False
        # MediaPipe indices
        tip_idx, pip_idx = 8, 6
        mid_tip, mid_pip = 12, 10
        ring_tip, ring_pip = 16, 14
        pinky_tip, pinky_pip = 20, 18

        # In image coords, smaller y means higher (finger up)
        index_up = landmarks[tip_idx][1] < landmarks[pip_idx][1]
        middle_down = landmarks[mid_tip][1] > landmarks[mid_pip][1]
        ring_down = landmarks[ring_tip][1] > landmarks[ring_pip][1]
        pinky_down = landmarks[pinky_tip][1] > landmarks[pinky_pip][1]
        return bool(index_up and middle_down and ring_down and pinky_down)

    @staticmethod
    def is_fist(landmarks: List[Tuple[int, int]]) -> bool:
        if not landmarks or len(landmarks) < 21:
            return False
        # Consider fingers curled if tip y is greater (lower on image) than PIP y
        pairs = [(8, 6), (12, 10), (16, 14), (20, 18)]
        folded = 0
        for tip, pip in pairs:
            if landmarks[tip][1] > landmarks[pip][1]:
                folded += 1
        return folded >= 4


