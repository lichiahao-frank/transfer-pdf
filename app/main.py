import asyncio
import shutil
import time
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles

from .config import TEMP_DIR, CLEANUP_INTERVAL_SECONDS, BATCH_TTL_SECONDS, STATIC_DIR
from .routes import router


async def cleanup_loop():
    """Periodically remove expired batch directories."""
    while True:
        await asyncio.sleep(CLEANUP_INTERVAL_SECONDS)
        if TEMP_DIR.exists():
            cutoff = time.time() - BATCH_TTL_SECONDS
            for batch_dir in TEMP_DIR.iterdir():
                if batch_dir.is_dir() and batch_dir.stat().st_mtime < cutoff:
                    shutil.rmtree(batch_dir, ignore_errors=True)


@asynccontextmanager
async def lifespan(app: FastAPI):
    TEMP_DIR.mkdir(parents=True, exist_ok=True)
    task = asyncio.create_task(cleanup_loop())
    yield
    task.cancel()


app = FastAPI(title="Batch PDF Converter", lifespan=lifespan)
app.include_router(router, prefix="/api")
app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")
