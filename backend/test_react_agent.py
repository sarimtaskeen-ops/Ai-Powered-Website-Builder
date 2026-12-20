from agents.react_agent import (
    react_agent,
    repair_default_export,
    validate_app,
)
from agents.uiux_agent import (
    _add_fallback_styles,
    clean_response as clean_uiux_response,
    uiux_agent,
    validate_app_jsx,
)


def test_repair_default_export_uses_generated_component_name():
    app_code = """function Portfolio() {
  return <main><h1>My portfolio</h1></main>;
}"""

    repaired = repair_default_export(app_code)

    assert repaired.endswith("export default Portfolio;\n")
    assert validate_app(repaired)
    assert validate_app_jsx(repaired) == (True, "")


def test_uiux_validator_accepts_apostrophes_in_jsx_text():
    app_code = """function App() {
  return <main><p>It's a customer's website.</p></main>;
}

export default App;"""

    assert validate_app_jsx(app_code) == (True, "")


def test_uiux_validator_ignores_bracket_punctuation_in_jsx_text():
    app_code = """function App() {
  return <main><p>Choose (one [of many).</p></main>;
}

export default App;"""

    assert validate_app_jsx(app_code) == (True, "")


def test_validators_reject_incomplete_jsx_element():
    app_code = """function App() {
  return <main><p>Website content</p></main>;
  <
}

export default App;"""

    try:
        validate_app(app_code)
    except ValueError as error:
        assert str(error) == "App.jsx contains an incomplete JSX element."
    else:
        raise AssertionError("React validator accepted an incomplete JSX element.")

    assert validate_app_jsx(app_code) == (
        False,
        "App.jsx contains an incomplete JSX element.",
    )


def test_validators_reject_unclosed_jsx_expression():
    app_code = """function ProductDetail() {
  return (
    <main>
      <p className="price">${product.price
    </main>
  );
}

export default ProductDetail;"""

    try:
        validate_app(app_code)
    except ValueError as error:
        assert "App.jsx syntax error:" in str(error)
    else:
        raise AssertionError("React validator accepted an unclosed JSX expression.")

    valid, error = validate_app_jsx(app_code)
    assert not valid
    assert "App.jsx syntax error:" in error


def test_uiux_agent_repairs_invalid_react_output(monkeypatch):
    invalid_app = """function App() {
  return <main><p>Website content</p></main>;
  <
}

export default App;"""
    repaired_app = """function App() {
  return <main><h1>Website content</h1></main>;
}

export default App;"""
    attempts = []

    def fake_generate_styled_app(original_app, website_context, retry_feedback=""):
        attempts.append(retry_feedback)
        return repaired_app

    monkeypatch.setattr("agents.uiux_agent.generate_styled_app", fake_generate_styled_app)

    result = uiux_agent({
        "requirements": "Create a website",
        "react_files": {"src/App.jsx": invalid_app},
    })

    assert attempts == ["App.jsx contains an incomplete JSX element."]
    assert result["react_code"] == repaired_app
    assert result["uiux_styling_success"] is True


def test_uiux_agent_cleans_preface_and_repairs_missing_default_export(monkeypatch):
    app = """function App() {
  return <main className="store"><h1>Good things, made well.</h1></main>;
}"""
    response = """Here is the redesigned website:
```jsx
function App() {
  return <main className="store"><h1>Good things, made well.</h1></main>;
}
```"""

    monkeypatch.setattr(
        "agents.uiux_agent.generate_styled_app",
        lambda original_app, website_context, retry_feedback="": response,
    )

    result = uiux_agent({
        "requirements": "Create a boutique store",
        "react_files": {"src/App.jsx": app},
    })

    assert result["uiux_styling_success"] is True
    assert result["react_code"].endswith("export default App;\n")
    assert validate_app_jsx(result["react_code"]) == (True, "")
    assert clean_uiux_response(response).startswith("function App()")


