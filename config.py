"""Basic configuration for the gesture-controlled cursor project."""

# Camera
CAMERA_INDEX: int = 0
FRAME_WIDTH: int = 640
FRAME_HEIGHT: int = 480

# MediaPipe Hands
MAX_NUM_HANDS: int = 1
MIN_DETECTION_CONFIDENCE: float = 0.5
MIN_TRACKING_CONFIDENCE: float = 0.5

# Web server
SERVER_HOST: str = "0.0.0.0"
SERVER_PORT: int = 8000


