
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pathlib import Path
from uuid import uuid4
import shutil
import os

app = FastAPI(
    title="FENIX VISION BACKEND",
    version="1.0.0",
    description="Servidor de gestion multimedia"
)

# Conexion con la aplicacion Android
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "DELETE"],
    allow_headers=["*"],
)

UPLOAD_DIR = Path(os.getenv("UPLOAD_DIR", "uploads"))
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

MAX_SIZE = 500 * 1024 * 1024  # 500 MB

ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "video/mp4": ".mp4",
    "video/webm": ".webm",
    "video/quicktime": ".mov"
}

@app.get("/")
def home():
    return {
        "app": "FENIX VISION",
        "version": "1.0.0",
        "status": "active",
        "ai": False,
        "authentication": False
    }

@app.get("/api/v1/health")
def health():
    return {
        "status": "ok",
        "backend": "active",
        "application": "FENIX VISION"
    }

@app.post("/api/v1/media/upload")
async def upload_media(file: UploadFile = File(...)):

    content_type = file.content_type or ""

    if content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=415,
            detail="Formato no permitido"
        )

    filename = str(uuid4()) + ALLOWED_TYPES[content_type]
    destination = UPLOAD_DIR / filename
    total_size = 0

    try:
        with destination.open("wb") as output:
            while True:
                chunk = await file.read(1024 * 1024)

                if not chunk:
                    break

                total_size += len(chunk)

                if total_size > MAX_SIZE:
                    raise HTTPException(
                        status_code=413,
                        detail="Archivo supera 500 MB"
                    )

                output.write(chunk)

    except Exception:
        destination.unlink(missing_ok=True)
        raise

    finally:
        await file.close()

    return {
        "status": "ok",
        "message": "Archivo guardado",
        "filename": filename,
        "type": content_type,
        "size": total_size
    }

@app.get("/api/v1/media")
def list_media():

    files = []

    for item in UPLOAD_DIR.iterdir():
        if item.is_file():
            files.append({
                "filename": item.name,
                "size": item.stat().st_size
            })

    return {
        "total": len(files),
        "files": files
    }

@app.delete("/api/v1/media/{filename}")
def delete_media(filename: str):

    if Path(filename).name != filename:
        raise HTTPException(
            status_code=400,
            detail="Nombre de archivo invalido"
        )

    target = UPLOAD_DIR / filename

    if not target.is_file():
        raise HTTPException(
            status_code=404,
            detail="Archivo no encontrado"
        )

    target.unlink()

    return {
        "status": "ok",
        "message": "Archivo eliminado"
    }
