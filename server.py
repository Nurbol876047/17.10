#!/usr/bin/env python3

import cv2
from flask import Flask, Response

from gesture_detector import HandDetector
import config


app = Flask(__name__)


def generate_frames():
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        raise RuntimeError("Unable to open camera (index 0)")

    detector = HandDetector(
        static_image_mode=False,
        max_num_hands=1,
        min_detection_confidence=0.7,
        min_tracking_confidence=0.7,
    )

    while True:
        ok, frame = cap.read()
        if not ok:
            break

        frame = cv2.flip(frame, 1)
        frame = detector.find_hands(frame)
        detector.find_position(frame)

        ret, buffer = cv2.imencode('.jpg', frame)
        if not ret:
            continue
        jpg_bytes = buffer.tobytes()
        yield (b'--frame\r\n'
               b'Content-Type: image/jpeg\r\n\r\n' + jpg_bytes + b'\r\n')


@app.get('/video')
def video_feed():
    return Response(generate_frames(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.get('/')
def index():
    return (
        """
        <html>
          <head><title>Gesture Cursor Stream</title></head>
          <body style="background:#111;color:#eee;font-family:sans-serif;">
            <h2>Gesture Cursor Stream</h2>
            <p>OpenCV + MediaPipe Hands. If you see no image, ensure the server is running and the camera is available.</p>
            <img src="/video" style="max-width: 90vw; height: auto; border: 1px solid #444;" />
          </body>
        </html>
        """,
        200,
        {"Content-Type": "text/html"},
    )


@app.get('/health')
def health():
    return "ok", 200


if __name__ == '__main__':
    app.run(host=getattr(config, 'SERVER_HOST', '0.0.0.0'), port=getattr(config, 'SERVER_PORT', 8000), threaded=True)


