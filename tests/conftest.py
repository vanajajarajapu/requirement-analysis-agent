import pytest
from agents.requirement_agent import RequirementAnalysisAgent

@pytest.fixture
def requirement():
    return 'Customer can apply a promotional code during checkout.'

@pytest.fixture
def agent(monkeypatch, tmp_path):
    import agents.requirement_agent as module
    monkeypatch.setattr(module, 'REPORT_DIR', tmp_path)
    return RequirementAnalysisAgent()

@pytest.fixture
def analysis(agent, requirement):
    return agent.analyze(requirement)
