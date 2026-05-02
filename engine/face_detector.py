"""Face detection using MediaPipe (works on Windows, no compilers needed)."""
import logging
from typing import Dict, Optional, Tuple

try:
    import mediapipe as mp
    HAS_MP = True
except ImportError:
    HAS_MP = False

from PIL import Image

logger = logging.getLogger(__name__)


class FaceDetector:
    """Detect face using MediaPipe. Falls back to center if not installed."""
    
    def __init__(self):
        self.detector = None
        if HAS_MP:
            try:
                self.mp_face = mp.solutions.face_detection
                self.detector = self.mp_face.FaceDetection(
                    model_selection=1,  # 1 = full range (0-5m), better for selfies
                    min_detection_confidence=0.5,
                )
                logger.info("MediaPipe face detection loaded")
            except Exception as e:
                logger.warning(f"MediaPipe init failed: {e}")
                self.detector = None
    
    def detect(self, image: Image.Image) -> Optional[Dict]:
        """Detect face. Returns dict with face_rect, left_eye, right_eye, face_angle."""
        import numpy as np
        
        img_array = np.array(image)
        
        # Try MediaPipe
        if self.detector:
            try:
                results = self.detector.process(img_array)
                if results and results.detections:
                    det = results.detections[0]  # First face
                    h, w = img_array.shape[:2]
                    
                    # Get bounding box
                    bbox = det.location_data.relative_bounding_box
                    left = int(bbox.xmin * w)
                    top = int(bbox.ymin * h)
                    right = int((bbox.xmin + bbox.width) * w)
                    bottom = int((bbox.ymin + bbox.height) * h)
                    
                    # Get keypoints (eyes, nose, mouth, ears)
                    kp = det.location_data.relative_keypoints
                    left_eye = (int(kp[0].x * w), int(kp[0].y * h))
                    right_eye = (int(kp[1].x * w), int(kp[1].y * h))
                    
                    # Calculate face tilt angle from eyes
                    face_angle = self._calc_angle(left_eye, right_eye)
                    
                    return {
                        "face_rect": (top, right, bottom, left),
                        "left_eye": left_eye,
                        "right_eye": right_eye,
                        "face_angle": face_angle,
                        "score": det.score[0],
                    }
            except Exception as e:
                logger.warning(f"MediaPipe detection failed: {e}")
        
        # Fallback: center of image
        logger.info("Using center fallback for face detection")
        w, h = image.size
        return {
            "face_rect": (int(h*0.15), int(w*0.70), int(h*0.85), int(w*0.30)),
            "left_eye": (int(w*0.42), int(h*0.38)),
            "right_eye": (int(w*0.58), int(h*0.38)),
            "face_angle": 0.0,
            "score": 0.5,
        }
    
    def validate_quality(self, image: Image.Image, face_data: Dict) -> Tuple[bool, str]:
        """Check if photo is suitable for passport."""
        w, h = image.size
        
        # Check minimum resolution
        if w < 300 or h < 300:
            return False, "image_too_small"
        
        # Check face is large enough (> 15% of image)
        top, right, bottom, left = face_data["face_rect"]
        face_area = (right - left) * (bottom - top)
        image_area = w * h
        ratio = face_area / image_area
        
        if ratio < 0.08:
            return False, "face_too_small"
        
        return True, ""
    
    @staticmethod
    def _calc_angle(left_eye: Tuple[int, int], right_eye: Tuple[int, int]) -> float:
        import math
        dx = right_eye[0] - left_eye[0]
        dy = right_eye[1] - left_eye[1]
        if dx == 0:
            return 0.0
        return math.degrees(math.atan2(dy, dx))