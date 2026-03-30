"""Convert DOCX files to PDF using python-docx + fpdf2."""
from pathlib import Path
from io import BytesIO

from docx import Document
from docx.shared import Pt, Inches
from docx.enum.text import WD_ALIGN_PARAGRAPH
from fpdf import FPDF


def convert_docx_to_pdf(src: str, dst: str, ocr_lang: str = "eng"):
    doc = Document(src)
    pdf = FPDF(unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=20)

    _setup_font(pdf)
    pdf.add_page()

    page_width = 210 - 40  # A4 width minus margins (20mm each side)
    pdf.set_left_margin(20)
    pdf.set_right_margin(20)

    for element in _iter_document_elements(doc):
        if element["type"] == "paragraph":
            _render_paragraph(pdf, element, page_width)
        elif element["type"] == "table":
            _render_table(pdf, element, page_width)

    pdf.output(dst)


def _setup_font(pdf: FPDF):
    from ..config import FONTS_DIR

    # Try CJK fonts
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


def _iter_document_elements(doc):
    """Iterate document body elements in order (paragraphs and tables)."""
    from docx.oxml.ns import qn

    for child in doc.element.body:
        if child.tag == qn("w:p"):
            for para in doc.paragraphs:
                if para._element is child:
                    yield {"type": "paragraph", "paragraph": para}
                    break
        elif child.tag == qn("w:tbl"):
            for table in doc.tables:
                if table._element is child:
                    yield {"type": "table", "table": table}
                    break


def _render_paragraph(pdf: FPDF, element: dict, page_width: float):
    para = element["paragraph"]
    text = para.text.strip()

    # Determine style
    style_name = para.style.name if para.style else "Normal"
    font_size = 11
    is_bold = False

    if "Heading 1" in style_name:
        font_size = 20
        is_bold = True
    elif "Heading 2" in style_name:
        font_size = 16
        is_bold = True
    elif "Heading 3" in style_name:
        font_size = 13
        is_bold = True
    elif "Title" in style_name:
        font_size = 24
        is_bold = True

    # Handle empty paragraphs as spacing
    if not text:
        pdf.ln(font_size * 0.4)
        return

    # Determine alignment
    align = "L"
    if para.alignment == WD_ALIGN_PARAGRAPH.CENTER:
        align = "C"
    elif para.alignment == WD_ALIGN_PARAGRAPH.RIGHT:
        align = "R"
    elif para.alignment == WD_ALIGN_PARAGRAPH.JUSTIFY:
        align = "J"

    # Render runs with formatting
    pdf.set_font_size(font_size)

    # Check if paragraph has mixed formatting
    runs = para.runs
    if len(runs) <= 1 or all(r.bold == runs[0].bold and r.italic == runs[0].italic for r in runs):
        # Simple case: uniform formatting
        style_str = ""
        if is_bold or (runs and runs[0].bold):
            style_str += "B"
        if runs and runs[0].italic:
            style_str += "I"
        # fpdf2 with unicode fonts doesn't support style parameter well, just output text
        pdf.multi_cell(w=page_width, h=font_size * 0.5, text=text, align=align)
    else:
        # Mixed formatting - render run by run
        for run in runs:
            run_text = run.text
            if not run_text:
                continue
            size = font_size
            if run.font.size:
                size = run.font.size.pt
            pdf.set_font_size(size)
            pdf.write(h=size * 0.5, text=run_text)
        pdf.ln(font_size * 0.4)


def _render_table(pdf: FPDF, element: dict, page_width: float):
    table = element["table"]
    rows = table.rows
    if not rows:
        return

    n_cols = len(rows[0].cells)
    col_width = page_width / max(n_cols, 1)
    row_height = 8

    pdf.set_font_size(9)

    for row in rows:
        cells = row.cells
        max_h = row_height
        # Calculate max height needed
        for cell in cells:
            text = cell.text.strip()
            lines = max(1, len(text) // int(col_width / 2) + 1)
            max_h = max(max_h, lines * 5)

        x_start = pdf.get_x()
        y_start = pdf.get_y()

        # Check if we need a new page
        if y_start + max_h > pdf.h - 20:
            pdf.add_page()
            y_start = pdf.get_y()

        for i, cell in enumerate(cells):
            pdf.set_xy(x_start + i * col_width, y_start)
            text = cell.text.strip()
            pdf.multi_cell(w=col_width, h=5, text=text, border=1, align="L")

        pdf.set_xy(x_start, y_start + max_h)

    pdf.ln(4)
