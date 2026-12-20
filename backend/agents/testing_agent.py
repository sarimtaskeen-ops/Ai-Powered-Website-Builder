
import json
from llm import run_agent


def testing_agent(state):

    user_requirement = state.get("user_requirement", "")
    requirements = state.get("requirements", "")
    react_files = state.get("react_files", {})

    if not user_requirement.strip():
        raise ValueError("Testing Agent received empty user requirements.")

    if not isinstance(react_files, dict) or not react_files:
        raise ValueError("Testing Agent received no generated website files.")

    prompt = f"""
You are a Requirement-Based React Website Testing Agent.

ORIGINAL USER REQUEST:
{user_requirement}

STRUCTURED REQUIREMENTS:
{requirements}

GENERATED WEBSITE FILES:
{json.dumps(react_files, ensure_ascii=False, indent=2)}

YOUR TASK:
1. Check whether requested pages and sections exist.
2. Check requested features and functionality in the code.
3. Check design requirements where code evidence exists.
4. Check navigation, buttons and forms where relevant.
5. Identify missing or incomplete requirements.
6. Do not assume a feature works just because its button exists.
7. Do not claim that you executed the website or opened a browser.

For every requirement use:
PASS - Clear evidence it is implemented.
FAIL - It is missing or clearly incomplete.
UNCERTAIN - Cannot be confirmed from the code.

OUTPUT FORMAT:

OVERALL: PASS or NEEDS_WORK

REQUIREMENT CHECKS:
1. Requirement:
   Status:
   Evidence:

2. Requirement:
   Status:
   Evidence:

MISSING OR INCOMPLETE REQUIREMENTS:
- List missing items.

FINAL SUMMARY:
Write a short summary.
"""

    system_prompt = """
You are a professional React website testing agent.

Compare the original user request, structured requirements,
and generated React files.

Be strict, accurate and honest.
Do not generate replacement code.
Do not claim browser or build tests were executed.
Return the report in the requested format.
"""

    report = run_agent(
        prompt,
        system_prompt,
        agent_name="testing",
    )

    if not isinstance(report, str) or not report.strip():
        raise ValueError("Testing Agent returned an empty report.")

    state["testing_report"] = report.strip()

    return state
