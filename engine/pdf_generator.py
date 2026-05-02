"""PDF generator for print-ready photo sheets."""
import io
import logging
from typing import Optional

from PIL import Image
from reportlab.lib.pagesizes import landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from config.formats import PhotoFormat

logger = logging.getLogger(__name__)


class PDFGenerator:
    """Generate PDF print sheets with passport photos.
    
    Creates 10x15 cm pages with multiple photo copies arranged in a grid.
    """
    
    def __init__(self):
        """Initialize PDF generator."""
        pass
    
    def generate(self, photo: Image.Image, fmt: PhotoFormat, count: int = 4) -> bytes:
        """Generate PDF print sheet.
        
        Args:
            photo: Processed passport photo (PIL Image).
            fmt: Photo format specification.
            count: Number of copies (4 or 6).
            
        Returns:
            PDF file as bytes.
        """
        try:
            # Page size: 10x15 cm portrait
            page_w = 100 * mm  # 10 cm
            page_h = 150 * mm  # 15 cm
            
            buffer = io.BytesIO()
            c = canvas.Canvas(buffer, pagesize=(page_w, page_h))
            
            # Margins
            margin = 15 * mm
            spacing = 5 * mm
            
            # Grid layout
            if count == 4:
                cols, rows = 2, 2
            elif count == 6:
                cols, rows = 2, 3
            else:
                cols, rows = 2, 2
            
            # Available area
            avail_w = page_w - 2 * margin - (cols - 1) * spacing
            avail_h = page_h - 2 * margin - (rows - 1) * spacing
            
            cell_w = avail_w / cols
            cell_h = avail_h / rows
            
            # Calculate photo size maintaining aspect ratio
            photo_ratio = photo.width / photo.height
            cell_ratio = cell_w / cell_h
            
            if photo_ratio > cell_ratio:
                draw_w = cell_w
                draw_h = cell_w / photo_ratio
            else:
                draw_h = cell_h
                draw_w = cell_h * photo_ratio
            
            # Save photo to temporary bytes
            photo_buffer = io.BytesIO()
            photo.save(photo_buffer, format="PNG")
            photo_buffer.seek(0)
            
            # Draw photos in grid
            for row in range(rows):
                for col in range(cols):
                    x = margin + col * (cell_w + spacing) + (cell_w - draw_w) / 2
                    y = page_h - margin - (row + 1) * (cell_h + spacing) + (cell_h - draw_h) / 2 + spacing
                    
                    c.drawImage(
                        photo_buffer,
                        x=x,
                        y=y,
                        width=draw_w,
                        height=draw_h,
                        preserveAspectRatio=True,
                        mask="auto",
                    )
                    photo_buffer.seek(0)
            
            c.save()
            buffer.seek(0)
            return buffer.read()
            
        except Exception as e:
            logger.error(f"PDF generation error: {e}", exc_info=True)
            raise