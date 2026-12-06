"""Requirements Review Agent.

An AI agent that reviews engineering requirements the way a systems engineer
would. It combines a rule-based checker (fast, consistent) with an LLM review
(judgment, suggested rewrites) and returns a structured report.

Usage:
    python requirements_agent.py                         # reviews sample_requirements.txt
    python requirements_agent.py my_requirements.txt     # reviews your own file
    python requirements_agent.py --rules-only            # rule checks only, no API key needed
"""

import sys
from datetime import datetime

from req_checker import analyze_requirements, format_report

REVIEW_FILE = "requirements_review.md"


def run_rules_only(path: str) -> None:
    with open(path, encoding="utf-8") as f:
        print(format_report(analyze_requirements(f.read())))


def run_agent(path: str) -> None:
    # LLM libraries are imported here so --rules-only works without them.
    from dotenv import load_dotenv
    from pydantic import BaseModel
    from langchain_anthropic import ChatAnthropic
    from langchain_core.prompts import ChatPromptTemplate
    from langchain_core.output_parsers import PydanticOutputParser
    from langchain_core.tools import tool
    from langchain_classic.agents import create_tool_calling_agent, AgentExecutor

    load_dotenv()  # Loads ANTHROPIC_API_KEY from .env

    # ---------- Structured output ----------
    class RequirementFinding(BaseModel):
        id: str
        original: str
        issues: list[str]
        severity: str  # High, Medium, Low, or None
        suggested_rewrite: str

    class ReviewReport(BaseModel):
        document: str
        total_requirements: int
        requirements_with_issues: int
        findings: list[RequirementFinding]
        summary: str
        tools_used: list[str]

    parser = PydanticOutputParser(pydantic_object=ReviewReport)

    # ---------- Tools the agent can call ----------
    @tool
    def read_requirements_file(file_path: str) -> str:
        """Read a requirements document (one requirement per line) and return its text."""
        with open(file_path, encoding="utf-8") as f:
            return f.read()

    @tool
    def check_requirements(requirements_text: str) -> str:
        """Run rule-based quality checks (missing 'shall', vague terms, TBDs,
        compound and unmeasurable requirements) and return a findings report."""
        return format_report(analyze_requirements(requirements_text))

    @tool
    def save_review(review_markdown: str) -> str:
        """Save the final requirements review as a Markdown file."""
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with open(REVIEW_FILE, "w", encoding="utf-8") as f:
            f.write(f"# Requirements Review\n\nGenerated: {timestamp}\n\n{review_markdown}\n")
        return f"Review saved to {REVIEW_FILE}"

    tools = [read_requirements_file, check_requirements, save_review]

    # ---------- LLM + prompt ----------
    llm = ChatAnthropic(model="claude-haiku-5-5")

    prompt = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """
                You are a senior systems engineer reviewing requirements.
                Good requirements are necessary, unambiguous, singular, verifiable, and feasible.

                Steps:
                1. Use read_requirements_file to load the document.
                2. Use check_requirements to run the rule-based checks.
                3. Review every requirement yourself. Confirm or dismiss each rule finding,
                   and add issues the rules missed (for example, no clear verification method).
                4. For every requirement with issues, write a suggested rewrite that uses 'shall'
                   and is measurable. Never invent numbers: use placeholders like <X seconds>
                   for values a stakeholder must decide.
                5. Use save_review to save a Markdown summary table of your findings.

                Rate severity as High (cannot be verified), Medium (ambiguous or compound),
                Low (style), or None (good requirement).
                Wrap the final output in this format and provide no other text:
                {format_instructions}
                """,
            ),
            ("placeholder", "{chat_history}"),
            ("human", "{query}"),
            ("placeholder", "{agent_scratchpad}"),
        ]
    ).partial(format_instructions=parser.get_format_instructions())

    agent = create_tool_calling_agent(llm=llm, tools=tools, prompt=prompt)
    agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

    raw_response = agent_executor.invoke(
        {"query": f"Review the requirements in the file '{path}'."}
    )

    # Claude returns a list of content blocks; OpenAI returns a string.
    output = raw_response.get("output")
    if isinstance(output, list):
        output = "".join(block.get("text", "") for block in output if isinstance(block, dict))

    try:
        report = parser.parse(output)
    except Exception as e:
        print("Error parsing response:", e, "\nRaw response:", output)
        return

    print("\n" + "=" * 60)
    print(f"REQUIREMENTS REVIEW: {report.document}")
    print(f"{report.requirements_with_issues} of {report.total_requirements} requirements need work")
    print("=" * 60)
    for finding in report.findings:
        print(f"\n{finding.id} [{finding.severity}]")
        print(f"  Original: {finding.original}")
        for issue in finding.issues:
            print(f"  - {issue}")
        if finding.severity != "None":
            print(f"  Rewrite:  {finding.suggested_rewrite}")
    print(f"\nSummary: {report.summary}")
    print(f"Full review saved to {REVIEW_FILE}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "--rules-only"]
    file_path = args[0] if args else "sample_requirements.txt"
    if "--rules-only" in sys.argv:
        run_rules_only(file_path)
    else:
        run_agent(file_path)
