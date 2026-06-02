from pathlib import Path
import shutil
import uuid

from fastapi import FastAPI, UploadFile, File, Form, HTTPException, Depends
from fastapi.concurrency import run_in_threadpool

from app.config import ADMIN_PASSWORD, ADMIN_USERNAME, MAX_FILE_SIZE_BYTES, UPLOAD_DIR
from app.auth import create_access_token, get_current_user
from app.services.confidence_service import (
    calibrate_confidences
)
from app.services.ocr_service import (
    extract_text,
    ocr_to_text
)

from app.services.llm_service import (
    extract_marksheet_data
)

app = FastAPI(
    title="Marksheet Extraction API",
    version="1.0.0"
)

UPLOAD_DIR.mkdir(parents=True, exist_ok=True)



@app.get("/")
def home():
    return {
        "message": "Marksheet Extraction API Running"
    }

from app.services.pdf_service import pdf_to_images
from app.schemas.marksheet_schema import MarksheetResponse


ALLOWED_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "application/pdf": ".pdf",
}

@app.post("/extract")
async def extract_marksheet(
    file: UploadFile = File(...),
    user=Depends(get_current_user)
):

    request_dir = None

    try:

        if file.content_type not in ALLOWED_TYPES:
            raise HTTPException(
                status_code=400,
                detail="Only JPG, PNG and PDF files are allowed."
            )

        content = await file.read()

        if len(content) > MAX_FILE_SIZE_BYTES:
            raise HTTPException(
                status_code=400,
                detail="File size exceeds 10 MB."
            )

        request_dir = UPLOAD_DIR / str(uuid.uuid4())
        request_dir.mkdir(parents=True, exist_ok=True)

        extension = ALLOWED_TYPES[file.content_type]
        original_name = Path(file.filename or f"upload{extension}").stem
        safe_stem = "".join(character for character in original_name if character.isalnum() or character in ("-", "_")) or "upload"
        file_path = request_dir / f"{safe_stem}{extension}"

        with file_path.open("wb") as f:
            f.write(content)

        structured_json = await run_in_threadpool(
            process_marksheet_file,
            file_path,
            file.content_type,
            request_dir
        )

        return {
            "filename": file.filename,
            "structured_data": structured_json
        }

    except HTTPException:
        raise

    except Exception as e:

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        if request_dir and request_dir.exists():
            shutil.rmtree(request_dir, ignore_errors=True)


def process_marksheet_file(file_path, content_type, request_dir):
    image_paths = [file_path]

    if content_type == "application/pdf":
        image_paths = pdf_to_images(file_path, request_dir / "pages")

    ocr_items = []

    for image_path in image_paths:
        ocr_items.extend(extract_text(str(image_path)))

    all_text = ocr_to_text(ocr_items)
    structured_json = extract_marksheet_data(all_text)

    if "error" in structured_json:
        raise ValueError(f"LLM returned invalid JSON: {structured_json['error']}")

    structured_json = calibrate_confidences(structured_json, ocr_items)
    response = validate_response(structured_json)
    return serialize_model(response)


@app.post("/token")
def login(
    username: str = Form(...),
    password: str = Form(...)
):

    if username != ADMIN_USERNAME or password != ADMIN_PASSWORD:
        raise HTTPException(
            status_code=401,
            detail="Invalid username or password"
        )

    token = create_access_token(
        {"username": username}
    )

    return {
        "access_token": token,
        "token_type": "bearer"
    }


def validate_response(data):
    if hasattr(MarksheetResponse, "model_validate"):
        return MarksheetResponse.model_validate(data)

    return MarksheetResponse.parse_obj(data)


def serialize_model(model):
    if hasattr(model, "model_dump"):
        return model.model_dump()

    return model.dict()
