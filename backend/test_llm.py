from llm import call_llm


def test_call_llm_uses_agent_runtime(monkeypatch):
	captured = {}

	def fake_run_agent(prompt, system_prompt):
		captured["prompt"] = prompt
		captured["system_prompt"] = system_prompt
		return "hello"

	monkeypatch.setattr("llm.run_agent", fake_run_agent)

	assert call_llm("Say hello") == "hello"
	assert captured["prompt"] == "Say hello"