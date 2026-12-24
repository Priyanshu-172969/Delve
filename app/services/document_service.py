from pypdf import PdfReader
from docx import Document
from pypdf.errors import PdfReadError
from zipfile import BadZipFile, ZipFile
from docx.opc.exceptions import PackageNotFoundError

ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".txt"}

def validate_file_signature(uploaded_file, extension):

    header = uploaded_file.stream.read(1024)
    uploaded_file.stream.seek(0)

    if extension == ".pdf" and b"%PDF-" not in header:
        raise ValueError("Invalid PDF file")
    
    # The 'b' prefix represents bytes instead of a normal string.
    # Uploaded files are read as raw bytes.
    # b"%PDF-" is the characteristic PDF header marker.
    # We check the actual file contents instead of trusting its extension.
    # This is an initial file-format check, not a complete security check.
    
    if extension == ".docx":
        try:
            with ZipFile(uploaded_file.stream) as docx_archive:

                contents = set(docx_archive.namelist())
                required_parts = { "[Content_Types].xml", "word/document.xml"}

                if not required_parts.issubset(contents):
                    raise ValueError("Invalid Docx file")
                        

        except BadZipFile as error:
            raise ValueError("Invalid Docx file") from error

        finally:
            uploaded_file.stream.seek(0)  

    return True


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
    
    validate_file_signature(uploaded_file, extension)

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