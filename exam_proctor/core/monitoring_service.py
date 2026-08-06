"""
core/monitoring_service.py
----------------------------
The single orchestrator that wires together every pipeline stage for
one live exam session:

    CameraManager -> PersonPhoneDetector -> StudentTracker
        -> ActivityAnalyzer -> ScoringEngine -> DatabaseManager

Flask routes only ever talk to this class (start/stop/get_frame/
get_live_stats) - none of them touch OpenCV, YOLO, or MediaPipe
directly. This keeps the web layer thin and the pipeline unit-testable
in isolation.
"""

import threading
import time

from config.config import Config
from camera.camera_manager import CameraManager
from detection.detector import PersonPhoneDetector
from tracking.tracker import StudentTracker
from analysis.activity_analyzer import ActivityAnalyzer
from analysis.scoring import ScoringEngine
from utils.helpers import draw_student_box, draw_phone_box, save_screenshot, frame_to_jpeg_bytes
from utils.logger import get_logger

logger = get_logger(__name__)


class MonitoringService:
    """Runs the full detection/tracking/analysis loop for a single exam."""

    def __init__(self, db_manager, exam_id: int, camera_source=None):
        self.db = db_manager
        self.exam_id = exam_id

        self.camera = CameraManager(source=camera_source)
        self.detector = PersonPhoneDetector()
        self.tracker = StudentTracker()
        self.analyzer = ActivityAnalyzer()
        self.scorer = ScoringEngine()

        self._running = False
        self._thread = None
        self._lock = threading.Lock()
        self._latest_annotated_frame = None

        # tracker_id (from StudentTracker) -> student_tracks.id (DB row id)
        self._track_db_map: dict[int, int] = {}

        self._stats = {
            "total_students_detected": 0,
            "active_tracks": 0,
            "total_incidents": 0,
            "recent_alerts": [],
        }

    # ------------------------------------------------------------- control
    def start(self) -> bool:
        if self._running:
            return True
        if not self.camera.start():
            logger.error("Failed to open camera source")
            return False

        self.db.execute(
            "UPDATE exams SET status = 'running' WHERE id = ?", (self.exam_id,)
        )

        self._running = True
        self._thread = threading.Thread(target=self._process_loop, daemon=True)
        self._thread.start()
        logger.info(f"Monitoring started for exam_id={self.exam_id}")
        return True

    def stop(self):
        self._running = False
        if self._thread is not None:
            self._thread.join(timeout=3)
        self.camera.stop()
        self.analyzer.close()
        self.db.execute(
            "UPDATE exams SET status = 'completed' WHERE id = ?", (self.exam_id,)
        )
        logger.info(f"Monitoring stopped for exam_id={self.exam_id}")

    def is_running(self) -> bool:
        return self._running

    # --------------------------------------------------------------- loop
    def _process_loop(self):
        while self._running:
            frame = self.camera.read()
            if frame is None:
                time.sleep(0.05)
                continue

            try:
                self._process_frame(frame)
            except Exception as exc:  # pragma: no cover - defensive
                logger.exception(f"Error processing frame: {exc}")

    def _process_frame(self, frame):
        detections = self.detector.detect(frame)
        persons, phones = self.detector.split_persons_and_phones(detections)

        tracks = self.tracker.update(persons)
        incidents = self.analyzer.analyze(frame, tracks, phones)

        annotated = frame.copy()
        for phone in phones:
            annotated = draw_phone_box(annotated, phone.bbox)

        flagged_ids = set()
        for track in tracks:
            db_track_id = self._ensure_db_track(track.track_id)
            score = self.scorer.get_score(track.track_id)
            flagged = self.scorer.is_flagged(track.track_id)
            if flagged:
                flagged_ids.add(track.track_id)
            annotated = draw_student_box(annotated, track.bbox, track.track_id, score, flagged)

            self.db.execute(
                """UPDATE student_tracks SET last_seen = datetime('now'),
                   current_score = ?, status = ? WHERE id = ?""",
                (score, "flagged" if flagged else "active", db_track_id),
            )

        self._stats["active_tracks"] = len(tracks)
        self._stats["total_students_detected"] = max(
            self._stats["total_students_detected"], len(self.tracker._tracks)
        )

        for incident in incidents:
            result = self.scorer.register_event(incident.track_id, incident.incident_type)
            if not result["accepted"]:
                continue
            self._persist_incident(incident, result, frame)

        with self._lock:
            self._latest_annotated_frame = annotated

    # ------------------------------------------------------------- helpers
    def _ensure_db_track(self, tracker_id: int) -> int:
        """Get-or-create the DB row for a given in-memory tracker id."""
        if tracker_id in self._track_db_map:
            return self._track_db_map[tracker_id]

        existing = self.db.fetch_one(
            "SELECT id FROM student_tracks WHERE exam_id = ? AND tracker_id = ?",
            (self.exam_id, tracker_id),
        )
        if existing:
            self._track_db_map[tracker_id] = existing["id"]
            return existing["id"]

        new_id = self.db.execute(
            """INSERT INTO student_tracks (exam_id, tracker_id, display_label)
               VALUES (?, ?, ?)""",
            (self.exam_id, tracker_id, f"Student #{tracker_id}"),
        )
        self._track_db_map[tracker_id] = new_id
        return new_id

    def _persist_incident(self, incident, score_result: dict, frame):
        db_track_id = self._ensure_db_track(incident.track_id)
        screenshot_path = save_screenshot(frame, self.exam_id, incident.track_id, incident.incident_type)

        incident_id = self.db.execute(
            """INSERT INTO incidents
               (exam_id, track_id, incident_type, confidence, score_delta, screenshot_path, description)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                self.exam_id, db_track_id, incident.incident_type, incident.confidence,
                score_result["delta"], screenshot_path, incident.description,
            ),
        )

        self._stats["total_incidents"] += 1
        alert = {
            "incident_id": incident_id,
            "track_id": incident.track_id,
            "type": incident.incident_type,
            "description": incident.description,
            "score": score_result["score"],
            "flagged": score_result["crossed_threshold"] or self.scorer.is_flagged(incident.track_id),
            "screenshot_path": screenshot_path,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        }
        self._stats["recent_alerts"].insert(0, alert)
        self._stats["recent_alerts"] = self._stats["recent_alerts"][:25]

        logger.info(f"Incident logged: {alert}")

    # ---------------------------------------------------------------- API
    def get_annotated_frame_bytes(self):
        with self._lock:
            frame = self._latest_annotated_frame
        if frame is None:
            return None
        return frame_to_jpeg_bytes(frame)

    def get_live_stats(self) -> dict:
        return dict(self._stats)
