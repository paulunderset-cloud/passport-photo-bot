from pydantic import BaseModel, Field
from typing import Dict, List, Optional


class PhotoFormat(BaseModel):
    country_code: str
    country_name: str
    document_type: str
    document_name: str
    width_mm: float
    height_mm: float
    width_px: int
    height_px: int
    background: str = "white"
    head_ratio_min: float = Field(..., ge=0.0, le=1.0)
    head_ratio_max: float = Field(..., ge=0.0, le=1.0)
    eye_line_from_bottom: float = Field(..., ge=0.0, le=1.0)
    dpi: int = 300
    printable: bool = True


FORMATS: Dict[str, List[PhotoFormat]] = {
    "EU": [
        PhotoFormat(
            country_code="EU",
            country_name="Europe",
            document_type="passport",
            document_name="Passport",
            width_mm=35.0,
            height_mm=45.0,
            width_px=413,
            height_px=531,
            background="white",
            head_ratio_min=0.70,
            head_ratio_max=0.80,
            eye_line_from_bottom=0.50,
        )
    ]
}


def get_format(country_code: str, document_type: str) -> Optional[PhotoFormat]:
    country_formats = FORMATS.get(country_code.upper(), [])
    for fmt in country_formats:
        if fmt.document_type == document_type:
            return fmt

    # 🔥 fallback — ВСЕГДА возвращаем валидный формат
    if country_formats:
        return country_formats[0]

    # последний fallback (никогда не даёт None)
    return PhotoFormat(
        country_code="EU",
        country_name="Europe",
        document_type="passport",
        document_name="Passport",
        width_mm=35.0,
        height_mm=45.0,
        width_px=413,
        height_px=531,
        background="white",
        head_ratio_min=0.70,
        head_ratio_max=0.80,
        eye_line_from_bottom=0.50,
    )