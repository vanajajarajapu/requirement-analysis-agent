import io
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from agents.requirement_agent import RequirementAnalysisAgent
from config import LLM_PROVIDER
from utils.exceptions import (
    InputValidationError, ConfigurationError, ProviderTimeoutError,
    ProviderError, ResponseValidationError, ReportGenerationError,
)
from utils.logger import get_logger

st.set_page_config(page_title="AI Requirement Analysis Agent", page_icon="📋", layout="wide")
logger = get_logger(__name__)

for key, default in {"analysis": None, "report_path": None, "analyzed_requirement": ""}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def clear_results():
    st.session_state.analysis = None
    st.session_state.report_path = None
    st.session_state.analyzed_requirement = ""


def clear_application():
    clear_results()
    st.session_state.requirement_input = ""


def display_list(items):
    if not items:
        st.info("No items identified.")
    for index, item in enumerate(items, 1):
        st.write(f"{index}. {item}")


def display_table(items):
    if not items:
        st.info("No items identified.")
        return
    st.dataframe(pd.DataFrame([item.model_dump() for item in items]), hide_index=True, use_container_width=True)


def get_quality_status(score):
    if score >= 90:
        return "Excellent"
    if score >= 75:
        return "Good"
    if score >= 50:
        return "Needs Improvement"
    return "Incomplete"


def create_quality_chart(score):
    fig = go.Figure(go.Indicator(mode="gauge+number", value=score,
        number={"suffix": "/100"}, title={"text": "Requirement Quality Score"},
        gauge={"axis": {"range": [0, 100]}, "bar": {"color": "#2563eb"},
        "steps": [{"range": [0, 50], "color": "#fecaca"},
                  {"range": [50, 75], "color": "#fde68a"},
                  {"range": [75, 90], "color": "#bbf7d0"},
                  {"range": [90, 100], "color": "#86efac"}]}))
    fig.update_layout(height=300, margin=dict(l=30, r=30, t=60, b=20))
    return fig


def create_risk_chart(risks):
    counts = {"High": 0, "Medium": 0, "Low": 0}
    for risk in risks:
        counts[risk.severity] += 1
    fig = px.bar(pd.DataFrame({"Severity": list(counts), "Count": list(counts.values())}),
        x="Severity", y="Count", color="Severity", text="Count",
        color_discrete_map={"High": "#dc2626", "Medium": "#f59e0b", "Low": "#16a34a"},
        title="Risk Severity Distribution")
    fig.update_layout(showlegend=False, height=350)
    fig.update_yaxes(dtick=1)
    return fig


def excel_safe(value):
    # Prevent untrusted text from becoming spreadsheet formulas.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def create_excel_report(analysis):
    output = io.BytesIO()
    data = analysis.model_dump(mode="json")
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        summary = pd.DataFrame([{"Provider": LLM_PROVIDER, "Simulated": LLM_PROVIDER == "mock",
            "Requirement": st.session_state.analyzed_requirement,
            "Summary": data["requirement_summary"], "Quality Score": data["requirement_quality_score"],
            "Recommendation": data["overall_recommendation"]}])
        summary.apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name="Summary", index=False)
        for key, value in data.items():
            if isinstance(value, list):
                frame = pd.DataFrame(value) if value and isinstance(value[0], dict) else pd.DataFrame({"Description": value})
                frame.apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name=key.replace("_", " ").title()[:31], index=False)
    return output.getvalue()


with st.sidebar:
    st.title("QA Intelligence")
    st.markdown("### Agent Configuration")
    st.write(f"**Provider:** {LLM_PROVIDER}")
    st.write("**Agent:** Requirement Analysis")
    st.write("**Version:** 1.1")
    if LLM_PROVIDER == "mock":
        st.warning("Mock development mode")
    st.divider()
    st.markdown("### Technology Stack")
    for technology in ["Python", "LangChain", "Pydantic", "Streamlit", "Plotly", "Pandas", "Tenacity"]:
        st.write(technology)
    st.divider()
    st.markdown("### Agent Capabilities")
    for capability in ["Requirement Analysis", "Gap Identification", "Risk Assessment", "Acceptance Criteria", "Requirement Scoring", "JSON and Excel Reports"]:
        st.write("✓ " + capability)

st.title("AI Requirement Analysis Agent")
st.caption("QA Requirement Analysis and Risk Assessment")
if LLM_PROVIDER == "mock":
    st.warning("Development mode: The provider returns fixed sample data, not live AI analysis.")
st.divider()
st.subheader("Business Requirement")
sample_requirement = ("As a telecom customer, I want to add a mobile device to my shopping cart "
                      "and apply a promotional code so that I can purchase the device at a discounted price.")
requirement = st.text_area("Enter a business requirement or user story", value=sample_requirement,
    height=180, key="requirement_input", on_change=clear_results)
col1, col2 = st.columns([3, 1])
with col1:
    analyze_button = st.button("Analyze Requirement", type="primary", use_container_width=True)
with col2:
    st.button("Clear", on_click=clear_application, use_container_width=True)

