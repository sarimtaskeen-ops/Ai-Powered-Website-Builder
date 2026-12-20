import re

from llm import run_agent
from jsx_validation import validate_jsx_syntax


# =========================================================
# FIXED REACT PROJECT FILES
# =========================================================

PACKAGE_JSON = """{
  "name": "generated-website",
  "version": "1.0.0",
  "private": true,
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0"
  },
  "devDependencies": {
    "vite": "^5.4.0"
  }
}"""


INDEX_HTML = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Generated Website</title>
</head>
<body>
  <div id="root"></div>
  <script type="module" src="/src/main.jsx"></script>
</body>
</html>"""


MAIN_JSX = '''import React from "react";
import { createRoot } from "react-dom/client";
import App from "./App.jsx";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error('Root element "#root" was not found.');
}

createRoot(rootElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
'''


# =========================================================
# CLEAN AND REPAIR MODEL OUTPUT
# =========================================================

def clean_response(response: str) -> str:
    """Remove common Markdown wrappers and accidental surrounding prose."""
    if not isinstance(response, str) or not response.strip():
        return ""

    response = response.strip().lstrip("\ufeff")

    # If the model wrapped the source in a code fence, extract the fenced code.
    fence_match = re.search(
        r"```(?:jsx|javascript|js|tsx|typescript)?\s*\n([\s\S]*?)\n```",
        response,
        flags=re.IGNORECASE,
    )
    if fence_match:
        response = fence_match.group(1).strip()
    else:
        # Handle an opening fence even if the closing fence is missing.
        response = re.sub(r"^```(?:jsx|javascript|js|tsx|typescript)?\s*\n?", "", response, flags=re.IGNORECASE)
        response = re.sub(r"\n?```\s*$", "", response)
        response = response.strip()

    # Remove a short preamble when the model ignored the source-only instruction.
    # Only trim before a recognizable JavaScript/JSX entry point.
    starts = [
        match.start()
        for pattern in (
            r"(?m)^\s*import\s+",
            r"(?m)^\s*export\s+",
            r"(?m)^\s*(?:function|const|let|var|class)\s+App\b",
        )
        for match in [re.search(pattern, response)]
        if match
    ]
    if starts:
        first_start = min(starts)
        if first_start > 0 and not response[:first_start].strip().endswith((";", "}")):
            response = response[first_start:].lstrip()

    return response.strip()


def repair_default_export(app_code: str) -> str:
    """Add a default export when the generated component has a clear name."""
    if not app_code:
        return app_code

    has_default_export = bool(
        re.search(r"\bexport\s+default\b", app_code)
        or re.search(r"\bexport\s*\{[^}]*\bApp\s+as\s+default\b[^}]*\}", app_code)
    )
    if has_default_export:
        return app_code

    component_names = re.findall(
        r"\b(?:function|class)\s+([A-Z][A-Za-z0-9_$]*)\b"
        r"|\b(?:const|let|var)\s+([A-Z][A-Za-z0-9_$]*)\s*=",
        app_code,
    )
    component_names = [
        function_name or variable_name
        for function_name, variable_name in component_names
    ]

    if component_names:
        component_name = "App" if "App" in component_names else component_names[-1]
        return app_code.rstrip() + f"\n\nexport default {component_name};\n"

    return app_code


# =========================================================
# VALIDATE APP.JSX
# =========================================================

def validate_app(app_code: str):
    if not isinstance(app_code, str) or not app_code.strip():
        raise ValueError("React Agent returned an empty App.jsx.")

    if not re.search(r"\bexport\s+default\b", app_code) and not re.search(
        r"\bexport\s*\{[^}]*\bApp\s+as\s+default\b[^}]*\}", app_code
    ):
        raise ValueError("App.jsx is missing a default export.")

    if "<" not in app_code or ">" not in app_code:
        raise ValueError("App.jsx does not appear to contain JSX.")

    has_named_component = bool(
        re.search(r"\b(?:function|class)\s+[A-Z][A-Za-z0-9_$]*\b", app_code)
        or re.search(r"\b(?:const|let|var)\s+[A-Z][A-Za-z0-9_$]*\s*=", app_code)
    )
    if not has_named_component:
        raise ValueError("App.jsx does not appear to define a named React component.")

    if re.search(r"(?m)^\s*<\s*$", app_code):
        raise ValueError("App.jsx contains an incomplete JSX element.")

    # These are useful truncation hints, but deliberately not a full parser.
    stripped = app_code.rstrip()
    suspicious_endings = (
        "=>", "const", "let", "return", "import", "from",
        "className=", "style=", "<", "{", "(", "[", ",", ".",
    )
    for ending in suspicious_endings:
        if stripped.endswith(ending):
            raise ValueError(f"App.jsx appears to be truncated near: {ending}")

    syntax_valid, syntax_error = validate_jsx_syntax(app_code)
    if not syntax_valid:
        raise ValueError(syntax_error)

    return True


# =========================================================
# GENERATE APP CODE
# =========================================================

def generate_app_code(prompt: str) -> str:
    system_prompt = """
