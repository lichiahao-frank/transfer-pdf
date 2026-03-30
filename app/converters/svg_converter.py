"""Convert SVG files to PDF using cairosvg."""
import os

# Ensure cairocffi can find the homebrew cairo library
if not os.environ.get("DYLD_LIBRARY_PATH"):
    homebrew_lib = "/opt/homebrew/lib"
    if os.path.exists(os.path.join(homebrew_lib, "libcairo.2.dylib")):
        os.environ["DYLD_LIBRARY_PATH"] = homebrew_lib

import cairosvg


def convert_svg_to_pdf(src: str, dst: str, ocr_lang: str = "eng"):
    cairosvg.svg2pdf(url=src, write_to=dst, dpi=300)
