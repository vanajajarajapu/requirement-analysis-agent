import io
import os
import json

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from utils.scoring import source_score
from utils.rtm import build_rtm
from utils.risk_assessment import build_risks, apply_review
from utils.document_loader import extract_document, combine_sections, MAX_FILES
from utils.validators import MAX_REQUIREMENT_LENGTH
from utils.live_progress import run_with_progress

from agents.requirement_agent import RequirementAnalysisAgent
from config import LLM_PROVIDER, ANALYSIS_MODES
from utils.exceptions import (
    InputValidationError, ConfigurationError, ProviderTimeoutError,
    ProviderError, ResponseValidationError, ReportGenerationError,
)
from utils.logger import get_logger

st.set_page_config(page_title="AI Requirement Analysis Agent", page_icon="📋", layout="wide")
logger = get_logger(__name__)

for key, default in {"analysis": None, "report_path": None, "analyzed_requirement": "", "performance": {}}.items():
    if key not in st.session_state:
        st.session_state[key] = default


def clear_results():
    st.session_state.performance = {}
    st.session_state.analysis = None
    st.session_state.report_path = None
    st.session_state.analyzed_requirement = ""
    st.session_state.analyzed_documents = []
    st.session_state.pop("evaluation_result", None)
    st.session_state.pop("rtm_review", None)
    st.session_state.pop("risk_review", None)
    st.session_state.pop("analyzed_sections", None)


def clear_application():
    clear_results()
    st.session_state.requirement_input = ""
    st.session_state.document_origin = []
    st.session_state.document_text = ""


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
        number={"suffix": "/100"}, title={"text": "Source Structure Signals"},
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
        severity = str(risk["severity"] if isinstance(risk, dict) else risk.severity).strip().title()
        if severity not in counts: severity = "Unknown"
        counts[severity] = counts.get(severity, 0) + 1
    fig = go.Figure(go.Bar(x=list(counts), y=list(counts.values()), text=list(counts.values()), marker_color=[{"High":"#dc2626","Medium":"#f59e0b","Low":"#16a34a"}.get(k,"#64748b") for k in counts]))
    fig.update_layout(title="Risk Severity Distribution", xaxis_title="Severity", yaxis_title="Count")
    fig.update_layout(showlegend=False, height=350)
    fig.update_yaxes(dtick=1, rangemode="tozero")
    fig.update_xaxes(type="category", categoryorder="array", categoryarray=list(counts))
    return fig


def excel_safe(value):
    # Prevent untrusted text from becoming spreadsheet formulas.
    if isinstance(value, str) and value.lstrip().startswith(("=", "+", "-", "@")):
        return "'" + value
    return value


def create_excel_report(analysis, risk_rows=()):
    output = io.BytesIO()
    data = analysis.model_dump(mode="json")
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        pd.DataFrame(risk_rows).apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name="Risk Register", index=False)
        summary = pd.DataFrame([{"Provider": st.session_state.performance.get("provider", LLM_PROVIDER), "Simulated": st.session_state.performance.get("provider", LLM_PROVIDER) == "mock",
            "Requirement": st.session_state.analyzed_requirement,
            "Summary": data["requirement_summary"], "Model Quality Estimate": data["requirement_quality_score"], "Source Structure Score": source_score(st.session_state.analyzed_requirement)["score"],
            "Recommendation": data["overall_recommendation"]}])
        summary.apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name="Summary", index=False)
        if st.session_state.get("analyzed_documents"):
            pd.DataFrame(st.session_state.analyzed_documents).apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name="Document Origins", index=False)
        for key, value in data.items():
            if isinstance(value, list):
                frame = pd.DataFrame(value) if value and isinstance(value[0], dict) else pd.DataFrame({"Description": value})
                frame.apply(lambda col: col.map(excel_safe)).to_excel(writer, sheet_name=key.replace("_", " ").title()[:31], index=False)
    return output.getvalue()


with st.sidebar:
    st.title("QA Intelligence")
    st.markdown("### Agent Configuration")
    choices = ["mock", "ollama"] if LLM_PROVIDER == "ollama" else ["mock"]
    provider = st.selectbox("LLM Provider", choices, index=choices.index(LLM_PROVIDER) if LLM_PROVIDER in choices else 0)
    model_name = None
    if provider == "ollama":
        model_name = st.text_input("Installed Ollama model", value=os.getenv("OLLAMA_MODEL", "qwen2.5:3b")).strip()
    st.write(f"**Provider:** {provider}")
    st.write("**Agent:** Requirement Analysis")
    st.write("**Version:** 1.9.1")
    mode = "quick"
    if provider == "ollama":
        mode = st.radio("Analysis mode", ["quick", "detailed"], format_func=str.title)
        context, output = ANALYSIS_MODES[mode]
        st.caption(f"Context: {context} | Output limit: {output} tokens")
        st.info("Local AI mode: review generated results for accuracy.")
    if provider == "mock":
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
if provider == "mock":
    st.warning("Development mode: The provider returns fixed sample data, not live AI analysis.")
