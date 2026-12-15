from io import BytesIO
from pathlib import Path
from xml.etree import ElementTree
from zipfile import BadZipFile, ZipFile

from fastapi import HTTPException
from pypdf import PdfReader
from pypdf.errors import PdfReadError


MAX_ARTICLE_FILE_SIZE = 10 * 1024 * 1024
MAX_ARTICLE_TEXT_LENGTH = 100_000
DOCX_DOCUMENT_PATH = "word/document.xml"
WORD_NAMESPACE = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def extract_article_text(filename: str, content: bytes) -> str:
    if not filename:
        raise HTTPException(status_code=400, detail="Файли мақоларо интихоб кунед")
    if len(content) > MAX_ARTICLE_FILE_SIZE:
        raise HTTPException(status_code=413, detail="Файли мақола бояд то 10 МБ бошад")

    extension = Path(filename).suffix.lower()
    if extension == ".txt":
        try:
            text = content.decode("utf-8-sig")
        except UnicodeDecodeError as exc:
            raise HTTPException(status_code=400, detail="Файли TXT бояд рамзгузории UTF-8 дошта бошад") from exc
    elif extension == ".pdf":
        if not content.startswith(b"%PDF-"):
            raise HTTPException(status_code=400, detail="Файли PDF дуруст нест")
        text = _extract_pdf_text(content)
    elif extension == ".docx":
        text = _extract_docx_text(content)
    else:
        raise HTTPException(status_code=400, detail="Танҳо файлҳои PDF, DOCX ё TXT қабул мешаванд")

    text = "\n".join(line.strip() for line in text.splitlines() if line.strip())
    if not text:
        raise HTTPException(status_code=400, detail="Дар файли интихобшуда матни хондашаванда нест")
    if len(text) > MAX_ARTICLE_TEXT_LENGTH:
        raise HTTPException(status_code=413, detail="Матни мақола набояд аз 100 000 аломат зиёд бошад")
    return text


def _extract_pdf_text(content: bytes) -> str:
    try:
        reader = PdfReader(BytesIO(content), strict=True)
        if reader.is_encrypted:
            raise HTTPException(status_code=400, detail="PDF-и рамздор қабул намешавад")
        return "\n".join(page.extract_text() or "" for page in reader.pages)
    except PdfReadError as exc:
        raise HTTPException(status_code=400, detail="Файли PDF хонда нашуд") from exc


def _extract_docx_text(content: bytes) -> str:
    try:
        with ZipFile(BytesIO(content)) as archive:
            document = archive.getinfo(DOCX_DOCUMENT_PATH)
            if document.file_size > MAX_ARTICLE_FILE_SIZE:
                raise HTTPException(status_code=413, detail="Матни файли DOCX аз ҳад калон аст")
            root = ElementTree.fromstring(archive.read(DOCX_DOCUMENT_PATH))
    except (BadZipFile, KeyError, ElementTree.ParseError) as exc:
        raise HTTPException(status_code=400, detail="Файли DOCX хонда нашуд") from exc

    paragraphs = []
    for paragraph in root.iter(f"{WORD_NAMESPACE}p"):
        value = "".join(
            node.text or ""
            for node in paragraph.iter(f"{WORD_NAMESPACE}t")
        )
        if value.strip():
            paragraphs.append(value)
    return "\n".join(paragraphs)
