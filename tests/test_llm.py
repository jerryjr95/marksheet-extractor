from app.services.llm_service import normalize_marksheet_data


def test_normalize_marksheet_data_wraps_legacy_subject_fields():
    data = normalize_marksheet_data(
        {
            "candidate_details": {
                "name": "Rahul Sharma",
                "roll_no": {"value": "123456", "confidence": 0.9},
            },
            "subjects": [
                {
                    "subject": "Mathematics",
                    "max_marks": "100",
                    "obtained_marks": "95",
                    "grade": "A",
                }
            ],
            "overall_result": "Pass",
        }
    )

    assert data["candidate_details"]["name"]["value"] == "Rahul Sharma"
    assert data["candidate_details"]["roll_no"]["confidence"] == 0.9
    assert data["subjects"][0]["subject"]["value"] == "Mathematics"
    assert data["subjects"][0]["max_marks_or_credits"]["value"] == "100"
    assert data["subjects"][0]["obtained_marks_or_credits"]["value"] == "95"
    assert data["overall_result"]["value"] == "Pass"