st.divider()
st.subheader("Business Requirement")
sample_requirement = ("As a telecom customer, I want to add a mobile device to my shopping cart "
                      "and apply a promotional code so that I can purchase the device at a discounted price.")
with st.expander("Upload requirement documents", expanded=False):
    st.caption("Local extraction only. Select up to five files, 10 MiB each. Scanned PDFs and uncached Excel formulas are not supported. Review extracted text before analysis; document text is untrusted input.")
    uploads = st.file_uploader("Select documents", type=["pdf", "docx", "xlsx", "txt"], accept_multiple_files=True)
    if st.button("Extract document text"):
        st.session_state.extracted_sections = []
        if len(uploads) > MAX_FILES:
            st.error("Select no more than five documents.")
        elif not uploads:
            st.warning("Select at least one document.")
        else:
            for upload in uploads:
                try:
                    st.session_state.extracted_sections.extend(extract_document(upload.name, upload.getvalue()))
                except Exception as exc:
                    st.error(f"{upload.name}: {exc}")
    sections = st.session_state.get("extracted_sections", [])
    if sections:
        st.dataframe(sections, use_container_width=True)
        def use_documents():
            text = combine_sections(st.session_state.extracted_sections)
            st.session_state.requirement_input = text
            st.session_state.document_text = text
            st.session_state.document_sections = list(st.session_state.extracted_sections)
            st.session_state.document_origin = [{"filename": x["filename"], "location": x["location"]} for x in st.session_state.extracted_sections]
            clear_results()
        st.caption(f"Extracted characters: {len(combine_sections(sections)):,}. Use the button below, then edit the requirement field to select a manageable excerpt.")
        st.button("Use extracted text in requirement", on_click=use_documents)
        st.button("Clear document preview", on_click=lambda: st.session_state.update(extracted_sections=[]))
requirement = st.text_area("Enter a business requirement or user story", value=sample_requirement,
    height=180, key="requirement_input", on_change=clear_results)
if len(requirement) > MAX_REQUIREMENT_LENGTH:
    st.error(f"Input exceeds {MAX_REQUIREMENT_LENGTH:,} characters. Shorten it before analysis. For local models, much shorter excerpts are recommended because the context window includes prompts and output.")
col1, col2 = st.columns([3, 1])
with col1:
    analyze_button = st.button("Analyze Requirement", type="primary", use_container_width=True, disabled=not requirement.strip() or len(requirement) > MAX_REQUIREMENT_LENGTH)
with col2:
    st.button("Clear", on_click=clear_application, use_container_width=True)

