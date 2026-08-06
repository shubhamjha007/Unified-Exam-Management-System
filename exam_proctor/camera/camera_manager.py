"""
camera/camera_manager.py
-------------------------
Wraps OpenCV VideoCapture to provide a simple start/stop/read API for
a single front-of-classroom camera (webcam index or RTSP/HTTP URL).
Designed so additional camera sources can be plugged in later
(the rest of the app only depends on this class's public interface).
"""

import threading
import time
import cv2

from config.config import Config


class CameraManager:
    """Manages a single video source with thread-safe frame access."""

    def __init__(self, source=None, width=None, height=None):
        self.source = source if source is not None else Config.CAMERA_SOURCE
        self.width = width or Config.FRAME_WIDTH
        self.height = height or Config.FRAME_HEIGHT

        self._cap = None
        self._lock = threading.Lock()
        self._latest_frame = None
        self._running = False
        self._thread = None

    def start(self) -> bool:
        """Open the video source and begin the background capture loop."""
        if self._running:
            return True

        self._cap = cv2.VideoCapture(self.source)
        if self.width:
            self._cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
        if self.height:
            self._cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)

        if not self._cap.isOpened():
            self._cap = None
            return False

        self._running = True
        self._thread = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()
        return True

    def _capture_loop(self):
        """Continuously read frames into a shared buffer."""
        frame_interval = 1.0 / Config.STREAM_FPS_LIMIT
        while self._running and self._cap is not None:
            start = time.time()
            ok, frame = self._cap.read()
            if not ok:
                time.sleep(0.05)
                continue
            with self._lock:
                self._latest_frame = frame
            elapsed = time.time() - start
            time.sleep(max(0.0, frame_interval - elapsed))

    def read(self):
        """Return the latest captured frame (or None), thread-safe."""
        with self._lock:
            if self._latest_frame is None:
                return None
            return self._latest_frame.copy()

    def is_running(self) -> bool:
        return self._running

    def stop(self):
        """Stop the capture loop and release the video source."""
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=2)
        if self._cap is not None:
            self._cap.release()
            self._cap = None
        self._latest_frame = None

    def __del__(self):
        self.stop()
