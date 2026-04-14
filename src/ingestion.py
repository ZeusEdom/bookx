from __future__ import annotations

from io import BytesIO

from pypdf import PdfReader


ALLOWED_EXTENSIONS = {"txt", "pdf"}



def _extension(filename: str) -> str:
    parts = filename.lower().rsplit(".", maxsplit=1)
    if len(parts) != 2:
        return ""
    return parts[1]



def extract_text_from_upload(file_name: str, raw_bytes: bytes) -> str:
    ext = _extension(file_name)
    if ext not in ALLOWED_EXTENSIONS:
        raise ValueError("Unsupported file type. Please upload TXT or PDF.")

    if ext == "txt":
        return raw_bytes.decode("utf-8", errors="ignore")

    reader = PdfReader(BytesIO(raw_bytes))
    pages: list[str] = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)