if analyze_button:
    clear_results()
    try:
        def work(progress):
            progress(1, 5, "Preparing provider")
            agent = RequirementAnalysisAgent(mode=mode, provider_name=provider, model_name=model_name)
            progress(2, 5, "Generating AI response")
            def stage(done, total, label):
                progress(2 + 2 * done / max(total, 1), 5, label)
            analysis = agent.analyze(requirement, progress=stage)
            progress(4, 5, "Saving report")
            return analysis, agent.metrics, str(agent.save_report(analysis))
        analysis, metrics, path = run_with_progress(st, work, "Preparing analysis")
        st.session_state.performance = metrics
        st.session_state.analysis = analysis
        st.session_state.analyzed_requirement = requirement
        st.session_state.analyzed_documents = st.session_state.get("document_origin", []) if requirement == st.session_state.get("document_text") else []
        st.session_state.analyzed_sections = st.session_state.get("document_sections", []) if requirement == st.session_state.get("document_text") else []
        st.session_state.report_path = path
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
    if st.session_state.get("analyzed_documents"):
        with st.expander("Analyzed document origins"):
            st.dataframe(st.session_state.analyzed_documents, use_container_width=True)
    st.subheader("Execution metrics")
    performance = st.session_state.performance
    st.caption(f"Completed provider: {performance.get('provider', 'unknown')} | Model: {performance.get('model') or 'N/A'}")
    st.caption(f"Completed mode: {performance.get('mode', 'unknown')}")
    cols = st.columns(3)
    for i, (label, key) in enumerate([
        ("Duration (s)", "elapsed_seconds"), ("Input tokens", "input_tokens"),
        ("Output tokens", "output_tokens"), ("Tokens/sec", "tokens_per_second"),
        ("Model load (s)", "load_seconds"), ("Retries", "retry_count")]):
        value = performance.get(key)
        cols[i % 3].metric(label, f"{value:.2f}" if isinstance(value, float) else value if value is not None else "N/A")
    st.caption("JSON validation: passed")
    warnings = list(dict.fromkeys(performance.get("quality_warnings", [])))
    if warnings:
        with st.expander(f"Validation review — {len(warnings)} candidate warnings"):
            for category in ("Possible source coverage gap", "Possible acceptance criteria gap", "Other"):
                group = [w for w in warnings if (w.startswith(category) if category != "Other" else not w.startswith(("Possible source coverage gap", "Possible acceptance criteria gap")))]
                if group:
                    st.write(f"**{category} ({len(group)})**")
                    for warning in group: st.write(warning)
    st.caption("Coverage warnings are heuristic; review accuracy and grounding manually.")
    st.subheader("Response reliability checks")
    reliability = performance.get("reliability", {})
    st.caption(reliability.get("method", "No reliability data available."))
    if reliability.get("evidence"):
        st.dataframe(reliability["evidence"], use_container_width=True)
    if not reliability.get("warnings"):
        st.caption("No numeric flags detected; manual semantic review is still required.")
    st.subheader("Source coverage and classification review")
    accuracy = performance.get("accuracy", {})
    st.caption(accuracy.get("method", "Review unavailable."))
    if accuracy.get("source_coverage"):
        st.dataframe(accuracy["source_coverage"], use_container_width=True)
    if accuracy.get("source_count"):
        st.write(f"Candidate requirement coverage: {accuracy['requirement_matches']}/{accuracy['source_count']} | Candidate AC coverage: {accuracy['acceptance_matches']}/{accuracy['source_count']}")
    if accuracy.get("excluded_source"):
        with st.expander("Excluded source lines — review filtering"):
            st.dataframe(accuracy["excluded_source"], use_container_width=True)
    st.subheader("Requirement Traceability Matrix (RTM)")
    rtm, flags = build_rtm(st.session_state.analyzed_requirement, analysis, st.session_state.get("analyzed_sections", []))
    risk_rows = build_risks(rtm, analysis.risks)
    st.subheader("Requirement-driven risk register")
    st.caption("Candidate risks, not confirmed defects. Default likelihood 3/5 is an uncalibrated placeholder. Impact is provisional. High: 15–25; Medium: 6–14; Low: 1–5. Review and edit scores; rejected risks are excluded from totals.")
    if risk_rows:
        edited_risks = st.data_editor(pd.DataFrame(risk_rows), key="risk_review", hide_index=True,
            disabled=[k for k in risk_rows[0] if k not in ("likelihood", "impact", "review")],
            column_config={"likelihood":st.column_config.NumberColumn(min_value=1,max_value=5,step=1,required=True), "impact":st.column_config.NumberColumn(min_value=1,max_value=5,step=1,required=True), "review":st.column_config.SelectboxColumn(options=["Pending","Approved","Rejected"],required=True), "score":None,"severity":None})
        risk_rows = apply_review(edited_risks.to_dict("records"))
    active_risks = [r for r in risk_rows if r["review"] != "Rejected"]
    linked = {x for r in active_risks for x in r["links"].split(", ") if x}
    for row in rtm:
        row["candidate_risks"] = ", ".join(r["risk_id"] for r in active_risks if row["row_id"] in r["links"].split(", "))
    c = st.columns(3)
    c[0].metric("Candidate risks",len(active_risks))
    c[1].metric("Source units with candidate risks",f"{len(linked)}/{len(rtm)}")
    c[2].metric("Approved risks",sum(r["review"]=="Approved" for r in active_risks))
    st.dataframe(pd.DataFrame(risk_rows),hide_index=True)
    if risk_rows:
        risk_buffer=io.BytesIO()
        pd.DataFrame(risk_rows).apply(lambda col: col.map(excel_safe)).to_excel(risk_buffer,index=False,engine="openpyxl")
        st.download_button("Download Risk Register Excel",risk_buffer.getvalue(),"risk_register.xlsx")
    count = sum(bool(r["source_ac"]) for r in rtm)
    c = st.columns(3)
    c[0].metric("Source units", len(rtm))
    c[1].metric("Candidate source AC coverage", f"{100*count/len(rtm):.1f}%" if rtm else "N/A")
    c[2].metric("Potential source AC gaps", len(rtm)-count)
    st.caption("Lexical candidates only. Generated criteria are separate and do not count as source coverage. Suggested criteria require refinement. Review decisions are session-only.")
    for flag in flags: st.warning(flag)
    if rtm:
        edited = st.data_editor(pd.DataFrame(rtm), key="rtm_review", hide_index=True, disabled=[k for k in rtm[0] if k != "review"], column_config={"review":st.column_config.SelectboxColumn("Human review", options=["Pending","Approved","Rejected"])})
        rtm = edited.to_dict("records")
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            pd.DataFrame([{k:excel_safe(v) for k,v in row.items()} for row in rtm]).to_excel(writer, sheet_name="RTM", index=False)
        st.download_button("Download RTM Excel", buffer.getvalue(), "requirement_traceability.xlsx", "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")
    st.subheader("Executive Summary")
    st.write(analysis.requirement_summary)
    rubric = source_score(st.session_state.analyzed_requirement)
    metrics = [("Source structure score", f"{rubric['score']}/100"),
        ("Functional Requirements", len(analysis.functional_requirements)),
        ("Missing Requirements", len(analysis.missing_requirements)), ("Candidate Risks", len(active_risks)),
        ("Ambiguities", len(analysis.ambiguities)), ("Acceptance Criteria", len(analysis.acceptance_criteria)),
        ("Edge Cases", len(analysis.edge_cases)), ("Clarification Questions", len(analysis.clarification_questions))]
    for start in (0, 4):
        for col, (label, value) in zip(st.columns(4), metrics[start:start+4]):
            col.metric(label, value)
    c1, c2 = st.columns(2)
    with c1:
        st.plotly_chart(create_quality_chart(rubric["score"]), use_container_width=True)
        st.caption("Structure signals only; semantic completeness is not scored.")
    with c2:
        st.plotly_chart(create_risk_chart(active_risks), use_container_width=True)
    st.caption(rubric["method"])
    st.caption(f"Original model estimate: {analysis.requirement_quality_score}/100 (not the source rubric score)")
    with st.expander("Source scoring breakdown"):
        st.dataframe(rubric["breakdown"], use_container_width=True)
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
        st.subheader("Reviewed candidate risk assessment")
        st.dataframe(pd.DataFrame(risk_rows),hide_index=True)
        st.subheader("Original model risks (unmodified)")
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
    st.divider()
    st.header("AI Quality Evaluation")
    st.caption("Local checks are heuristic. Optional DeepEval judging can take several minutes and is not independent when using the same model.")
    from evaluations.evaluation_engine import evaluate
    source = st.session_state.analyzed_requirement
    payload = analysis.model_dump(mode="json")
    st.json(evaluate(source, payload)["checks"])
    judge_model = st.text_input("Local judge model", value="qwen2.5:3b")
    if st.button("Run DeepEval evaluation", disabled=performance.get("provider") != "ollama"):
        try:
            result = run_with_progress(st, lambda progress: evaluate(source, payload, judge_model, progress=progress), "Preparing local judge")
            st.session_state["evaluation_result"] = (source, payload, result)
        except Exception as exc:
            st.error(f"Evaluation unavailable: {exc}")
    saved = st.session_state.get("evaluation_result")
    if saved and saved[:2] == (source, payload):
        for metric in saved[2]["metrics"]:
            score = metric.get("score")
            st.metric(metric["name"], f"{score:.0%}" if score is not None else "Unavailable")
            st.caption(metric.get("reason", metric.get("error", "")))
        st.json(saved[2])
        st.download_button("Download AI Evaluation JSON", json.dumps(saved[2], indent=2), file_name="ai_evaluation.json", mime="application/json")
    st.header("Download Reports")
    report_data = {"metadata": {"provider": performance.get("provider", LLM_PROVIDER), "simulated": performance.get("provider", LLM_PROVIDER) == "mock", "model": performance.get("model"),
        "requirement": st.session_state.analyzed_requirement, "document_origins": st.session_state.get("analyzed_documents", [])}, "analysis": analysis.model_dump(mode="json"), "source_quality_rubric": rubric, "rtm": rtm, "rtm_flags": flags, "risk_register": risk_rows}
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Download JSON Report", data=json.dumps(report_data, indent=4, ensure_ascii=False),
            file_name="requirement_analysis.json", mime="application/json", use_container_width=True)
    with c2:
        try:
            st.download_button("Download Excel Report", data=create_excel_report(analysis, risk_rows),
                file_name="requirement_analysis.xlsx", mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                use_container_width=True)
        except Exception:
            logger.error("Excel report generation failed")
            st.error("Unable to generate Excel report. JSON download is still available.")
    if st.session_state.report_path:
        st.caption(f"Local report: {st.session_state.report_path}")

st.divider()
st.caption("QA Intelligence Platform | Requirement Analysis Agent | Version 1.9.1")
