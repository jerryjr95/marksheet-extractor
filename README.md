# Marksheet Extraction API

AI-assisted FastAPI service that accepts a marksheet image or PDF and returns structured JSON with field-level confidence scores.

## Features

- Accepts JPG, PNG, and PDF uploads.
- Rejects unsupported formats and files larger than 10 MB.
- JWT bearer authorization.
- OCR with PaddleOCR.
- LLM-based structuring and normalization through local Ollama.
- Consistent JSON schema for candidate details, subjects, result, grade/division, and issue details.
- Lightweight confidence calibration using OCR confidence, text similarity, and LLM confidence.
- Optional OCR bounding boxes are attached when PaddleOCR returns them.

## Setup

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and update the values:

```bash
SECRET_KEY=replace_with_a_secure_random_key
ADMIN_USERNAME=admin
ADMIN_PASSWORD=change_this_password
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=qwen2.5:1.5b
```

Install Ollama, then pull the configured model:

```bash
ollama pull qwen2.5:1.5b
```

## Run

```bash
uvicorn app.main:app --reload
```

Swagger UI will be available at:

```text
http://127.0.0.1:8000/docs
```

## Authentication

Get a token:

```bash
curl -X POST http://127.0.0.1:8000/token ^
  -F username=admin ^
  -F password=change_this_password
```

Use the returned token as a bearer token for `/extract`.

## Extract

```bash
curl -X POST http://127.0.0.1:8000/extract ^
  -H "Authorization: Bearer <TOKEN>" ^
  -F "file=@samples/your_marksheet.png"
```

## Response Shape

```json
{
  "filename": "marksheet.png",
  "structured_data": {
    "candidate_details": {
      "name": { "value": "", "confidence": 0.0 },
      "father_name": { "value": "", "confidence": 0.0 },
      "mother_name": { "value": "", "confidence": 0.0 },
      "roll_no": { "value": "", "confidence": 0.0 },
      "registration_no": { "value": "", "confidence": 0.0 },
      "dob": { "value": "", "confidence": 0.0 },
      "exam_year": { "value": "", "confidence": 0.0 },
      "board_university": { "value": "", "confidence": 0.0 },
      "institution": { "value": "", "confidence": 0.0 }
    },
    "subjects": [
      {
        "subject": { "value": "", "confidence": 0.0 },
        "max_marks_or_credits": { "value": "", "confidence": 0.0 },
        "obtained_marks_or_credits": { "value": "", "confidence": 0.0 },
        "grade": { "value": "", "confidence": 0.0 }
      }
    ],
    "overall_result": { "value": "", "confidence": 0.0 },
    "overall_grade_or_division": { "value": "", "confidence": 0.0 },
    "issue_date": { "value": "", "confidence": 0.0 },
    "issue_place": { "value": "", "confidence": 0.0 }
  }
}
```

## Tests

```bash
python -m pytest -q
```

The tests mock the heavy extraction path so they can run without Ollama or OCR model downloads.

## Deployment

Deploy with any Python hosting platform that supports FastAPI, for example Render, Railway, Fly.io, or an Azure/AWS/GCP VM. The deployed service must have:

- The environment variables from `.env.example`.
- Ollama or another compatible LLM endpoint reachable from the app.
- Enough memory for PaddleOCR and the selected LLM.

