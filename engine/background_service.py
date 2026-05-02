from engine.photoroom_api import PhotoroomAPI
from engine.ai_background import AIBackgroundRemover
from config.settings import get_settings
from PIL import Image, ImageFilter


class BackgroundService:
    def __init__(self):
        settings = get_settings()

        self.photoroom_key = getattr(settings, "photoroom_api_key", "")
        self.removebg_key = getattr(settings, "removebg_api_key", "")

        self.photoroom = (
            PhotoroomAPI(self.photoroom_key)
            if self.photoroom_key and len(self.photoroom_key) > 10
            else None
        )

        self.removebg = (
            AIBackgroundRemover(self.removebg_key)
            if self.removebg_key and len(self.removebg_key) > 10
            else None
        )

    def remove(self, image: Image.Image) -> Image.Image:
        result = None

        # 1. Photoroom
        if self.photoroom:
            try:
                result = self.photoroom.remove_background(image)
            except Exception:
                pass

        # 2. remove.bg fallback
        if result is None and self.removebg:
            try:
                result = self.removebg.remove_or_fallback(image)
            except Exception:
                pass

        # 3. fallback (если всё сломалось)
        if result is None:
            return image.convert("RGB")

        # 🔥 сглаживание краёв (очень важно)
        if result.mode == "RGBA":
            alpha = result.split()[-1]
            alpha = alpha.filter(ImageFilter.GaussianBlur(0.7))
            result.putalpha(alpha)

        return result