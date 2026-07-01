"""OCR service for extracting text from images and PDFs."""

import io
from typing import BinaryIO

from PIL import Image
import pytesseract
from pdf2image import convert_from_bytes


SUPPORTED_IMAGE_EXTENSIONS = {'png', 'jpg', 'jpeg'}
SUPPORTED_PDF_EXTENSIONS = {'pdf'}


def _extract_text_from_image_bytes(image_bytes: bytes) -> str:
    with Image.open(io.BytesIO(image_bytes)) as image:
        return pytesseract.image_to_string(image, lang='eng')


def _extract_text_from_pdf_bytes(pdf_bytes: bytes) -> str:
    pages = convert_from_bytes(pdf_bytes, dpi=300)
    text_parts = []
    for page in pages:
        text_parts.append(pytesseract.image_to_string(page, lang='eng'))
    return '\n'.join(text_parts)


def extract_text_from_upload(file_storage) -> str:
    """Extract text from an uploaded image or PDF file."""
    filename = file_storage.filename or ''
    extension = filename.lower().rsplit('.', 1)[-1] if '.' in filename else ''
    content = file_storage.read()
    file_storage.stream.seek(0)

    if extension in SUPPORTED_IMAGE_EXTENSIONS:
        return _extract_text_from_image_bytes(content)

    if extension in SUPPORTED_PDF_EXTENSIONS:
        return _extract_text_from_pdf_bytes(content)

    raise ValueError('Unsupported file type for OCR extraction.')
