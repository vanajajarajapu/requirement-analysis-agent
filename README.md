
# AI Requirement Analysis Agent

**Version: 1.9.1**

An AI-powered QA intelligence application designed to automate
business requirement analysis, identify requirement gaps,
assess risks, and improve requirement traceability.

## Key Features

- AI-powered business requirement analysis
- Local LLM integration using Ollama
- Mock provider for offline testing
- Quick and Detailed analysis modes
- Multi-document upload and text extraction
- Functional and non-functional requirement classification
- Business rule identification
- Missing requirement detection
- Ambiguity identification
- Acceptance criteria analysis
- Edge case and negative scenario identification
- Requirement Traceability Matrix (RTM)
- Requirement-driven risk identification
- Likelihood and impact-based risk scoring
- Risk severity classification
- Risk review and approval controls
- Requirement-to-risk traceability
- Source coverage and reliability checks
- Numeric consistency validation
- Source structure scoring
- Optional DeepEval quality evaluation
- Interactive analytics dashboard
- JSON and Excel report generation

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Application development |
| Streamlit | Interactive user interface |
| LangChain | LLM integration |
| Ollama | Local AI inference |
| Qwen 2.5 | Local language model |
| Pydantic | Structured output validation |
| Pandas | Data processing |
| Plotly | Dashboard visualization |
| OpenPyXL | Excel report generation |
| Tenacity | Retry handling |
| DeepEval | Optional AI quality evaluation |
| Pytest | Automated regression testing |
| Playwright | UI automation testing |
| GitHub Actions | Continuous integration |

## Application Architecture

```mermaid
flowchart TD
    A[Business Requirements] --> B[Document Extraction]
    B --> C[Requirement Analysis Agent]
    C --> D[LLM Provider]
    D --> E[Structured JSON Response]
    E --> F[Pydantic Validation]
    F --> G[Source Coverage Analysis]
    F --> H[Risk Assessment Engine]
    G --> I[Requirement Traceability Matrix]
    H --> I
    I --> J[Interactive Dashboard]
    J --> K[JSON and Excel Reports]
    F --> L[Optional DeepEval Evaluation]
```

## Risk Assessment

Risk Score = Likelihood x Impact

Both likelihood and impact use a scale of 1 to 5.

| Score | Severity |
|---|---|
| 1-5 | Low |
| 6-14 | Medium |
| 15-25 | High |

Risk scores are provisional and require human review.
Candidate risks are not confirmed software defects.

## Local Installation

### Prerequisites

- Python 3.12
- Git
- Ollama
- Visual Studio Code (optional)

### Windows PowerShell Setup

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Install Ollama separately and download the local model:

```powershell
ollama pull qwen2.5:3b
```

Configure the local .env file:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:3b
OLLAMA_TEMPERATURE=0
OLLAMA_TIMEOUT=300
```

### Run the Application

```powershell
python -m streamlit run app.py --server.address localhost --server.port 8501
```

Open http://localhost:8501 in a browser.

## Automated Testing

Run offline regression tests:

```powershell
python -m pytest offline_tests -v
```

### V1.9.1 Local Regression Results

- Total tests: 30
- Passed: 30
- Failed: 0
- Pass rate: 100%
- Execution time: 2.02 seconds

These results represent one local offline regression run
and do not establish complete AI response accuracy.

### UI Automation

```powershell
python -m playwright install chromium
```

With Streamlit running, execute:

```powershell
python -m pytest tests/test_ui.py -v
```

## Continuous Integration

GitHub Actions provides a continuous integration framework
for automated testing. Workflow compatibility with the
latest release must be verified after publishing.

## Security and Privacy

- Local AI inference through Ollama
- Environment-based configuration
- Sensitive files excluded through .gitignore
- Human review of extracted document content
- No API keys or confidential documents in source control

## Current Limitations

- AI-generated results require human validation.
- Source structure scores do not measure semantic completeness.
- Traceability mappings are candidate matches.
- Risk scores require stakeholder review.
- Local inference speed depends on hardware.
- Scanned PDF extraction is not supported.
- DeepEval using the same generation model is not independent.
- Production authentication and cloud deployment are not validated.

## Future Enhancements

- Semantic requirement traceability
- Advanced requirement quality scoring
- Intelligent risk deduplication
- Automated test case generation
- Test data generation
- Defect analysis agent
- Multi-agent QA orchestration
- Enterprise integration
- Cloud deployment

## Project Purpose

This project demonstrates the integration of artificial
intelligence, software quality engineering, risk-based
testing, requirement traceability, and automated validation
into a unified QA intelligence platform.
