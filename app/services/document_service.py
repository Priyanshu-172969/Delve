from pypdf import PdfReader
from docx import Document
from pypdf.errors import PdfReadError
from zipfile import BadZipFile
from docx.opc.exceptions import PackageNotFoundError

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".txt"}

def is_allowed_document(filename):
    if not filename or "." not in filename:
        return False
    
    extension = "." + filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_DOCUMENT_EXTENSIONS




def extract_document_text(uploaded_file):

    filename = uploaded_file.filename
    
    if not is_allowed_document(filename):
        raise ValueError(
            "Only Documents of PDF, DOCX and TXT type are allowed"
        )

    extension = "." + filename.rsplit(".", 1)[1].lower()

    if extension == ".pdf":
        try:
            reader = PdfReader(uploaded_file.stream)

            if reader.is_encrypted:
                raise ValueError("Password-protected PDFs are not supported")
            else:
                extracted_text = []
                for page in reader.pages:
                    text = page.extract_text() or ""
                    extracted_text.append(text)
                extracted_text = "\n".join(extracted_text).strip()

        except PdfReadError as error:
            raise ValueError("The PDF file is corrupted or unreadable.") from error
        

    elif extension == ".docx":
        try:
            document = Document(uploaded_file.stream)
            extracted_text = []
            for paragraph in document.paragraphs:
                extracted_text.append(paragraph.text)
            extracted_text = "\n".join(extracted_text).strip()

        except (BadZipFile, PackageNotFoundError) as error:
            raise ValueError("The DOCX file is corrupted or unreadable.") from error



    elif extension == ".txt":

        try:
            extracted_text = uploaded_file.stream.read().decode("utf-8-sig")

        except UnicodeDecodeError as error:
            raise ValueError(
                "The TXT file contains an unsupported text encoding."
            ) from error

        
    if not extracted_text:
        raise ValueError("No readable text found in the document.")

    
    return extracted_text
    




# - Original exception: PdfReadError.
# - New exception: ValueError.
# - from error : connects the two