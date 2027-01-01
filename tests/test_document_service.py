import pytest
from app.services.document_service import is_allowed_document
from io import BytesIO   # BytesIO creates a file-like object in memory. It behaves like a file, but we don't need to create a physical file on our computer.
from werkzeug.datastructures import FileStorage #It represents an uploaded file.
from app.services.document_service import validate_file_signature
from zipfile import ZipFile
from app.services.document_service import MAX_DOC_UNCOMPRESSED_BYTES
from app.services.document_service import extract_document_text
from unittest.mock import Mock, patch
from zipfile import BadZipFile
from pypdf.errors import PdfReadError
from docx import Document as WordDocument
from docx.opc.exceptions import PackageNotFoundError

from app.services.document_service import (
    MAX_PDF_PAGES,
    MAX_EXTRACTED_TEXT_CHARS
)





def test_is_allowed_document():
    assert is_allowed_document("notes.pdf") is True
    assert is_allowed_document("notes.docx") is True
    assert is_allowed_document("notes.txt") is True

def test_unsupported_extensions():

    assert is_allowed_document("photo.jpg") is False
    assert is_allowed_document("img.png") is False
    assert is_allowed_document("program.exe") is False

def test_is_allowed_document_accepts_uppercase_extensions():

    assert is_allowed_document("NOTES.PDF") is True
    assert is_allowed_document("NOTES.DOCX") is True
    assert is_allowed_document("NOTES.TXT") is True

def test_is_allowed_document_rejects_empty_or_missing_filename():

    assert is_allowed_document("") is False
    assert is_allowed_document("notes") is False
    assert is_allowed_document(None) is False


def test_validate_file_signature_accepts_valid_pdf():
    uploaded_file = FileStorage(
        stream = BytesIO(b"%PDF-1.7\nSome PDF content"),
        filename = "notes.pdf"
    )

# - stream= tells FileStorage where the file content is.
# - BytesIO() creates a file-like object in memory.
# - b means the content is in bytes, not an ordinary Python string.
# - %PDF-1.7 represents a PDF file signature.
# - \n means a new line.


    result = validate_file_signature(uploaded_file, ".pdf")

    assert result is True
    assert uploaded_file.stream.tell() == 0   #checks that the file pointer is reset to the beginning after validation.


def test_validate_file_signature_rejects_invalid_pdf():

    uploaded_file = FileStorage(
        stream=BytesIO(b"This is not a PDF file"),
        filename="notes.pdf"
    )

    with pytest.raises(ValueError, match="Invalid PDF file"):
        validate_file_signature(uploaded_file, ".pdf")    #It checks whether the function raises a ValueError.




def test_validate_file_signature_accepts_valid_docx():

    docx_stream = BytesIO()

    with ZipFile(docx_stream, "w") as docx_archive:
        docx_archive.writestr(
            "[Content_Types].xml",
            "<Types></Types>"
        )

        docx_archive.writestr(
            "word/document.xml",
            "<document></document>"
        )

    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="notes.docx"
    )

    result = validate_file_signature(uploaded_file, ".docx")

    assert result is True
    assert uploaded_file.stream.tell() == 0


def test_validate_file_signature_rejects_invalid_docx():

    uploaded_file = FileStorage(
        stream=BytesIO(b"This is not a DOCX file"),
        filename="notes.docx"
    )

    with pytest.raises(ValueError, match="Invalid Docx file"):
        validate_file_signature(uploaded_file, ".docx") 

    assert uploaded_file.stream.tell() == 0    


def test_validate_file_signature_rejects_docx_missing_required_parts():
    docx_stream = BytesIO()

    with ZipFile(docx_stream, "w") as docx_archive:
        docx_archive.writestr(
            "some_file.txt",
            "This is not a proper Word document."
        )

    docx_stream.seek(0)
    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="notes.docx"
    )

    with pytest.raises(ValueError, match="Invalid Docx file"):
        validate_file_signature(uploaded_file, ".docx")

    assert uploaded_file.stream.tell() == 0



def test_validate_file_signature_rejects_oversized_docx():
    docx_stream = BytesIO()

    large_content = b"A" * (MAX_DOC_UNCOMPRESSED_BYTES + 1)

    with ZipFile(docx_stream, "w") as docx_archive:
        docx_archive.writestr("large_file.txt", large_content)

    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="large.docx"
    )

    with pytest.raises(ValueError, match="uncompressed size"):
        validate_file_signature(uploaded_file, ".docx")

    assert uploaded_file.stream.tell() == 0



def test_validate_file_signature_accepts_docx_at_size_limit():
    docx_stream = BytesIO()

    large_content = b"A" * (MAX_DOC_UNCOMPRESSED_BYTES)

    with ZipFile(docx_stream, "w") as docx_archive:
        docx_archive.writestr("[Content_Types].xml", "")
        docx_archive.writestr("word/document.xml", "")
        docx_archive.writestr("large_file.txt", large_content)

    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="notes.docx"
    )

    result = validate_file_signature(uploaded_file, ".docx")

    assert result is True
    assert uploaded_file.stream.tell() == 0  


def test_extract_document_text_from_txt():
    uploaded_file = FileStorage(
        stream = BytesIO(b"I Love You"),
        filename= "notes.txt"
    )
  
    extracted_text = extract_document_text(uploaded_file)
    assert extracted_text == "I Love You"

def test_rejects_invalid_txt_document():
    uploaded_file = FileStorage(
        stream = BytesIO(b"\xff\xfe\xfa"),
        filename="notes.txt"
    )

    with pytest.raises(ValueError, match = "unsupported text encoding"):  # It should match partially with the valuerror message written in actual extract_document_text() function
        extract_document_text(uploaded_file)

