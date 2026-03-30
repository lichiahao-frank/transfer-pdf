"""Convert XLSX files to PDF using openpyxl + fpdf2."""
from pathlib import Path

from openpyxl import load_workbook
from openpyxl.utils import get_column_letter
from fpdf import FPDF


def convert_xlsx_to_pdf(src: str, dst: str, ocr_lang: str = "eng"):
    wb = load_workbook(src, data_only=True)
    pdf = FPDF(unit="mm", format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    _setup_font(pdf)

    margin = 15
    max_page_width = 210 - 2 * margin  # A4
    max_page_height = 297 - 2 * margin

    for ws in wb.worksheets:
        pdf.add_page()
        pdf.set_left_margin(margin)
        pdf.set_right_margin(margin)

        # Sheet title
        pdf.set_font_size(14)
        pdf.cell(w=max_page_width, h=10, text=ws.title, align="L")
        pdf.ln(12)

        if ws.max_row is None or ws.max_row == 0:
            pdf.set_font_size(10)
            pdf.cell(w=max_page_width, h=8, text="(空白工作表)")
            continue

        # Calculate column widths
        n_cols = ws.max_column or 1
        n_rows = ws.max_row or 1

        # Get column widths from the worksheet or use defaults
        col_widths_chars = []
        for col_idx in range(1, n_cols + 1):
            letter = get_column_letter(col_idx)
            dim = ws.column_dimensions.get(letter)
            if dim and dim.width:
                col_widths_chars.append(dim.width)
            else:
                col_widths_chars.append(10)  # default

        # Convert character widths to mm (rough: 1 char ≈ 2.2mm at 10pt)
        total_chars = sum(col_widths_chars)
        if total_chars == 0:
            total_chars = n_cols * 10

        # Scale to fit page width
        scale = max_page_width / (total_chars * 2.2)
        if scale > 1:
            scale = 1  # Don't enlarge beyond natural size

        col_widths_mm = [w * 2.2 * scale for w in col_widths_chars]

        # Ensure minimum column width
        col_widths_mm = [max(w, 8) for w in col_widths_mm]

        # If total exceeds page width, use landscape or scale down
        total_width = sum(col_widths_mm)
        if total_width > max_page_width:
            ratio = max_page_width / total_width
            col_widths_mm = [w * ratio for w in col_widths_mm]

        # Determine font size based on number of columns
        font_size = 9
        if n_cols > 10:
            font_size = 7
        elif n_cols > 6:
            font_size = 8

        pdf.set_font_size(font_size)
        row_height = font_size * 0.55

        # Handle merged cells
        merged_ranges = list(ws.merged_cells.ranges)

        for row_idx in range(1, n_rows + 1):
            x_start = margin
            y_start = pdf.get_y()

            # Check page break
            if y_start + row_height > 297 - margin:
                pdf.add_page()
                y_start = pdf.get_y()

            for col_idx in range(1, n_cols + 1):
                cell = ws.cell(row=row_idx, column=col_idx)

                # Check if cell is part of a merged range (but not the top-left)
                is_merged_hidden = False
                for mr in merged_ranges:
                    if (row_idx, col_idx) != (mr.min_row, mr.min_col) and \
                       mr.min_row <= row_idx <= mr.max_row and \
                       mr.min_col <= col_idx <= mr.max_col:
                        is_merged_hidden = True
                        break

                col_w = col_widths_mm[col_idx - 1]
                pdf.set_xy(x_start, y_start)

                if not is_merged_hidden:
                    value = cell.value
                    text = str(value) if value is not None else ""

                    # Format numbers
                    if isinstance(value, float):
                        text = f"{value:.2f}"

                    # Bold for header row (first row)
                    border = 1 if row_idx == 1 or n_rows <= 50 else "B"

                    fill = False
                    if row_idx == 1:
                        pdf.set_fill_color(230, 230, 230)
                        fill = True

                    pdf.cell(w=col_w, h=row_height, text=text[:50], border=border,
                             align="L", fill=fill)
                else:
                    pdf.cell(w=col_w, h=row_height, text="", border=0)

                x_start += col_w

            pdf.ln(row_height)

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
                pdf.set_font("Noto", size=10)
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
                pdf.set_font("SysCJK", size=10)
                return
            except Exception:
                continue

    pdf.set_font("Helvetica", size=10)
