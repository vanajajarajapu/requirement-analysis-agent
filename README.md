Requirement Analysis Agent
A Python QA engineering prototype for structured requirement analysis, risk assessment and reporting. Mock mode returns fixed sample data, not live AI analysis. Use fictional requirements only.
Architecture
Streamlit UI → agent → LangChain prompt → mock provider → Pydantic validation → JSON/Excel reports.
Local setup (Windows PowerShell)
```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m playwright install chromium
python -m streamlit run app.py --server.address localhost
```
Open http://localhost:8501. The CLI is available with `python main.py`.
Testing
```powershell
python -m pytest -m 'not ui' -v
python -m pytest -m 'not ui' --cov=agents --cov=providers --cov=prompts --cov=schemas --cov=utils --cov-report=term-missing --cov-report=html --cov-fail-under=80
```
With Streamlit running, execute `python -m pytest tests/test_ui.py -v` in a second terminal.
Continuous integration
The GitHub Actions workflow runs backend tests, an initial 80% backend coverage gate and Chromium UI tests. Reports are uploaded as workflow artifacts. This is continuous integration, not automated deployment.
Limitations
Mock results do not vary with input. Live model accuracy, network timeouts and production authentication are not implemented. Dependency versions are not fully locked. Do not commit secrets, personal data, proprietary requirements, generated reports or logs.