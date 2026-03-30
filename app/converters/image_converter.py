"""Convert JPG/PNG images to PDF with OCR invisible text layer."""
from pathlib import Path

from fpdf import FPDF
from fpdf.enums import TextMode
from PIL import Image
import pytesseract


def convert_image_to_pdf(src: str, dst: str, ocr_lang: str = "eng"):
    img = Image.open(src)

    # Convert to RGB if needed (e.g., RGBA PNGs)
    if img.mode in ("RGBA", "P", "LA"):
        background = Image.new("RGB", img.size, (255, 255, 255))
        if img.mode == "P":
            img = img.convert("RGBA")
        background.paste(img, mask=img.split()[-1] if "A" in img.mode else None)
        img = background
    elif img.mode != "RGB":
        img = img.convert("RGB")

    # Get image dimensions
    dpi = img.info.get("dpi", (72, 72))
    dpi_x, dpi_y = dpi if isinstance(dpi, tuple) else (dpi, dpi)
    if dpi_x < 1:
        dpi_x = 72
    if dpi_y < 1:
        dpi_y = 72

    width_mm = img.width / dpi_x * 25.4
    height_mm = img.height / dpi_y * 25.4

    # Save temp image for fpdf (it needs a file path)
    tmp_img = Path(dst).with_suffix(".tmp.jpg")
    img.save(str(tmp_img), "JPEG", quality=95)

    # Run OCR to get word-level bounding boxes
    ocr_data = pytesseract.image_to_data(
        img, lang=ocr_lang, output_type=pytesseract.Output.DICT
    )

    # Create PDF
    pdf = FPDF(unit="mm")
    pdf.set_auto_page_break(auto=False)
    pdf.add_page(format=(width_mm, height_mm))

    # Place image as background
    pdf.image(str(tmp_img), x=0, y=0, w=width_mm, h=height_mm)

    # Add invisible text layer from OCR
    _add_font_if_available(pdf)

    pdf.set_text_color(0, 0, 0)
    pdf.text_mode = TextMode.INVISIBLE

    n_words = len(ocr_data["text"])
    for i in range(n_words):
        text = ocr_data["text"][i].strip()
        conf = int(ocr_data["conf"][i])
        if not text or conf < 10:
            continue

        # Convert pixel coordinates to mm
        x_px = ocr_data["left"][i]
        y_px = ocr_data["top"][i]
        w_px = ocr_data["width"][i]
        h_px = ocr_data["height"][i]

        x_mm = x_px / img.width * width_mm
        y_mm = y_px / img.height * height_mm
        h_mm = h_px / img.height * height_mm

        # Set font size to approximate the text height
        font_size_pt = h_mm / 25.4 * 72 * 0.85
        if font_size_pt < 2:
            font_size_pt = 2
        if font_size_pt > 200:
            font_size_pt = 200

        pdf.set_font_size(font_size_pt)
        pdf.text(x=x_mm, y=y_mm + h_mm * 0.85, txt=text)

    pdf.output(dst)

    # Cleanup temp file
    tmp_img.unlink(missing_ok=True)


def _add_font_if_available(pdf: FPDF):
    """Try to add a CJK-capable font, fall back to Helvetica."""
    from ..config import FONTS_DIR

    # Try Noto Sans CJK
    noto_paths = [
        FONTS_DIR / "NotoSansCJKsc-Regular.otf",
        FONTS_DIR / "NotoSansCJK-Regular.ttc",
        FONTS_DIR / "NotoSansSC-Regular.ttf",
    ]
    for font_path in noto_paths:
        if font_path.exists():
            try:
                pdf.add_font("Noto", "", str(font_path), uni=True)
                pdf.set_font("Noto", size=12)
                return
            except Exception:
                continue

    # Try system CJK fonts on macOS
    system_fonts = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
    ]
    for font_path in system_fonts:
        if Path(font_path).exists():
            try:
                pdf.add_font("SysCJK", "", font_path, uni=True)
                pdf.set_font("SysCJK", size=12)
                return
            except Exception:
                continue

    # Fallback: Helvetica (ASCII only)
    pdf.set_font("Helvetica", size=12)
