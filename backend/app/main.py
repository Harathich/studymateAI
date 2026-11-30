from fastapi import FastAPI, UploadFile, HTTPException
from pathlib import Path
import zipfile
import io
from app.services.parser import extract_text_from_pdf, extract_text_from_ppt


class InvalidDocumentError(Exception):
    pass

def validate_document(file_bytes: bytes, filename: str) -> str:
    if not file_bytes:
        raise InvalidDocumentError("Uploaded file is empty")

    extention = Path(filename).suffix.lower()

    if extention == ".pdf":
        if not file_bytes.startswith(b"%PDF-"):
            raise InvalidDocumentError("Please upload a valid pdf document")
        return "pdf"
    elif extention == ".pptx":
        if not file_bytes.startswith(b"PK"):
            raise InvalidDocumentError("Please upload a valid PPTX document")
        try:
            with zipfile.ZipFile(io.BytesIO(file_bytes)) as archive:

                required_files = {
                    "[Content_Types].xml",
                    "ppt/presentation.xml"
                }
                actual_files = set(archive.namelist())

                if not required_files.issubset(actual_files):
                    raise InvalidDocumentError(
                        "Invalid PPTX package archive"
                    )
                if archive.testzip() is not None:
                    raise InvalidDocumentError(
                        "Corrupted PPTX archive"
                    )
        except zipfile.BadZipFile as exc:
            raise InvalidDocumentError(
                "Invalid PPTX ZIP archive"
            ) from exc
        return "pptx"
    else:
        raise InvalidDocumentError(
            "Only PDF and PPTX files are supported."
        )

app = FastAPI()
@app.post("/upload")
async def upload_document(file: UploadFile):

    filename = file.filename
    file_extension = Path(filename).suffix.lstrip(".").lower()
    file_bytes = await file.read()
    

    try:
        doc_type = validate_document(file_bytes, filename)
        if doc_type == "pdf":
            extracted_text = extract_text_from_pdf(file_bytes)

        else:
            extracted_text = extract_text_from_ppt(file_bytes)

    except InvalidDocumentError as e:
        raise HTTPException(status_code=400, detail=str(e))
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail="Internal Server error during document parsing"
        ) from e

    finally:
        await file.close()

    return {
        "filename": filename,
        "file_type": file_extension,
        "extracted_text": extracted_text,
        "message": "Document processed successfully"
    }
