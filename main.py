from pathlib import Path
from typing import Any

from fastapi import FastAPI, File, HTTPException, UploadFile

app = FastAPI()

MODELS_DIR = Path(__file__).parent / "models"
ARTIFACT_FILENAMES = {
    "preprocessing": "preprocessing.pkl",
    "filtering": "filtering.pkl",
    "model": "model.pkl",
}

model = None  # más adelante cargaremos aquí el modelo desde un pickle


@app.post("/predict/")
async def predict(data: dict[str, Any]):
    # data es el JSON que llega en el body, ya parseado a diccionario
    return {"y_pred": "default", "confidence": 0.7}


@app.post("/upload_model/")
async def upload_model(
    preprocessing: UploadFile = File(...),
    filtering: UploadFile = File(...),
    model: UploadFile = File(...),
):
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    uploads = {
        "preprocessing": preprocessing,
        "filtering": filtering,
        "model": model,
    }
    saved: dict[str, dict[str, Any]] = {}
    for key, upload in uploads.items():
        if not upload.filename.endswith(".pkl"):
            raise HTTPException(
                status_code=400,
                detail=f"'{key}' debe ser un fichero .pkl (recibido: {upload.filename})",
            )
        destination = MODELS_DIR / ARTIFACT_FILENAMES[key]
        contents = await upload.read()
        destination.write_bytes(contents)
        saved[key] = {"path": str(destination), "size": len(contents)}
    return {"status": "ok", "saved": saved}