def test_uiux_agent_adds_styled_fallback_when_design_generation_fails(monkeypatch):
    app = """function App() {
  return <main className="store"><h1>Good things, made well.</h1></main>;
}

export default App;"""

    monkeypatch.setattr(
        "agents.uiux_agent.generate_styled_app",
        lambda original_app, website_context, retry_feedback="": "Not valid JSX",
    )

    result = uiux_agent({
        "requirements": "Create a boutique store",
        "react_files": {"src/App.jsx": app},
    })

    assert result["uiux_styling_success"] is False
    assert "generated-site-fallback-styles" in result["react_code"]
    assert "prefers-reduced-motion" in result["react_code"]
    assert validate_app_jsx(result["react_code"]) == (True, "")
    assert "generated-site-fallback-styles" in _add_fallback_styles(app)


def test_uiux_agent_raises_when_invalid_app_cannot_be_repaired(monkeypatch):
    invalid_app = """function App() {
  return <main><p>{product.name</p></main>;
}

export default App;"""
    attempts = []

    def fake_generate_styled_app(original_app, website_context, retry_feedback=""):
        attempts.append(retry_feedback)
        return invalid_app

    monkeypatch.setattr("agents.uiux_agent.generate_styled_app", fake_generate_styled_app)

    try:
        uiux_agent({
            "requirements": "Create a website",
            "react_files": {"src/App.jsx": invalid_app},
        })
    except ValueError as error:
        assert "could not repair the invalid App.jsx" in str(error)
    else:
        raise AssertionError("UI/UX Agent returned success with invalid App.jsx.")

    assert len(attempts) == 2
    assert all("App.jsx syntax error:" in feedback for feedback in attempts)


def test_uiux_validator_rejects_unclosed_string_in_jsx_attribute():
    for quote in ("'", '"'):
        app_code = f"""function App() {{
  return <main title={quote}unfinished></main>;
}}

export default App;"""

        valid, error = validate_app_jsx(app_code)
        assert not valid
        assert "App.jsx syntax error:" in error


def test_react_agent_accepts_generated_component_without_export(monkeypatch):
    calls = []

    def fake_generate_app_code(prompt):
        calls.append(prompt)
        return """const BusinessSite = () => (
  <main><h1>Business site</h1></main>
);"""

    monkeypatch.setattr("agents.react_agent.generate_app_code", fake_generate_app_code)

    result = react_agent({"requirements": "Create a business website"})

    assert len(calls) == 1
    assert result["react_code"].endswith("export default BusinessSite;\n")
    assert result["react_files"]["src/App.jsx"] == result["react_code"]


def test_react_agent_retries_incomplete_jsx(monkeypatch):
    calls = []

    def fake_generate_app_code(prompt):
        calls.append(prompt)
        if len(calls) == 1:
            return """function App() {
  return <main><h1>Website</h1></main>;
  <
}

export default App;"""
        return """function App() {
  return <main><h1>Website</h1></main>;
}

export default App;"""

    monkeypatch.setattr("agents.react_agent.generate_app_code", fake_generate_app_code)

    result = react_agent({"requirements": "Create a business website"})

    assert len(calls) == 2
    assert "App.jsx contains an incomplete JSX element." in calls[1]
    assert validate_app(result["react_code"])


def test_react_agent_retries_unclosed_jsx_expression(monkeypatch):
    calls = []

    def fake_generate_app_code(prompt):
        calls.append(prompt)
        if len(calls) == 1:
            return """function App() {
  return <main><p>{product.name</p></main>;
}

export default App;"""
        return """function App() {
  return <main><p>{product.name}</p></main>;
}

export default App;"""

    monkeypatch.setattr("agents.react_agent.generate_app_code", fake_generate_app_code)

    result = react_agent({"requirements": "Create a business website"})

    assert len(calls) == 2
    assert "App.jsx syntax error:" in calls[1]
    assert validate_app(result["react_code"])
