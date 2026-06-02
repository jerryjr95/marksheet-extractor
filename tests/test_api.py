from fastapi.testclient import TestClient

import app.main as main


client = TestClient(main.app)


def test_token_rejects_bad_credentials():
    response = client.post(
        "/token",
        data={"username": "wrong", "password": "wrong"},
    )

    assert response.status_code == 401


def test_extract_requires_authentication():
    response = client.post(
        "/extract",
        files={"file": ("marksheet.png", b"fake", "image/png")},
    )

    assert response.status_code == 401


def test_extract_rejects_invalid_file_type():
    token = _token()

    response = client.post(
        "/extract",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("notes.txt", b"hello", "text/plain")},
    )

    assert response.status_code == 400


def test_extract_returns_structured_data(monkeypatch):
    token = _token()

    def fake_processor(file_path, content_type, request_dir):
        return {
            "candidate_details": {
                "name": {"value": "Rahul Sharma", "confidence": 0.91},
                "father_name": {"value": "", "confidence": 0.0},
                "mother_name": {"value": "", "confidence": 0.0},
                "roll_no": {"value": "123456", "confidence": 0.9},
                "registration_no": {"value": "", "confidence": 0.0},
                "dob": {"value": "", "confidence": 0.0},
                "exam_year": {"value": "2024", "confidence": 0.86},
                "board_university": {"value": "State Board", "confidence": 0.8},
                "institution": {"value": "", "confidence": 0.0},
            },
            "subjects": [
                {
                    "subject": {"value": "Mathematics", "confidence": 0.9},
                    "max_marks_or_credits": {"value": "100", "confidence": 0.9},
                    "obtained_marks_or_credits": {"value": "95", "confidence": 0.9},
                    "grade": {"value": "A", "confidence": 0.8},
                }
            ],
            "overall_result": {"value": "Pass", "confidence": 0.8},
            "overall_grade_or_division": {"value": "First Division", "confidence": 0.78},
            "issue_date": {"value": "", "confidence": 0.0},
            "issue_place": {"value": "", "confidence": 0.0},
        }

    monkeypatch.setattr(main, "process_marksheet_file", fake_processor)

    response = client.post(
        "/extract",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("marksheet.png", b"fake image bytes", "image/png")},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["structured_data"]["candidate_details"]["name"]["value"] == "Rahul Sharma"
    assert body["structured_data"]["subjects"][0]["subject"]["confidence"] == 0.9


def _token():
    response = client.post(
        "/token",
        data={"username": "admin", "password": "admin"},
    )

    assert response.status_code == 200
    return response.json()["access_token"]
