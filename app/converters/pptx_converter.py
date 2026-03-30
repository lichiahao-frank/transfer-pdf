"""Convert PPTX files to PDF using python-pptx + fpdf2."""
from pathlib import Path
from io import BytesIO

from pptx import Presentation
from pptx.util import Emu, Pt
from pptx.enum.shapes import MSO_SHAPE_TYPE
from fpdf import FPDF
from PIL import Image


# 1 EMU = 1/914400 inch
EMU_PER_INCH = 914400
MM_PER_INCH = 25.4


def emu_to_mm(emu):
    return emu / EMU_PER_INCH * MM_PER_INCH


def convert_pptx_to_pdf(src: str, dst: str, ocr_lang: str = "eng"):
    prs = Presentation(src)

    slide_w_mm = emu_to_mm(prs.slide_width)
    slide_h_mm = emu_to_mm(prs.slide_height)

    pdf = FPDF(unit="mm")
    pdf.set_auto_page_break(auto=False)
    _setup_font(pdf)

    for slide in prs.slides:
        pdf.add_page(format=(slide_w_mm, slide_h_mm))

        # Render slide background as white
        pdf.set_fill_color(255, 255, 255)
        pdf.rect(0, 0, slide_w_mm, slide_h_mm, "F")

        for shape in slide.shapes:
            _render_shape(pdf, shape, slide_w_mm, slide_h_mm)

    pdf.output(dst)


def _setup_font(pdf: FPDF):
    from ..config import FONTS_DIR

    noto_paths = [
        FONTS_DIR / "NotoSansCJKsc-Regular.otf",
        FONTS_DIR / "NotoSansCJK-Regular.ttc",
        FONTS_DIR / "NotoSansSC-Regular.ttf",
    ]
    for font_path in noto_paths:
        if font_path.exists():
            try:
                pdf.add_font("Noto", "", str(font_path), uni=True)
                pdf.set_font("Noto", size=11)
                return
            except Exception:
                continue

    system_fonts = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
    ]
    for font_path in system_fonts:
        if Path(font_path).exists():
            try:
                pdf.add_font("SysCJK", "", font_path, uni=True)
                pdf.set_font("SysCJK", size=11)
                return
            except Exception:
                continue

    pdf.set_font("Helvetica", size=11)


def _render_shape(pdf: FPDF, shape, slide_w_mm, slide_h_mm):
    x_mm = emu_to_mm(shape.left) if shape.left else 0
    y_mm = emu_to_mm(shape.top) if shape.top else 0
    w_mm = emu_to_mm(shape.width) if shape.width else 0
    h_mm = emu_to_mm(shape.height) if shape.height else 0

    # Render pictures
    if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
        try:
            img_bytes = shape.image.blob
            img = Image.open(BytesIO(img_bytes))
            # Save temp image
            tmp_path = Path(pdf.output_path if hasattr(pdf, 'output_path') else "/tmp") / f"_pptx_img_{id(shape)}.png"
            tmp_path = Path(f"/tmp/_pptx_img_{id(shape)}.png")
            img.save(str(tmp_path))
            pdf.image(str(tmp_path), x=x_mm, y=y_mm, w=w_mm, h=h_mm)
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass

    # Render text frames
    if shape.has_text_frame:
        tf = shape.text_frame
        current_y = y_mm

        for para in tf.paragraphs:
            text = para.text.strip()
            if not text:
                current_y += 4
                continue

            # Determine font size from runs
            font_size = 11
            for run in para.runs:
                if run.font.size:
                    font_size = run.font.size.pt
                    break

            # Clamp font size
            font_size = max(4, min(font_size, 100))
            pdf.set_font_size(font_size)

            # Determine alignment
            align = "L"
            from pptx.enum.text import PP_ALIGN
            if para.alignment == PP_ALIGN.CENTER:
                align = "C"
            elif para.alignment == PP_ALIGN.RIGHT:
                align = "R"

            line_height = font_size * 0.45
            pdf.set_xy(x_mm, current_y)
            pdf.multi_cell(w=w_mm, h=line_height, text=text, align=align)
            current_y = pdf.get_y()

    # Render tables
    if shape.has_table:
        table = shape.table
        n_rows = len(table.rows)
        n_cols = len(table.columns)
        col_w = w_mm / max(n_cols, 1)
        row_h = h_mm / max(n_rows, 1)

        pdf.set_font_size(8)

        for r_idx, row in enumerate(table.rows):
            for c_idx, cell in enumerate(row.cells):
                cx = x_mm + c_idx * col_w
                cy = y_mm + r_idx * row_h
                pdf.set_xy(cx, cy)
                pdf.multi_cell(w=col_w, h=4, text=cell.text.strip(), border=1)

    # Recurse into group shapes
    if shape.shape_type == MSO_SHAPE_TYPE.GROUP:
        for child in shape.shapes:
            _render_shape(pdf, child, slide_w_mm, slide_h_mm)
