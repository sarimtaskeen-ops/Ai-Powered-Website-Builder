from orchestrator import run_workflow


def test_run_workflow_passes_requirement_agent_output_to_react_agent(monkeypatch):
    def fake_requirement_agent(state):
        state["requirements"] = "build a portfolio"
        return state

    def fake_react_agent(state):
        state["react_code"] = "<App />"
        return state

    monkeypatch.setattr("orchestrator.requirement_agent", fake_requirement_agent)
    monkeypatch.setattr("orchestrator.react_agent", fake_react_agent)

    result = run_workflow("Create a portfolio website")

    assert result == {
        "user_requirement": "Create a portfolio website",
        "requirements": "build a portfolio",
        "react_code": "<App />",
    }