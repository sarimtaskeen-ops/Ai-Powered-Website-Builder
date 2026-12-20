from agents import requirement_agent as requirement_agent_module


def test_requirement_agent_updates_state(monkeypatch):
    monkeypatch.setattr(
        requirement_agent_module,
        "run_agent",
        lambda prompt, system_prompt: "structured requirements",
    )

    state = {
        "user_requirement": "Create a portfolio website.",
        "requirements": "",
        "react_code": "",
    }

    result = requirement_agent_module.requirement_agent(state)

    assert result["requirements"] == "structured requirements"
    assert result["user_requirement"] == "Create a portfolio website."
