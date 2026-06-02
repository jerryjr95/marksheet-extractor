from difflib import SequenceMatcher


def calibrate_confidences(data, ocr_items):
    """
    Blend model confidence with OCR evidence.

    The LLM provides semantic confidence; OCR provides source quality. Matching a
    returned value back to OCR text keeps the score grounded in the document.
    """

    for field in _iter_field_values(data):
        value = str(field.get("value") or "").strip()

        if not value:
            field["confidence"] = 0.0
            continue

        match = _best_ocr_match(value, ocr_items)
        model_confidence = _safe_float(field.get("confidence"), 0.65)

        if match:
            ocr_confidence = _safe_float(match.get("confidence"), 0.65)
            similarity = SequenceMatcher(None, value.lower(), match["text"].lower()).ratio()
            field["confidence"] = round(min(1.0, max(0.0, (model_confidence * 0.5) + (ocr_confidence * 0.3) + (similarity * 0.2))), 2)
            if match.get("bbox"):
                field["bbox"] = match["bbox"]
        else:
            field["confidence"] = round(min(0.75, max(0.0, model_confidence * 0.7)), 2)

    return data


def _iter_field_values(data):
    candidate = data.get("candidate_details") or {}
    for value in candidate.values():
        if isinstance(value, dict):
            yield value

    for subject in data.get("subjects") or []:
        if not isinstance(subject, dict):
            continue
        for key in ("subject", "max_marks_or_credits", "obtained_marks_or_credits", "grade"):
            value = subject.get(key)
            if isinstance(value, dict):
                yield value

    for key in ("overall_result", "overall_grade_or_division", "issue_date", "issue_place"):
        value = data.get(key)
        if isinstance(value, dict):
            yield value


def _best_ocr_match(value, ocr_items):
    best_item = None
    best_score = 0.0

    for item in ocr_items:
        text = str(item.get("text") or "").strip()
        if not text:
            continue

        lower_value = value.lower()
        lower_text = text.lower()

        if lower_value in lower_text or lower_text in lower_value:
            score = 1.0
        else:
            score = SequenceMatcher(None, lower_value, lower_text).ratio()

        if score > best_score:
            best_score = score
            best_item = item

    return best_item if best_score >= 0.55 else None


def _safe_float(value, default):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default
