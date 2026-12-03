from io import BytesIO
import pytest
from utils.document_loader import extract_document, combine_sections

def test_txt():
    assert combine_sections(extract_document('a.txt', b'Customer shall log in.')) == 'Customer shall log in.'

def test_word():
    from docx import Document
    d=Document(); d.add_paragraph('Requirement A'); d.add_table(rows=1, cols=1).cell(0,0).text='Requirement B'
    b=BytesIO(); d.save(b)
    assert combine_sections(extract_document('a.docx', b.getvalue())) == 'Requirement A\n\nRequirement B'

def test_excel():
    from openpyxl import Workbook
    w=Workbook(); w.active.title='Requirements'; w.active.append(['ID','Description']); w.active.append(['R1','Login'])
    b=BytesIO(); w.save(b); rows=extract_document('a.xlsx', b.getvalue())
    assert rows[1]['location']=='Sheet Requirements, row 2' and rows[1]['text']=='R1 | Login'

def test_pdf():
    from pypdf import PdfWriter
    from pypdf.generic import DictionaryObject, NameObject, DecodedStreamObject
    w=PdfWriter(); p=w.add_blank_page(300,300)
    font=DictionaryObject({NameObject('/Type'):NameObject('/Font'),NameObject('/Subtype'):NameObject('/Type1'),NameObject('/BaseFont'):NameObject('/Helvetica')})
    p[NameObject('/Resources')]=DictionaryObject({NameObject('/Font'):DictionaryObject({NameObject('/F1'):font})})
    stream=DecodedStreamObject(); stream.set_data(b'BT /F1 12 Tf 20 200 Td (Requirement A) Tj ET'); p[NameObject('/Contents')]=w._add_object(stream)
    b=BytesIO(); w.write(b); rows=extract_document('a.pdf',b.getvalue()); assert rows[0]['location']=='Page 1' and 'Requirement A' in rows[0]['text']

@pytest.mark.parametrize('name,data',[('a.exe',b'x'),('a.txt',b''),('a.txt',b'   '),('a.txt',b'x'*(10*1024*1024+1))])
def test_invalid(name,data):
    with pytest.raises(ValueError): extract_document(name,data)
