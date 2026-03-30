from pathlib import Path
from .image_converter import convert_image_to_pdf
from .docx_converter import convert_docx_to_pdf
from .pptx_converter import convert_pptx_to_pdf
from .xlsx_converter import convert_xlsx_to_pdf
from .svg_converter import convert_svg_to_pdf

CONVERTERS = {
    ".jpg": convert_image_to_pdf,
    ".jpeg": convert_image_to_pdf,
    ".png": convert_image_to_pdf,
    ".docx": convert_docx_to_pdf,
    ".pptx": convert_pptx_to_pdf,
    ".xlsx": convert_xlsx_to_pdf,
    ".svg": convert_svg_to_pdf,
}

SUPPORTED_EXTENSIONS = set(CONVERTERS.keys())


def get_converter(filename: str):
    ext = Path(filename).suffix.lower()
    return CONVERTERS.get(ext)
