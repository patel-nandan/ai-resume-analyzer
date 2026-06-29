"""Extract plain text from resume files (PDF and DOCX)."""

import os
from typing import Tuple

import pdfplumber
from docx import Document


ALLOWED_EXTENSIONS = {"pdf", "docx"}


def allowed_file(filename: str) -> bool:
    """Return True if the file has an allowed extension."""
    if not filename or "." not in filename:
        return False
    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


def get_file_extension(filename: str) -> str:
    """Return the lowercase file extension without the dot."""
    return filename.rsplit(".", 1)[1].lower()


def extract_text_from_pdf(file_path: str) -> str:
    """Extract text from a PDF file using pdfplumber."""
    text_parts = []

    with pdfplumber.open(file_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text_parts.append(page_text.strip())

    return "\n\n".join(text_parts).strip()


def extract_text_from_docx(file_path: str) -> str:
    """Extract text from a DOCX file using python-docx."""
    document = Document(file_path)
    text_parts = []

    for paragraph in document.paragraphs:
        if paragraph.text.strip():
            text_parts.append(paragraph.text.strip())

    for table in document.tables:
        for row in table.rows:
            row_cells = [cell.text.strip() for cell in row.cells if cell.text.strip()]
            if row_cells:
                text_parts.append(" | ".join(row_cells))

    return "\n".join(text_parts).strip()


def extract_resume_text(file_path: str, filename: str) -> Tuple[str, str]:
    """
    Extract text from a resume file based on its extension.

    Returns:
        A tuple of (extracted_text, error_message).
        If successful, error_message is an empty string.
    """
    if not os.path.exists(file_path):
        return "", "Uploaded file could not be found on the server."

    extension = get_file_extension(filename)

    try:
        if extension == "pdf":
            text = extract_text_from_pdf(file_path)
        elif extension == "docx":
            text = extract_text_from_docx(file_path)
        else:
            return "", "Unsupported file type. Please upload a PDF or DOCX file."

        if not text:
            return "", (
                "Could not extract text from the resume. "
                "The file may be empty, scanned, or image-based."
            )

        return text, ""

    except Exception as exc:
        return "", f"Failed to parse resume: {exc}"
