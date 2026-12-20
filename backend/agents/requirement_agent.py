
from llm import run_agent


def requirement_agent(state):
    user_requirement = state.get("user_requirement", "").strip()

    if not user_requirement:
        raise ValueError("user_requirement is missing or empty.")

    prompt = f"""
You are a Requirement Analysis Agent.

The user wants to build a React website.

User request:
{user_requirement}

Your job is to understand the user's request and convert it into clear,
structured website requirements.

Include:
1. Website purpose
2. Pages or sections
3. Required features
4. Content requirements
5. Design requirements
6. Responsive and mobile requirements
7. Important technical requirements

Rules:
- Do not write React code.
- Do not generate HTML, CSS, or JavaScript.
- Be specific and avoid vague requirements.
- Do not invent details that the user did not request.
- If a detail is unclear, identify it as an assumption or an open question.
- Return only the structured requirements.
"""

    system_prompt = """
You are a professional Requirement Analysis Agent for a React website
generation system.

Analyze the user's request carefully and produce clear, actionable,
well-organized website requirements.

Do not write implementation code.
Do not wrap the response in Markdown code fences.
Return only the structured requirements.
"""

    requirements = run_agent(
        prompt,
        system_prompt,
        agent_name="requirement",
    )

    if not isinstance(requirements, str) or not requirements.strip():
        raise ValueError(
            "Requirement Analysis Agent returned an empty response."
        )

    state["requirements"] = requirements.strip()

    return state
