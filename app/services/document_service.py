from pypdf import PdfReader
from docx import Document
from pypdf.errors import PdfReadError
from zipfile import BadZipFile, ZipFile
from docx.opc.exceptions import PackageNotFoundError
from docx.text.paragraph import Paragraph
from docx.table import Table



ALLOWED_DOCUMENT_EXTENSIONS = {".pdf", ".docx", ".txt"}
MAX_PDF_PAGES = 100
MAX_EXTRACTED_TEXT_CHARS = 500000
MAX_DOC_UNCOMPRESSED_BYTES = 50 * 1024 * 1024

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

                uncompressed_size = sum(
                    file_info.file_size
                    for file_info in docx_archive.infolist()   
                )

                #- infolist() retrieves information about every file inside the ZIP archive.
                # - file_info.file_size gives the uncompressed size of an individual file.
                # - sum() adds the sizes of all those files.

                if uncompressed_size > MAX_DOC_UNCOMPRESSED_BYTES:
                    raise ValueError("DOCX file exceeds the allowed uncompressed size.")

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

            if len(reader.pages) > MAX_PDF_PAGES:
                raise ValueError("PDF exceeds the allowed page limit.")
            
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

            for block in document.iter_inner_content():

                if isinstance(block, Paragraph):
                    extracted_text.append(block.text)

                elif isinstance(block, Table):
                    for row in block.rows:
                        cell_texts = []

                        for cell in row.cells:
                            cleaned_text = cell.text.strip()
                            cell_texts.append(cleaned_text)

                        row_text = " | ".join(cell_texts)

                        extracted_text.append(row_text)  

                    # Result

                    #Term | Definition
                    #DNA | Genetic material
                    #RNA | Ribonucleic acid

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

    if len(extracted_text) > MAX_EXTRACTED_TEXT_CHARS:
        raise ValueError("Extracted document text exceeds the allowed limit.")

    
    return extracted_text
    








# - Original exception: PdfReadError.
# - New exception: ValueError.
# - from error : connects the two