from pathlib import Path
import io
import re
import uuid

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
from PIL import Image
import uvicorn

import database
from bg_remover import bg_remover


BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"
HISTORY_DIR = STATIC_DIR / "history"
ORIGINALS_DIR = HISTORY_DIR / "originals"
RESULTS_DIR = HISTORY_DIR / "results"
THUMBNAILS_DIR = HISTORY_DIR / "thumbnails"


app = FastAPI(title="HK Background Remover")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:8000", "http://localhost:8000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ModelRequest(BaseModel):
    model_name: str | None = None


def ensure_runtime_dirs():
    ORIGINALS_DIR.mkdir(parents=True, exist_ok=True)
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    THUMBNAILS_DIR.mkdir(parents=True, exist_ok=True)


def safe_filename(filename: str | None) -> str:
    name = Path(filename or "image").name
    cleaned = re.sub(r"[^A-Za-z0-9._-]+", "_", name).strip("._")
    return cleaned or "image"


def history_url(folder: str, filename: str) -> str:
    return f"/history/{folder}/{filename}"


def save_thumbnail(image_bytes: bytes, filename: str) -> str | None:
    try:
        thumb_path = THUMBNAILS_DIR / f"thumb_{filename}"
        with Image.open(io.BytesIO(image_bytes)) as img:
            img.thumbnail((100, 100))
            if img.mode not in {"RGB", "RGBA"}:
                img = img.convert("RGBA")
            img.save(thumb_path)
        return history_url("thumbnails", f"thumb_{filename}")
    except Exception as exc:
        print(f"Thumbnail generation failed: {exc}")
        return None


@app.on_event("startup")
async def startup_event():
    database.init_db()
    ensure_runtime_dirs()
    print(f"Startup: local model '{bg_remover.model_name}' will load on first use.")


@app.get("/health")
async def health_check():
    return bg_remover.status().__dict__


@app.post("/ensure-model")
async def ensure_model(request: ModelRequest | None = None):
    try:
        requested_model = request.model_name if request else None
        bg_remover.load_model(model_name=requested_model)
        return {"status": "ready", **bg_remover.status().__dict__}
    except Exception as exc:
        print(f"Error loading model: {exc}")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.get("/history")
async def get_history():
    return database.get_history()


@app.post("/remove-bg")
async def remove_background(file: UploadFile = File(...)):
    try:
        contents = await file.read()
        if not contents:
            raise ValueError("Uploaded file is empty.")

        file_id = str(uuid.uuid4())
        original_name = safe_filename(file.filename)
        original_filename = f"{file_id}_orig_{original_name}"
        result_filename = f"{file_id}_result.png"

        original_path = ORIGINALS_DIR / original_filename
        result_path = RESULTS_DIR / result_filename

        original_path.write_bytes(contents)
        original_thumb_url = save_thumbnail(contents, original_filename)

        entry_id = database.add_entry(
            history_url("originals", original_filename),
            status="processing",
            original_thumb_path=original_thumb_url,
        )

        try:
            processed_image_bytes = bg_remover.process_image(contents)
            result_path.write_bytes(processed_image_bytes)
            result_thumb_url = save_thumbnail(processed_image_bytes, result_filename)

            database.update_entry(
                entry_id,
                history_url("results", result_filename),
                "completed",
                result_thumb_path=result_thumb_url,
            )

            return Response(content=processed_image_bytes, media_type="image/png")
        except Exception as process_error:
            print(f"Processing failed: {process_error}")
            database.update_entry(entry_id, None, "failed")
            raise process_error

    except Exception as exc:
        print(f"Error in remove_background: {exc}")
        raise HTTPException(status_code=500, detail=str(exc)) from exc


app.mount("/", StaticFiles(directory=str(STATIC_DIR), html=True), name="static")


if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=8000)
