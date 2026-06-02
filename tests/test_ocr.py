from app.services.confidence_service import calibrate_confidences
from app.services.ocr_service import ocr_to_text


def test_ocr_to_text_accepts_existing_ocr_items():
    text = ocr_to_text(
        [
            {"text": "Name: Rahul Sharma", "confidence": 0.98},
            {"text": "Roll No: 123456", "confidence": 0.96},
        ]
    )

    assert "Rahul Sharma" in text
    assert "123456" in text


def test_calibrate_confidences_uses_ocr_evidence():
    data = {
        "candidate_details": {
            "name": {"value": "Rahul Sharma", "confidence": 0.7},
        },
        "subjects": [],
        "overall_result": {"value": "", "confidence": 0.6},
    }
    ocr_items = [
        {
            "text": "Rahul Sharma",
            "confidence": 0.95,
            "bbox": [1.0, 2.0, 3.0, 4.0],
        }
    ]

    calibrated = calibrate_confidences(data, ocr_items)

    assert calibrated["candidate_details"]["name"]["confidence"] > 0.7
    assert calibrated["candidate_details"]["name"]["bbox"] == [1.0, 2.0, 3.0, 4.0]
    assert calibrated["overall_result"]["confidence"] == 0.0
