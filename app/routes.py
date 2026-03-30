import asyncio
import io
import uuid
import zipfile
from pathlib import Path

from fastapi import APIRouter, UploadFile, File, Form, HTTPException
from fastapi.responses import FileResponse, StreamingResponse

from .config import TEMP_DIR, MAX_FILES_PER_BATCH
from .converters import get_converter, SUPPORTED_EXTENSIONS

router = APIRouter()

# In-memory batch status tracking
batches: dict[str, dict] = {}


@router.post("/convert")
async def convert_files(
    files: list[UploadFile] = File(...),
    ocr_lang: str = Form("eng"),
):
    if len(files) > MAX_FILES_PER_BATCH:
        raise HTTPException(400, f"最多 {MAX_FILES_PER_BATCH} 個檔案")

    batch_id = uuid.uuid4().hex[:12]
    originals_dir = TEMP_DIR / batch_id / "originals"
    converted_dir = TEMP_DIR / batch_id / "converted"
    originals_dir.mkdir(parents=True)
    converted_dir.mkdir(parents=True)

    file_infos = []
    for i, f in enumerate(files):
        ext = Path(f.filename).suffix.lower()
        if ext not in SUPPORTED_EXTENSIONS:
            file_infos.append({
                "file_id": str(i),
                "name": f.filename,
                "status": "error",
                "error": f"不支援的檔案格式: {ext}",
            })
            continue

        saved_path = originals_dir / f.filename
        content = await f.read()
        saved_path.write_bytes(content)

        file_infos.append({
            "file_id": str(i),
            "name": f.filename,
            "status": "queued",
            "error": None,
        })

    batches[batch_id] = {"files": file_infos, "ocr_lang": ocr_lang}

    # Start background conversion
    asyncio.create_task(_convert_batch(batch_id))

    return {"batch_id": batch_id, "files": file_infos}


async def _convert_batch(batch_id: str):
    batch = batches[batch_id]
    originals_dir = TEMP_DIR / batch_id / "originals"
    converted_dir = TEMP_DIR / batch_id / "converted"
    ocr_lang = batch["ocr_lang"]

    for info in batch["files"]:
        if info["status"] == "error":
            continue

        info["status"] = "processing"
        src = originals_dir / info["name"]
        stem = Path(info["name"]).stem
        ext = Path(info["name"]).suffix.lstrip(".")
        pdf_name = f"{stem}_{ext}.pdf"
        dst = converted_dir / pdf_name

        try:
            converter = get_converter(info["name"])
            if converter is None:
                info["status"] = "error"
                info["error"] = "無對應轉換器"
                continue

            await asyncio.to_thread(converter, str(src), str(dst), ocr_lang)
            info["status"] = "done"
            info["pdf_name"] = pdf_name
        except Exception as e:
            info["status"] = "error"
            info["error"] = str(e)


@router.get("/status/{batch_id}")
async def get_status(batch_id: str):
    if batch_id not in batches:
        raise HTTPException(404, "找不到此批次")
    return {"batch_id": batch_id, "files": batches[batch_id]["files"]}


@router.get("/download/{batch_id}/all")
async def download_all(batch_id: str):
    if batch_id not in batches:
        raise HTTPException(404, "找不到此批次")

    converted_dir = TEMP_DIR / batch_id / "converted"
    pdf_files = list(converted_dir.glob("*.pdf"))
    if not pdf_files:
        raise HTTPException(404, "沒有已轉換的檔案")

    zip_buffer = io.BytesIO()
    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        for pdf_file in pdf_files:
            zf.write(pdf_file, pdf_file.name)
    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={
            "Content-Disposition": f'attachment; filename="converted_{batch_id}.zip"'
        },
    )


@router.get("/download/{batch_id}/{file_id}")
async def download_file(batch_id: str, file_id: str):
    if batch_id not in batches:
        raise HTTPException(404, "找不到此批次")

    batch = batches[batch_id]
    info = next((f for f in batch["files"] if f["file_id"] == file_id), None)
    if not info or info["status"] != "done":
        raise HTTPException(404, "檔案尚未完成轉換")

    pdf_path = TEMP_DIR / batch_id / "converted" / info["pdf_name"]
    if not pdf_path.exists():
        raise HTTPException(404, "檔案不存在")

    return FileResponse(
        str(pdf_path),
        media_type="application/pdf",
        filename=info["pdf_name"],
    )


@router.get("/languages")
async def list_languages():
    import subprocess

    try:
        result = subprocess.run(
            ["tesseract", "--list-langs"],
            capture_output=True, text=True, timeout=10,
        )
        output = (result.stdout + result.stderr).strip()
        lines = output.split("\n")
        # First line is the path header, rest are language codes
        langs = [line.strip() for line in lines[1:] if line.strip() and not line.startswith("List")]
        return {"languages": langs}
    except Exception:
        return {"languages": ["eng"]}
