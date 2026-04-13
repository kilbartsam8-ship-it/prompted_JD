import shutil
import sys
from pathlib import Path

from fastapi import FastAPI, File, UploadFile

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from Job_description.Jd_extraction.service import JdExtractionService


app = FastAPI(title="JD Extraction (Simple)")

UPLOAD_DIR = Path(__file__).resolve().parent / "uploads"
UPLOAD_DIR.mkdir(parents=True, exist_ok=True)

service = JdExtractionService()


@app.post("/extract")
async def extract_Jd(file: UploadFile = File(...)):
    """
    Upload a Jd PDF/DOCX/TXT and get extracted JSON.
    """
    target = UPLOAD_DIR / file.filename
    with target.open("wb") as f:
        shutil.copyfileobj(file.file, f)

    ext = target.suffix.replace(".", "").lower() or "pdf"
    return await service.extract_full(str(target), ext)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("Jd_extraction_api_test:app", host="0.0.0.0", port=5000, reload=True)
