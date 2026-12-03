
from agents.requirement_agent import RequirementAnalysisAgent


def main():

    print("=" * 70)
    print("AI REQUIREMENT ANALYSIS AGENT")
    print("Development Mode - Simulated LLM Response")
    print("=" * 70)

    print("\nEnter your business requirement:")

    requirement = input("\nRequirement: ")

    try:

        agent = RequirementAnalysisAgent()

        analysis = agent.analyze(requirement)

        print("\n" + "=" * 70)
        print("SAMPLE REQUIREMENT ANALYSIS REPORT")
        print("=" * 70)

        print(analysis.model_dump_json(indent=4))

        report_path = agent.save_report(analysis)

        print("\nCoverage checks passed." if agent.metrics.get("analysis_complete") else "\nAnalysis incomplete; review coverage warnings.")

        print(f"\nReport saved to: {report_path}")

        print("\nNote: This report contains simulated analysis.")

    except Exception as error:

        print(f"\nExecution failed: {error}")


if __name__ == "__main__":

    main()
