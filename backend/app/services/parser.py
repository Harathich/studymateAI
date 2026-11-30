import io
from pypdf import PdfReader
from pptx import Presentation
from fastapi import HTTPException


def extract_text_from_pdf(file_bytes: bytes) -> str:
    pdf_stream = io.BytesIO(file_bytes)

    reader = PdfReader(pdf_stream)
    extracted_text = []

    for page in reader.pages:
        text = page.extract_text()

        if text:
            extracted_text.append(text)

    return "\n".join(extracted_text)

def extract_text_from_ppt(file_bytes: bytes) -> str:
    pptx_stream = io.BytesIO(file_bytes)

    presentation = Presentation(pptx_stream)
    extracted_text = []

    for slide in presentation.slides:
        for shape in slide.shapes:

            if shape.has_text_frame:
                extracted_text.append(shape.text)
            elif shape.has_table:
                for row in shape.table.rows:
                    for cell in row.cells:
                        extracted_text.append(cell.text)

    return "\n".join(extracted_text)

    

