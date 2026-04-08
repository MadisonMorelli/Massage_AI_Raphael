import os
from PyPDF2 import PdfReader

DATA_FOLDER = "data"


def load_pdf_to_text(pdf_path):
    reader = PdfReader(pdf_path)
    text = ""

    for page in reader.pages:
        text += page.extract_text() + "\n"

    return text


def split_into_chapters(text):
    # Simple split (you can improve later)
    chapters = text.split("CHAPTER")

    results = {}

    for i, chunk in enumerate(chapters):
        if len(chunk.strip()) < 100:
            continue

        filename = f"chapter{i}.txt"
        path = os.path.join(DATA_FOLDER, filename)

        with open(path, "w", encoding="utf-8") as f:
            f.write(chunk)

        results[filename] = chunk[:100]

    return results