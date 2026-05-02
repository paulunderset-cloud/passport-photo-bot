"""AI background removal via remove.bg API."""
import io
import logging
from typing import Optional

import requests
from PIL import Image

logger = logging.getLogger(__name__)

REMOVE_BG_URL = "https://api.remove.bg/v1.0/removebg"
FALLBACK_BG = (255, 255, 255)  # white


class AIBackgroundRemover:
    """Remove background using remove.bg cloud API."""
    
    def __init__(self, api_key: str):
        self.api_key = api_key
    
    def remove(self, image: Image.Image, bg_color: str = "white") -> Image.Image:
        """Send image to remove.bg, get back photo with transparent bg, fill with color."""
        # Convert PIL to bytes
        img_buffer = io.BytesIO()
        image.save(img_buffer, format="PNG")
        img_bytes = img_buffer.getvalue()
        
        # Call API
        try:
            response = requests.post(
                REMOVE_BG_URL,
                files={"image_file": img_bytes},
                data={"size": "auto", "bg_color": "white" if bg_color == "white" else "D3D3D3"},
                headers={"X-Api-Key": self.api_key},
                timeout=30,
            )
            
            if response.status_code == 200:
                # Success! Load result image
                result = Image.open(io.BytesIO(response.content))
                
                # Ensure RGB
                if result.mode in ("RGBA", "P"):
                    bg = Image.new("RGB", result.size, FALLBACK_BG)
                    bg.paste(result, mask=result.split()[-1] if result.mode == "RGBA" else None)
                    return bg
                return result.convert("RGB")
            
            elif response.status_code == 402:
                logger.error("remove.bg: payment required / credits exhausted")
                raise Exception("remove.bg credits exhausted. Buy more or use free tier.")
            else:
                logger.error(f"remove.bg error: {response.status_code} - {response.text}")
                raise Exception(f"remove.bg API error: {response.status_code}")
                
        except requests.exceptions.RequestException as e:
            logger.error(f"remove.bg network error: {e}")
            raise
    
    def remove_or_fallback(self, image: Image.Image, bg_color: str = "white") -> Image.Image:
        """Try AI removal. If fails (no internet, no credits), return original on white bg."""
        try:
            return self.remove(image, bg_color)
        except Exception as e:
            logger.warning(f"AI removal failed: {e}. Using simple white background.")
            # Fallback: just place image on white background without removing anything
            bg = Image.new("RGB", image.size, (255, 255, 255))
            img_rgb = image.convert("RGB") if image.mode != "RGB" else image.copy()
            bg.paste(img_rgb, (0, 0))
            return bg