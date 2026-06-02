import requests
import json

from app.config import OLLAMA_BASE_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT_SECONDS


def extract_marksheet_data(ocr_text):

    prompt = f"""
You are a marksheet extraction engine.

IMPORTANT RULES:

1. Return ONLY valid JSON.
2. Do not return markdown.
3. Do not use ```json.
4. Do not explain anything.
5. Missing values should be empty strings with confidence 0.0.
6. Output must start with {{ and end with }}.
7. Every field must contain:
   - value
   - confidence
8. Return complete JSON.
9. Do not truncate output.
10. Do NOT return the empty template. Fill values from the OCR TEXT.
11. Use the OCR TEXT even if labels are noisy, misspelled, or mixed with other languages.
12. For candidate details, look near labels such as Name, Roll No, Registration No, Date of Birth, School, Board, Certificate, and Exam.
13. For subject marks, identify rows containing subject names and nearby max marks, obtained marks, totals, and grades.
14. Confidence should be high only when the value appears clearly in OCR text, medium when inferred from nearby labels, and 0.0 when missing.
15. If a field is absent, leave only that field empty. Do not make all fields empty when OCR text contains usable data.

Schema:

{{
  "candidate_details": {{
    "name": {{
      "value": "",
      "confidence": 0.0
    }},
    "father_name": {{
      "value": "",
      "confidence": 0.0
    }},
    "mother_name": {{
      "value": "",
      "confidence": 0.0
    }},
    "roll_no": {{
      "value": "",
      "confidence": 0.0
    }},
    "registration_no": {{
      "value": "",
      "confidence": 0.0
    }},
    "dob": {{
      "value": "",
      "confidence": 0.0
    }},
    "exam_year": {{
      "value": "",
      "confidence": 0.0
    }},
    "board_university": {{
      "value": "",
      "confidence": 0.0
    }},
      "institution": {{
        "value": "",
        "confidence": 0.0
      }}
  }},
  "subjects": [
    {{
      "subject": {{
        "value": "",
        "confidence": 0.0
      }},
      "max_marks_or_credits": {{
        "value": "",
        "confidence": 0.0
      }},
      "obtained_marks_or_credits": {{
        "value": "",
        "confidence": 0.0
      }},
      "grade": {{
        "value": "",
        "confidence": 0.0
      }}
    }}
  ],
  "overall_result": {{
    "value": "",
    "confidence": 0.0
  }},
  "overall_grade_or_division": {{
    "value": "",
    "confidence": 0.0
  }},
  "issue_date": {{
    "value": "",
    "confidence": 0.0
  }},
  "issue_place": {{
    "value": "",
    "confidence": 0.0
  }}
}}

OCR TEXT:

{ocr_text}
"""

    response = requests.post(
        f"{OLLAMA_BASE_URL.rstrip('/')}/api/generate",
        json={
            "model": OLLAMA_MODEL,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": 0,
                "num_predict": 2048
            }
        },
        timeout=OLLAMA_TIMEOUT_SECONDS
    )

    if response.status_code != 200:
        print("\n===== OLLAMA ERROR =====\n")
        print(response.text)
        print("\n========================\n")
        raise Exception(response.text)

    raw_response = response.json()["response"]

    print("\n===== OLLAMA RAW OUTPUT =====\n")
    print(raw_response)
    print("\n=============================\n")

    raw_response = raw_response.replace("```json", "")
    raw_response = raw_response.replace("```", "")
    raw_response = raw_response.strip()

    start = raw_response.find("{")
    end = raw_response.rfind("}")

    if start != -1 and end != -1:
        raw_response = raw_response[start:end + 1]

    try:
        structured_json = json.loads(raw_response)
        return normalize_marksheet_data(structured_json)

    except Exception as e:
        return {
            "error": str(e),
            "raw_output": raw_response
        }


def normalize_marksheet_data(data):
    if not isinstance(data, dict):
        data = {}

    candidate = data.get("candidate_details") or {}
    if not isinstance(candidate, dict):
        candidate = {}

    normalized = {
        "candidate_details": {
            "name": _field(candidate.get("name")),
            "father_name": _field(candidate.get("father_name")),
            "mother_name": _field(candidate.get("mother_name")),
            "roll_no": _field(candidate.get("roll_no")),
            "registration_no": _field(candidate.get("registration_no")),
            "dob": _field(candidate.get("dob")),
            "exam_year": _field(candidate.get("exam_year")),
            "board_university": _field(candidate.get("board_university")),
            "institution": _field(candidate.get("institution")),
        },
        "subjects": [],
        "overall_result": _field(data.get("overall_result")),
        "overall_grade_or_division": _field(data.get("overall_grade_or_division")),
        "issue_date": _field(data.get("issue_date")),
        "issue_place": _field(data.get("issue_place")),
    }

    for subject in data.get("subjects") or []:
        if not isinstance(subject, dict):
            continue

        normalized["subjects"].append(
            {
                "subject": _field(subject.get("subject")),
                "max_marks_or_credits": _field(subject.get("max_marks_or_credits") or subject.get("max_marks")),
                "obtained_marks_or_credits": _field(subject.get("obtained_marks_or_credits") or subject.get("obtained_marks")),
                "grade": _field(subject.get("grade")),
            }
        )

    return normalized


def _field(value):
    if isinstance(value, dict):
        return {
            "value": str(value.get("value") or ""),
            "confidence": _confidence(value.get("confidence")),
        }

    return {
        "value": "" if value is None else str(value),
        "confidence": 0.0 if value in (None, "") else 0.65,
    }


def _confidence(value):
    try:
        return max(0.0, min(1.0, float(value)))
    except (TypeError, ValueError):
        return 0.0
