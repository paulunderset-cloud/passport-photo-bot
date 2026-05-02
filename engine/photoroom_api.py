"""Photoroom API — professional portrait background removal."""
import io
import logging

import requests
from PIL import Image

logger = logging.getLogger(__name__)

PHOTOROOM_URL = "https://sdk.photoroom.com/v1/segment"


class PhotoroomAPI:
    """Remove background via Photoroom cloud AI (50 free/month)."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def remove_background(self, image: Image.Image) -> Image.Image:
        """Send image to Photoroom, get back person without background."""
        buf = io.BytesIO()
        image.save(buf, format="PNG")
        
        headers = {"x-api-key": self.api_key}
        files = {"image_file": buf.getvalue()}
        
        response = requests.post(
            PHOTOROOM_URL,
            headers=headers,
            files=files,
            timeout=30,
        )
        
        if response.status_code == 200:
            result = Image.open(io.BytesIO(response.content))
            return result.convert("RGBA")
        
        if response.status_code == 401:
            raise Exception("Photoroom: неверный API ключ")
        
        if response.status_code == 429:
            raise Exception("Photoroom: лимит запросов исчерпан (50 бесплатно/мес)")
        
        raise Exception(f"Photoroom error {response.status_code}: {response.text}")
    
    def remove_or_original(self, image: Image.Image) -> Image.Image:
        """Try Photoroom. If fails — return original on white bg."""
        try:
            return self.remove_background(image)
        except Exception as e:
            logger.warning(f"Photoroom не сработал: {e}")
            # Fallback: white background
            bg = Image.new("RGB", image.size, (255, 255, 255))
            img_rgb = image.convert("RGB") if image.mode != "RGB" else image.copy()
            bg.paste(img_rgb, (0, 0))
            return bg.convert("RGBA")