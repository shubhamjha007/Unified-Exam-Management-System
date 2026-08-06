"""
detection/detector.py
-----------------------
Wraps an Ultralytics YOLOv8 model to detect two classes of interest
per frame: 'person' (students) and 'cell phone' (mobile phone use).
Kept as a standalone class so the model can be swapped/upgraded
(e.g. a custom-trained classroom model) without touching callers.
"""

from typing import List

from ultralytics import YOLO

from config.config import Config
from detection.detection_types import Detection


class PersonPhoneDetector:
    """Runs YOLOv8 inference and returns structured Detection objects."""

    def __init__(self, model_path: str = None, conf_threshold: float = None, device: str = None):
        self.model_path = model_path or Config.YOLO_MODEL_PATH
        self.conf_threshold = conf_threshold or Config.YOLO_CONF_THRESHOLD
        self.device = device or Config.DEVICE
        self.model = YOLO(self.model_path)

        self.person_class_id = Config.YOLO_PERSON_CLASS_ID
        self.phone_class_id = Config.YOLO_PHONE_CLASS_ID

    def detect(self, frame) -> List[Detection]:
        """Run inference on a single BGR frame, return list of Detections
        restricted to the 'person' and 'cell phone' classes."""
        results = self.model.predict(
            source=frame,
            conf=self.conf_threshold,
            classes=[self.person_class_id, self.phone_class_id],
            device=self.device,
            verbose=False,
        )

        detections: List[Detection] = []
        if not results:
            return detections

        result = results[0]
        names = result.names
        for box in result.boxes:
            cls_id = int(box.cls[0])
            conf = float(box.conf[0])
            x1, y1, x2, y2 = map(int, box.xyxy[0])
            detections.append(
                Detection(
                    class_id=cls_id,
                    label=names.get(cls_id, str(cls_id)),
                    confidence=conf,
                    x1=x1, y1=y1, x2=x2, y2=y2,
                )
            )
        return detections

    def split_persons_and_phones(self, detections: List[Detection]):
        """Convenience helper: separate a Detection list into (persons, phones)."""
        persons = [d for d in detections if d.class_id == self.person_class_id]
        phones = [d for d in detections if d.class_id == self.phone_class_id]
        return persons, phones
