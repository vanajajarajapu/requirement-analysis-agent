import json
import pytest
from openpyxl import load_workbook
from playwright.sync_api import expect
from schemas.requirement_schema import RequirementAnalysis

pytestmark = pytest.mark.ui
URL = 'http://localhost:8501'

@pytest.fixture
def app_page(page):
    page.goto(URL)
    expect(page.get_by_role('heading', name='AI Requirement Analysis Agent', exact=True)).to_be_visible(timeout=30000)
    return page


def analyze(page):
    page.get_by_role('button', name='Analyze Requirement', exact=True).click()
    expect(page.get_by_role('heading', name='Requirement Analysis Dashboard')).to_be_visible(timeout=30000)


def test_launch(app_page):
    expect(app_page.get_by_text('Development mode: The provider returns fixed sample data, not live AI analysis.')).to_be_visible()


def test_valid_analysis(app_page):
    analyze(app_page)
    expect(app_page.get_by_text('60/100', exact=True)).to_be_visible()
    expect(app_page.get_by_role('tab', name='Raw JSON')).to_be_visible()


@pytest.mark.parametrize('value,message', [('', 'Requirement cannot be empty.'), ('Login', 'Requirement must contain at least 10 characters.')])
def test_invalid_input(app_page, value, message):
    box = app_page.get_by_role('textbox', name='Enter a business requirement or user story')
    box.fill(value)
    box.press('Tab')
    app_page.get_by_role('button', name='Analyze Requirement', exact=True).click()
    expect(app_page.get_by_text(message, exact=True)).to_be_visible()


def test_clear(app_page):
    analyze(app_page)
    app_page.get_by_role('button', name='Clear', exact=True).click()
    expect(app_page.get_by_role('textbox', name='Enter a business requirement or user story')).to_have_value('')
    expect(app_page.get_by_role('heading', name='Requirement Analysis Dashboard')).to_have_count(0)


def test_json_download(app_page):
    analyze(app_page)
    with app_page.expect_download() as event:
        app_page.get_by_role('button', name='Download JSON Report').click()
    data = json.loads(event.value.path().read_text(encoding='utf-8'))
    assert data['metadata']['simulated'] is True
    assert RequirementAnalysis.model_validate(data['analysis']).requirement_quality_score == 60
    expect(app_page.get_by_role('heading', name='Requirement Analysis Dashboard')).to_be_visible()


def test_excel_download(app_page):
    analyze(app_page)
    with app_page.expect_download() as event:
        app_page.get_by_role('button', name='Download Excel Report').click()
    with event.value.path().open('rb') as stream:
        workbook = load_workbook(stream)
        try:
            assert len(workbook.sheetnames) == 14
            assert {'Summary', 'Risks', 'Acceptance Criteria'} <= set(workbook.sheetnames)
            assert workbook['Risks'].max_row == 4
        finally:
            workbook.close()