def test_extract_document_text_rejects_empty_txt():

    uploaded_file = FileStorage(
        stream=BytesIO(b""),
        filename="empty.txt"
    )

    with pytest.raises(ValueError, match="No readable text found"):
        extract_document_text(uploaded_file)


# ============================================================
# PDF EXTRACTION TESTS
# ============================================================

def test_extract_document_text_from_pdf():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch("app.services.document_service.PdfReader") as mock_reader:

        mock_reader.return_value.is_encrypted = False
        mock_reader.return_value.pages = [Mock(), Mock()]

        mock_reader.return_value.pages[0].extract_text.return_value = "DNA stores genetic information."
        mock_reader.return_value.pages[1].extract_text.return_value = "RNA helps use that information."

        extracted_text = extract_document_text(uploaded_file)

    assert extracted_text == (
        "DNA stores genetic information.\n"
        "RNA helps use that information."
    )


def test_extract_document_text_rejects_password_protected_pdf():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch("app.services.document_service.PdfReader") as mock_reader:

        mock_reader.return_value.is_encrypted = True

        with pytest.raises(ValueError, match="Password-protected PDFs"):
            extract_document_text(uploaded_file)


def test_extract_document_text_rejects_pdf_exceeding_page_limit():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch("app.services.document_service.PdfReader") as mock_reader:

        mock_reader.return_value.is_encrypted = False

        mock_reader.return_value.pages = [
            Mock() for _ in range(MAX_PDF_PAGES + 1)
        ]

        with pytest.raises(ValueError, match="page limit"):
            extract_document_text(uploaded_file)


def test_extract_document_text_accepts_pdf_at_page_limit():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch("app.services.document_service.PdfReader") as mock_reader:

        mock_reader.return_value.is_encrypted = False

        pages = [Mock() for _ in range(MAX_PDF_PAGES)]

        for page in pages:
            page.extract_text.return_value = "Page text"

        mock_reader.return_value.pages = pages

        extracted_text = extract_document_text(uploaded_file)

    assert extracted_text == "\n".join(["Page text"] * MAX_PDF_PAGES)


def test_extract_document_text_rejects_corrupted_pdf():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch(
        "app.services.document_service.PdfReader",
        side_effect=PdfReadError("Broken PDF")
    ):

        with pytest.raises(ValueError, match="corrupted or unreadable"):
            extract_document_text(uploaded_file)


def test_extract_document_text_rejects_pdf_without_readable_text():

    uploaded_file = FileStorage(
        stream=BytesIO(b"%PDF-1.7\nFake PDF content"),
        filename="notes.pdf"
    )

    with patch("app.services.document_service.PdfReader") as mock_reader:

        mock_reader.return_value.is_encrypted = False

        page = Mock()
        page.extract_text.return_value = None

        mock_reader.return_value.pages = [page]

        with pytest.raises(ValueError, match="No readable text found"):
            extract_document_text(uploaded_file)


# ============================================================
# DOCX EXTRACTION TESTS
# ============================================================

def test_extract_document_text_from_docx():
    document = WordDocument()

    document.add_paragraph("DNA stores genetic information.")

    table = document.add_table(rows=1, cols=2)

    table.cell(0, 0).text = "DNA"
    table.cell(0, 1).text = "Genetic material"

    docx_stream = BytesIO()

    document.save(docx_stream)
    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="notes.docx"
    )

    extracted_text = extract_document_text(uploaded_file)

    assert extracted_text == (
        "DNA stores genetic information.\n"
        "DNA | Genetic material"
    )


def test_extract_document_text_rejects_empty_docx():

    document = WordDocument()

    docx_stream = BytesIO()

    document.save(docx_stream)
    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="empty.docx"
    )

    with pytest.raises(ValueError, match="No readable text found"):
        extract_document_text(uploaded_file)


@pytest.mark.parametrize("document_error", [
    BadZipFile("Invalid ZIP archive"),
    PackageNotFoundError("Missing DOCX package")
])
def test_extract_document_text_rejects_corrupted_docx(document_error):

    document = WordDocument()
    document.add_paragraph("Test document")

    docx_stream = BytesIO()

    document.save(docx_stream)
    docx_stream.seek(0)

    uploaded_file = FileStorage(
        stream=docx_stream,
        filename="notes.docx"
    )

    with patch(
        "app.services.document_service.Document",
        side_effect=document_error
    ):

        with pytest.raises(ValueError, match="corrupted or unreadable"):
            extract_document_text(uploaded_file)


# ============================================================
# ADDITIONAL DOCUMENT VALIDATION TESTS
# ============================================================

def test_extract_document_text_rejects_unsupported_file():

    uploaded_file = FileStorage(
        stream=BytesIO(b"Some image content"),
        filename="photo.jpg"
    )

    with pytest.raises(ValueError, match="Only Documents"):
        extract_document_text(uploaded_file)


def test_extract_document_text_handles_utf8_bom():

    uploaded_file = FileStorage(
        stream=BytesIO(b"\xef\xbb\xbfDNA stores genetic information."),
        filename="notes.txt"
    )

    extracted_text = extract_document_text(uploaded_file)

    assert extracted_text == "DNA stores genetic information."


def test_extract_document_text_rejects_excessive_text():

    large_content = b"A" * (MAX_EXTRACTED_TEXT_CHARS + 1)

    uploaded_file = FileStorage(
        stream=BytesIO(large_content),
        filename="notes.txt"
    )

    with pytest.raises(ValueError, match="exceeds the allowed limit"):
        extract_document_text(uploaded_file)
