# Batch File-to-PDF Converter

A web application for converting multiple files (Word, PowerPoint, Excel, images, SVG) to PDF with OCR capabilities.

## Features

- 📁 **Batch Upload**: Drag-and-drop multiple files at once
- 📄 **Multi-format Support**: DOCX, PPTX, XLSX, JPG, JPEG, PNG, SVG
- 🔍 **OCR**: Optical Character Recognition with 163+ languages
- 🌐 **Multi-language**: Including Chinese (Traditional/Simplified), Japanese, Korean, etc.
- 💾 **Batch Download**: Download individual PDFs or all as ZIP

## Quick Start

### Option 1: Double-click to Start (Easiest)

1. Open Finder
2. Navigate to the project folder
3. **Double-click `start.command`**
4. Open browser → `http://localhost:8000`

### Option 2: Terminal Command

```bash
cd "/Users/thera/Claude Code/transfer pdf"
DYLD_LIBRARY_PATH=/opt/homebrew/lib python3 run.py
```

Then open: `http://localhost:8000`

## How to Use

1. **Upload Files**: Drag files into the drop zone (or click to select)
2. **Select OCR Languages**: Choose your preferred languages (multi-select supported)
3. **Convert**: Click upload, wait for conversion
4. **Download**: 
   - Download individual PDFs
   - Or download all as ZIP

## Supported File Types

- **Documents**: `.docx`, `.pptx`, `.xlsx`
- **Images**: `.jpg`, `.jpeg`, `.png`
- **Vector**: `.svg`

## Technical Stack

- **Backend**: FastAPI + Python
- **Frontend**: HTML5, CSS3, JavaScript
- **OCR**: Tesseract (163+ languages)
- **Converters**: fpdf2, python-docx, python-pptx, openpyxl, cairosvg

## Requirements

- Python 3.8+
- Tesseract OCR (install with `brew install tesseract`)
- Dependencies in `requirements.txt`

## Installation

```bash
pip install -r requirements.txt
brew install tesseract
```

## Project Structure

```
transfer-pdf/
├── app/
│   ├── main.py           # FastAPI app setup
│   ├── routes.py         # API endpoints
│   ├── config.py         # Configuration
│   └── converters/       # File converters
│       ├── image_converter.py
│       ├── docx_converter.py
│       ├── pptx_converter.py
│       ├── xlsx_converter.py
│       └── svg_converter.py
├── static/               # Frontend files
│   ├── index.html
│   ├── app.js
│   └── style.css
├── start.command         # Quick start for macOS
├── start.sh              # Shell script startup
└── requirements.txt      # Python dependencies
```

## License

MIT
