# Installation Guide

Complete setup instructions for the Batch File-to-PDF Converter.

## Prerequisites

- **Python 3.8 or higher**
- **Tesseract OCR** (required for OCR functionality)
- **pip** (Python package manager)

## Step 1: Install Tesseract OCR

### macOS (Homebrew)

```bash
brew install tesseract
```

After installation, verify:
```bash
tesseract --version
tesseract --list-langs
```

### Windows

1. Download the installer from: https://github.com/UB-Mannheim/tesseract/wiki
2. Run the installer (recommend installing to `C:\Program Files\Tesseract-OCR`)
3. Add to your system PATH (usually done automatically)
4. Verify in Command Prompt:
   ```
   tesseract --version
   ```

### Linux (Ubuntu/Debian)

```bash
sudo apt-get update
sudo apt-get install tesseract-ocr
```

Verify:
```bash
tesseract --version
```

---

## Step 2: Clone the Repository

```bash
git clone https://github.com/lichiahao-frank/transfer-pdf.git
cd transfer-pdf
```

Or download the ZIP:
- Visit: https://github.com/lichiahao-frank/transfer-pdf
- Click **Code** → **Download ZIP**
- Extract the folder

---

## Step 3: Create Virtual Environment (Recommended)

### macOS/Linux

```bash
cd transfer-pdf
python3 -m venv venv
source venv/bin/activate
```

### Windows

```bash
cd transfer-pdf
python -m venv venv
venv\Scripts\activate
```

---

## Step 4: Install Python Dependencies

```bash
pip install -r requirements.txt
```

This installs:
- FastAPI (web framework)
- Uvicorn (server)
- python-docx, python-pptx, openpyxl (Office converters)
- Pillow (image processing)
- pytesseract (OCR wrapper)
- fpdf2 (PDF generation)
- cairosvg (SVG converter)
- aiofiles (async file operations)

---

## Step 5: Download Optional Language Packs

The app includes English by default. To add more OCR languages:

```bash
# Add Chinese, Japanese, Korean
tesseract-ocr download chi_tra  # Traditional Chinese
tesseract-ocr download chi_sim  # Simplified Chinese
tesseract-ocr download jpn      # Japanese
tesseract-ocr download kor      # Korean
```

Or install all languages:
```bash
tesseract-ocr download all
```

---

## Step 6: Start the Application

### Option A: Quick Start (macOS)

```bash
./start.command
```

Then open: http://localhost:8000

### Option B: Shell Script

```bash
./start.sh
```

Then open: http://localhost:8000

### Option C: Manual Start

```bash
export DYLD_LIBRARY_PATH=/opt/homebrew/lib  # macOS only
python3 run.py
```

Then open: http://localhost:8000

---

## Troubleshooting

### "pytesseract.TesseractNotFoundError"

**Problem**: Tesseract not found

**Solution**:
- **macOS**: `brew install tesseract`
- **Windows**: Install from https://github.com/UB-Mannheim/tesseract/wiki
- **Linux**: `sudo apt-get install tesseract-ocr`

---

### "no library called 'cairo'" (macOS)

**Problem**: cairosvg can't find cairo library

**Solution**: Already handled by `start.command` and `start.sh`

If still getting error:
```bash
brew install cairo
export DYLD_LIBRARY_PATH=/opt/homebrew/lib
python3 run.py
```

---

### Port 8000 Already in Use

**Problem**: "Address already in use"

**Solution**:
1. Kill existing process:
   ```bash
   lsof -ti:8000 | xargs kill -9
   ```

2. Or use different port:
   - Edit `run.py`
   - Change `port=8000` to `port=8001`

---

### Tesseract Language Not Found

**Problem**: Selected language shows as unavailable

**Solution**:
```bash
# Download the language pack
tesseract-ocr download [lang_code]

# Verify installed languages
tesseract --list-langs
```

Common language codes:
- `eng` - English
- `chi_tra` - Traditional Chinese
- `chi_sim` - Simplified Chinese
- `jpn` - Japanese
- `kor` - Korean
- `fra` - French
- `deu` - German
- `spa` - Spanish

---

### Memory/CPU Issues

**Problem**: Slow conversion or high CPU usage

**Solution**:
- Don't upload too many large files at once (recommended max: 30 files)
- Close other applications
- Increase available RAM
- Use smaller file sizes when possible

---

### Virtual Environment Not Activating

**macOS/Linux**:
```bash
source venv/bin/activate
```

**Windows**:
```bash
venv\Scripts\activate
```

You should see `(venv)` prefix in your terminal.

---

## Uninstall

```bash
# Remove project folder
rm -rf transfer-pdf

# Or keep the folder but remove virtual environment
rm -rf venv
```

---

## Next Steps

1. Open http://localhost:8000
2. Drag and drop files to test
3. Select OCR languages
4. Download converted PDFs

For more info, see [README.md](README.md)
