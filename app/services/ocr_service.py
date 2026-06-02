# app/services/ocr_service.py

from paddleocr import PaddleOCR
from pathlib import Path

ocr = None


def get_ocr():
    global ocr

    if ocr is None:
        ocr = PaddleOCR(
            lang="en",
            use_doc_orientation_classify=False,
            use_doc_unwarping=False,
            use_textline_orientation=False
        )

    return ocr


def extract_text(image_path: str):
    """
    Extract text and confidence scores from an image.

    Returns:
    [
        {
            "text": "...",
            "confidence": 0.98
        }
    ]
    """

    image_path = str(Path(image_path))

    try:
        result = get_ocr().ocr(image_path)
    except Exception as e:
        print(f"OCR Error: {e}")
        raise

    extracted = []

    if not result:
        return extracted

    try:
        # PaddleOCR v3.x response format
        for page in result:

            if isinstance(page, dict):

                texts = page.get("rec_texts", [])
                scores = page.get("rec_scores", [])
                boxes = page.get("rec_boxes")
                if boxes is None:
                    boxes = page.get("rec_polys")
                if boxes is None:
                    boxes = []

                for index, (text, score) in enumerate(zip(texts, scores)):
                    box = boxes[index] if index < len(boxes) else None
                    extracted.append(
                        {
                            "text": str(text).strip(),
                            "confidence": float(score),
                            "bbox": _normalize_box(box)
                        }
                    )

            elif isinstance(page, list):

                # Fallback for older formats
                for item in page:

                    if len(item) < 2:
                        continue

                    text = item[1][0]
                    score = item[1][1]

                    box = item[0] if item else None
                    extracted.append(
                        {
                            "text": str(text).strip(),
                            "confidence": float(score),
                            "bbox": _normalize_box(box)
                        }
                    )

    except Exception as e:
        print(f"Result parsing error: {e}")

    return extracted


def _normalize_box(box):
    if box is None:
        return None

    try:
        values = []
        for point in box:
            if hasattr(point, "tolist"):
                point = point.tolist()

            if isinstance(point, (list, tuple)):
                values.extend([float(point[0]), float(point[1])])
            else:
                values.append(float(point))
        return values
    except Exception:
        return None


def ocr_to_text(ocr_input) -> str:
    """
    Convert OCR output into plain text.
    """

    if isinstance(ocr_input, list):
        extracted = ocr_input
    else:
        extracted = extract_text(ocr_input)

    lines = []

    for item in extracted:

        text = item.get("text", "").strip()

        if text:
            lines.append(text)

    return "\n".join(lines)