You are a React Structure and Functionality Agent.

Generate exactly one complete, self-contained React App.jsx file.

Responsibilities:
- React components and website sections
- Navigation, forms, buttons, and React state
- Event handlers, semantic HTML, and useful class names
- Functional behavior that matches the user's requirements

Another AI agent handles visual styling and UI/UX.

STRICT OUTPUT RULES:
1. Return only React JSX source code, with no Markdown fences or explanation.
2. Define a named component using `function App()`, `const App = () =>`, or an equivalent named declaration.
3. End the file with exactly `export default App;`.
4. Close all JSX elements, brackets, strings, functions, and objects.
5. Return the complete file, never a partial snippet.
6. Use only dependencies available in a standard React + Vite project.
7. Do not return package.json, index.html, main.jsx, or separate CSS files.
8. Do not claim a form or button performs a server action unless an API integration exists.
9. Keep the implementation practical and avoid unnecessary features.
"""

    response = run_agent(prompt, system_prompt, agent_name="react")
    return clean_response(response)


# =========================================================
# REACT AGENT
# =========================================================

def react_agent(state):
    """Generate the functional React structure and store project files in state."""
    requirements = state.get("requirements", "")

    if not isinstance(requirements, str) or not requirements.strip():
        raise ValueError("React Agent received empty website requirements.")

    requirements = requirements.strip()

    prompt = f"""
Create a complete React App.jsx for the website described below.

WEBSITE REQUIREMENTS:
{requirements}

TASK:
Build the functional React structure. Include only suitable sections, such as
navigation, hero, main content, cards/lists, forms, buttons, and footer.

FUNCTIONALITY:
- Use React state for forms and interactions where appropriate.
- Give buttons useful event handlers and make internal section links work.
- Do not invent unnecessary functionality or add external packages.

DESIGN:
Use semantic HTML and useful class names. Avoid detailed colors, gradients,
animations, shadows, and advanced visual styling; another agent handles UI/UX.

OUTPUT:
Return only complete App.jsx source code. No Markdown fences or explanation.
Define the component as `function App()` or `const App = () =>` and make the
last line exactly `export default App;`.
"""

    last_error = "No response was generated."
    app_code = ""

    for attempt in range(2):
        current_prompt = prompt
        if attempt == 1:
            current_prompt = f"""
Your previous App.jsx failed validation for this reason:
{last_error}

Please correct that specific issue and return a simpler, complete file.
Do not explain the correction. Return source code only.

WEBSITE REQUIREMENTS:
{requirements}

Mandatory structure:
function App() {{
  return (<main><h1>Website</h1></main>);
}}

export default App;

You may replace the example content with suitable content for the requirements,
but preserve a named App component and the final default export.
Close all JSX elements and JavaScript syntax.
"""

        try:
            candidate = generate_app_code(current_prompt)
            candidate = repair_default_export(candidate)

            if not candidate:
                last_error = "The model returned an empty response."
                print(f"[react] Attempt {attempt + 1}/2 failed: {last_error}")
                continue

            validate_app(candidate)
            app_code = candidate
            last_error = ""
            print(f"[react] App.jsx validated successfully on attempt {attempt + 1}/2.")
            break

        except (ValueError, TypeError) as exc:
            last_error = str(exc)
            print(f"[react] Attempt {attempt + 1}/2 failed validation: {last_error}")

    if not app_code:
        # Do not stop the whole workflow when the code model returns invalid JSX.
        # The UI/UX Agent has its own repair step and can regenerate this starter
        # component using the full website requirements in the workflow state.
        print(
            "[react] WARNING: Model did not return valid JSX after 2 attempts. "
            "Passing a valid starter component to the UI/UX repair stage. "
            f"Last error: {last_error}"
        )
        app_code = """function App() {
  return (
    <main>
      <section>
        <h1>Website</h1>
        <p>Preparing the requested website...</p>
      </section>
    </main>
  );
}

export default App;
"""
        state["react_generation_warning"] = last_error
    else:
        state["react_generation_warning"] = ""

    react_files = {
        "package.json": PACKAGE_JSON,
        "index.html": INDEX_HTML,
        "src/main.jsx": MAIN_JSX,
        "src/App.jsx": app_code,
    }

    state["react_files"] = react_files
    state["react_code"] = app_code
    return state