if analyze_button:
    clear_results()
    try:
        with st.spinner("Executing requirement analysis workflow..."):
            agent = RequirementAnalysisAgent()
            analysis = agent.analyze(requirement)
            st.session_state.analysis = analysis
            st.session_state.analyzed_requirement = requirement
            st.session_state.report_path = str(agent.save_report(analysis))
        st.success("Analysis workflow completed successfully!")
    except InputValidationError as error:
        st.warning(str(error))
    except ConfigurationError:
        st.error("Application configuration is invalid. Please check the configuration settings.")
    except ProviderTimeoutError:
        st.error("The analysis provider timed out. Please try again later.")
    except ProviderError:
        st.error("The analysis provider is currently unavailable.")
    except ResponseValidationError:
        st.error("The provider returned an invalid response. Please try again.")
    except ReportGenerationError:
        st.error("Analysis completed, but the local report could not be saved. You can still download the results below.")
    except Exception:
        logger.error("Unexpected application error")
        st.error("An unexpected error occurred. Please check the application logs.")

analysis = st.session_state.analysis
if analysis is not None:
    st.divider()
    st.header("Requirement Analysis Dashboard")
    st.subheader("Executive Summary")
    st.write(analysis.requirement_summary)
    metrics = [("Quality Score", f"{analysis.requirement_quality_score}/100"),
        ("Functional Requirements", len(analysis.functional_requirements)),
        ("Missing Requirements", len(analysis.missing_requirements)), ("Identified Risks", len(analysis.risks)),
        ("Ambiguities", len(analysis.ambiguities)), ("Acceptance Criteria", len(analysis.acceptance_criteria)),
        ("Edge Cases", len(analysis.edge_cases)), ("Clarification Questions", len(analysis.clarification_questions))]
    for start in (0, 4):
        for col, (label, value) in zip(st.columns(4), metrics[start:start+4]):
            col.metric(label, value)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(create_quality_chart(analysis.requirement_quality_score), use_container_width=True)
        st.write("**Quality Status:** " + get_quality_status(analysis.requirement_quality_score))
    with c2:
        st.plotly_chart(create_risk_chart(analysis.risks), use_container_width=True)
    st.divider()
    tabs = st.tabs(["Requirements", "Gaps & Ambiguities", "Acceptance Criteria", "Risk Analysis", "Test Scenarios", "Clarifications", "Raw JSON"])
    with tabs[0]:
        for title, items, renderer in [("Functional Requirements", analysis.functional_requirements, display_table),
            ("Non-Functional Requirements", analysis.non_functional_requirements, display_table),
            ("Business Rules", analysis.business_rules, display_list), ("Assumptions", analysis.assumptions, display_list),
            ("Dependencies", analysis.dependencies, display_list)]:
            st.subheader(title)
            renderer(items)
    with tabs[1]:
        st.subheader("Missing Requirements")
        display_list(analysis.missing_requirements)
        st.subheader("Requirement Ambiguities")
        display_table(analysis.ambiguities)
        st.subheader("Testability Issues")
        display_list(analysis.testability_issues)
    with tabs[2]:
        st.subheader("Given-When-Then Acceptance Criteria")
        for criterion in analysis.acceptance_criteria:
            with st.expander(criterion.criterion_id, expanded=True):
                st.write("**Given:**", criterion.given)
                st.write("**When:**", criterion.when)
                st.write("**Then:**", criterion.then)
        if not analysis.acceptance_criteria:
            st.info("No acceptance criteria identified.")
    with tabs[3]:
        st.subheader("Risk Assessment")
        display_table(analysis.risks)
        for risk in analysis.risks:
            with st.expander(risk.description):
                st.write("**Severity:**", risk.severity)
                st.write("**Mitigation:**", risk.mitigation)
    with tabs[4]:
        st.subheader("Edge Cases")
        display_list(analysis.edge_cases)
        st.subheader("Negative Scenarios")
        display_list(analysis.negative_scenarios)
    with tabs[5]:
        st.subheader("Questions for Business Analysts")
        display_list(analysis.clarification_questions)
        st.subheader("Overall Recommendation")
        st.info(analysis.overall_recommendation)
    with tabs[6]:
        st.subheader("Structured Agent Response")
        st.json(analysis.model_dump(mode="json"))
    st.divider()
    st.header("Download Reports")
    report_data = {"metadata": {"provider": LLM_PROVIDER, "simulated": LLM_PROVIDER == "mock",
        "requirement": st.session_state.analyzed_requirement}, "analysis": analysis.model_dump(mode="json")}
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Download JSON Report", data=json.dumps(report_data, indent=4, ensure_ascii=False),
            file_name="requirement_analysis.json", mime="application/json", use_container_width=True)
    with c2:
        try:
            st.download_button("Download Excel Report", data=create_excel_report(analysis),
                file_name="requirement_analysis.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True)
        except Exception:
            logger.error("Excel report generation failed")
            st.error("Unable to generate Excel report. JSON download is still available.")
    if st.session_state.report_path:
        st.caption(f"Local report: {st.session_state.report_path}")

st.divider()
st.caption("QA Intelligence Platform | Requirement Analysis Agent | Version 1.1")
