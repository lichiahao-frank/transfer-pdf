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
- Tesseract OCR
- Dependencies in `requirements.txt`

## Installation

See [INSTALLATION.md](INSTALLATION.md) for detailed setup instructions including:
- Tesseract OCR installation (macOS, Windows, Linux)
- Python virtual environment setup
- Dependency installation
- Troubleshooting guide

Quick start (macOS):
```bash
brew install tesseract
pip install -r requirements.txt
./start.command
```

Then open: **http://localhost:8000**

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

## Documentation

- [INSTALLATION.md](INSTALLATION.md) - Detailed setup and troubleshooting
- [README.md](README.md) - This file

## FAQ

**Q: Can I run this on Windows?**
A: Yes! Install Tesseract from https://github.com/UB-Mannheim/tesseract/wiki and follow the installation guide.

**Q: What languages does OCR support?**
A: 163+ languages including English, Chinese (Traditional/Simplified), Japanese, Korean, French, German, Spanish, and more.

**Q: Can I use this offline?**
A: Yes, once started, the app runs entirely offline. All processing happens on your computer.

**Q: What's the maximum file size?**
A: Default is 50MB per file, 30 files per batch. Adjustable in `app/config.py`.

**Q: Can I edit the PDFs after conversion?**
A: The PDFs are generated for viewing and searching. For editing, use a PDF editor.

## Troubleshooting

Common issues and solutions:
- **"Tesseract not found"**: See [INSTALLATION.md - Troubleshooting](INSTALLATION.md#troubleshooting)
- **"Port 8000 already in use"**: Kill the process or change the port
- **"Cairo library not found"** (macOS): Run with `DYLD_LIBRARY_PATH=/opt/homebrew/lib`

For more help, see [INSTALLATION.md](INSTALLATION.md)

## License

MIT License - See [LICENSE](LICENSE) file for details.

---

**Made with ❤️ by Frank Lichiao-Hao**
