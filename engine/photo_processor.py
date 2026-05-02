import logging
from typing import Dict

from PIL import Image, ImageOps, ImageEnhance

from config.formats import PhotoFormat
from engine.face_detector import FaceDetector
from engine.background_service import BackgroundService

logger = logging.getLogger(__name__)


class PhotoProcessor:
    def __init__(self):
        self.detector = FaceDetector()
        self.bg_service = BackgroundService()

    def process(self, input_image: Image.Image, fmt: PhotoFormat, with_watermark: bool = False) -> Dict:
        try:
            image = input_image.convert("RGB") if input_image.mode != "RGB" else input_image.copy()
            w, h = image.size

            # 🔍 Детекция лица
            face_data = self.detector.detect(image)

            # 🔥 Поворот (если лицо наклонено)
            angle = face_data.get("face_angle", 0)
            if abs(angle) > 2:
                image = image.rotate(-angle, expand=True)
                face_data = self.detector.detect(image)

            # ❗ НЕ БЛОКИРУЕМ обработку даже если проверка не прошла
            is_valid, error = self.detector.validate_quality(image, face_data)
            if not is_valid:
                logger.warning(f"Quality check failed: {error}, but continuing")

            top, right, bottom, left = face_data["face_rect"]
            left_eye = face_data["left_eye"]
            right_eye = face_data["right_eye"]

            face_center_x = (left + right) // 2
            face_height = max(bottom - top, 1)

            # 🧠 Удаление фона
            no_bg = self.bg_service.remove(image)

            # 📐 Масштаб
            target_head_ratio = 0.65
            target_head_h = int(fmt.height_px * target_head_ratio)
            scale = target_head_h / face_height

            new_w = max(int(w * scale), fmt.width_px)
            new_h = max(int(h * scale), fmt.height_px)
            scaled = no_bg.resize((new_w, new_h), Image.LANCZOS)

            # 📍 Пересчёт позиции
            scaled_eyes_y = int(((left_eye[1] + right_eye[1]) / 2) * scale)
            scaled_center_x = int(face_center_x * scale)

            eye_target_from_top = int(fmt.height_px * 0.43)

            crop_top = scaled_eyes_y - eye_target_from_top
            crop_bottom = crop_top + fmt.height_px
            crop_left = scaled_center_x - (fmt.width_px // 2)
            crop_right = crop_left + fmt.width_px

            # 📏 Ограничения
            crop_top = max(0, crop_top)
            crop_left = max(0, crop_left)
            crop_bottom = min(new_h, crop_bottom)
            crop_right = min(new_w, crop_right)

            result = Image.new("RGB", (fmt.width_px, fmt.height_px), (255, 255, 255))

            if crop_right > crop_left and crop_bottom > crop_top:
                cropped = scaled.crop((crop_left, crop_top, crop_right, crop_bottom))
                paste_x = (fmt.width_px - cropped.width) // 2
                paste_y = (fmt.height_px - cropped.height) // 2

                if cropped.mode == "RGBA":
                    result.paste(cropped, (paste_x, paste_y), cropped)
                else:
                    result.paste(cropped, (paste_x, paste_y))

            # ✨ Улучшение
            result = ImageOps.autocontrast(result)
            result = ImageEnhance.Brightness(result).enhance(1.03)
            result = ImageEnhance.Contrast(result).enhance(1.05)
            result = ImageEnhance.Sharpness(result).enhance(1.12)

            return {
                "success": True,
                "final_image": result,
                "print_image": None,
                "error": None,
            }

        except Exception as e:
            logger.error(f"Processing error: {e}", exc_info=True)
            return {
                "success": False,
                "error": str(e),
                "final_image": None,
                "print_image": None,
            }