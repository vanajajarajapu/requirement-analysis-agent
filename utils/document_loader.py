"""Bounded local document extraction; never executes macros or formulas."""
from pathlib import PurePath
from io import BytesIO
from zipfile import ZipFile

MAX_FILE_BYTES = 10 * 1024 * 1024
MAX_FILES = 5
MAX_TEXT = 100_000


def extract_document(name, data):
    if not data or len(data) > MAX_FILE_BYTES:
        raise ValueError('File is empty or exceeds 10 MiB.')
    suffix = PurePath(name).suffix.lower()
    if suffix not in {'.txt', '.pdf', '.docx', '.xlsx'}:
        raise ValueError('Unsupported file format.')
    if suffix in {'.docx', '.xlsx'}:
        with ZipFile(BytesIO(data)) as archive:
            if sum(i.file_size for i in archive.infolist()) > 50 * 1024 * 1024:
                raise ValueError('Expanded document exceeds 50 MiB.')
    sections = []
    total = 0
    def add(location, text):
        nonlocal total
        if text.strip():
            sections.append({'filename': name, 'location': location, 'text': text.strip()})
            total += len(text.strip())
        if total > MAX_TEXT:
            raise ValueError('Extracted text exceeds 100,000 characters; split the document.')
    if suffix == '.txt':
        add('Text', data.decode('utf-8-sig'))
    elif suffix == '.pdf':
        from pypdf import PdfReader
        reader = PdfReader(BytesIO(data))
        if reader.is_encrypted:
            raise ValueError('Encrypted PDFs are not supported.')
        if len(reader.pages) > 100:
            raise ValueError('PDF exceeds 100 pages.')
        for i, page in enumerate(reader.pages, 1):
            add(f'Page {i}', page.extract_text() or '')
    elif suffix == '.docx':
        from docx import Document
        doc = Document(BytesIO(data))
        from docx.oxml.ns import qn
        from docx.text.paragraph import Paragraph
        from docx.table import Table
        for i, element in enumerate(doc.element.body, 1):
            if element.tag == qn('w:p'):
                add(f'Block {i}', Paragraph(element, doc).text)
            elif element.tag == qn('w:tbl'):
                add(f'Table block {i}', '\n'.join(' | '.join(c.text for c in row.cells) for row in Table(element, doc).rows))
    else:
        from openpyxl import load_workbook
        book = load_workbook(BytesIO(data), read_only=True, data_only=True, keep_links=False)
        try:
            for sheet in book:
                if (sheet.max_row or 0) > 5000 or (sheet.max_column or 0) > 100:
                    raise ValueError('Worksheet exceeds 5,000 rows or 100 columns.')
                for i, row in enumerate(sheet.iter_rows(max_row=5000, max_col=min(sheet.max_column or 100, 100), values_only=True), 1):
                    values = ' | '.join(str(v) if v is not None else '' for v in row).rstrip(' |')
                    add(f'Sheet {sheet.title}, row {i}', values)
        finally:
            book.close()
    if not sections:
        raise ValueError('No readable text found. Scanned PDFs require OCR outside this app.')
    return sections


def combine_sections(sections):
    return '\n\n'.join(s['text'] for s in sections)
