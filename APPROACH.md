# Approach Note

## Extraction Pipeline

The API receives a JPG, PNG, or PDF file through FastAPI. It validates the MIME type and checks the file size before saving the upload in a per-request temporary folder. This avoids filename collisions when multiple users upload files concurrently.

For PDFs, PyMuPDF renders each page to an image. For images, the original image is processed directly. PaddleOCR extracts text, OCR confidence scores, and bounding boxes when available. The OCR text is then sent to an LLM, which structures and normalizes the data into the required marksheet schema.

The response is validated with Pydantic before it is returned. This keeps the API response consistent even when the LLM output varies.

## LLM Choice

The default model is `qwen2.5:1.5b` through Ollama. It was selected because it can run locally, keeps the non-LLM tooling open-source, and is lightweight enough for development machines. The model name and Ollama URL are environment-configurable, so the same code can use a stronger local model such as Llama or a commercial LLM endpoint if the deployment requires better extraction quality.

The LLM is used for structuring, normalization, and validation-style reasoning. The project does not rely only on regex or hardcoded field positions, which makes it more generalizable across unseen marksheet layouts.

## Confidence Logic

Each extracted field has a `confidence` value from 0 to 1. The final score blends three signals:

- LLM confidence for semantic certainty.
- OCR confidence for source text quality.
- Text similarity between the returned field value and OCR text.

If a field is missing, its confidence is set to `0.0`. If the field value cannot be matched back to OCR text, the confidence is capped lower because the value has weaker document evidence. When OCR bounding boxes are available, the matching field also receives the bounding box.

This is a simple calibration method, but it is explainable and avoids blindly trusting either OCR or the LLM alone.

## API Design Choices

The API uses JWT bearer authorization. Credentials, token secret, Ollama URL, model name, upload directory, and file size limit are read from environment variables.

Blocking OCR, PDF rendering, and LLM calls are run inside a worker thread from the async FastAPI endpoint. This keeps the server responsive enough to handle multiple requests concurrently.

The schema groups fields by purpose:

- Candidate details.
- Subject-wise marks or credits.
- Overall result, grade, or division.
- Issue date and issue place.

Each field is represented as an object with `value`, `confidence`, and optional `bbox`.

## Limitations And Future Improvements

- Batch extraction endpoint can be added by accepting multiple files and applying the same processor per file.
- A small frontend upload page can be added for demo use.
- Confidence calibration can be improved with a labelled validation set.
- Deployment still needs to be configured for the chosen public hosting platform.

