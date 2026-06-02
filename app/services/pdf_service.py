import fitz
import os
from pathlib import Path


def pdf_to_images(pdf_path, output_dir=None):
    if output_dir is None:
        output_dir = Path(pdf_path).with_suffix("")

    os.makedirs(output_dir, exist_ok=True)

    doc = fitz.open(pdf_path)

    image_paths = []

    for page_num in range(len(doc)):

        page = doc.load_page(page_num)

        pix = page.get_pixmap()

        image_path = os.path.join(
            output_dir,
            f"page_{page_num + 1}.png"
        )

        pix.save(image_path)

        image_paths.append(image_path)

    return image_paths
