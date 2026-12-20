
from __future__ import annotations

import json
import re
from typing import Any

from agents.react_agent import repair_default_export
from llm import run_agent
from jsx_validation import validate_jsx_syntax


# =========================================================
# REACT / VITE FALLBACK FILES
# Existing files from the React Agent take precedence over these defaults.
# =========================================================

PACKAGE_JSON = """{
  "name": "generated-website",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite",
    "build": "vite build"
  },
  "dependencies": {
    "react": "^18.3.1",
    "react-dom": "^18.3.1"
  },
  "devDependencies": {
    "@vitejs/plugin-react": "^4.3.1",
    "vite": "^5.4.10"
  }
}"""

INDEX_HTML = """<!doctype html>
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
import ReactDOM from "react-dom/client";
import App from "./App.jsx";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error('Root element "#root" was not found.');
}

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);
'''

FALLBACK_STYLES = """
:root {
  font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
  color: #202820;
  background: #f6f5f0;
  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  font-optical-sizing: auto;
  --site-ink: #202820;
  --site-muted: #687267;
  --site-paper: #fffefa;
  --site-line: #e4e6de;
  --site-accent: #346b50;
  --site-accent-dark: #244e39;
}
*, *::before, *::after { box-sizing: border-box; }
body { margin: 0; min-width: 320px; background: #f6f5f0; color: var(--site-ink); }
body, button, input, textarea, select { font: inherit; }
a { color: inherit; text-decoration: none; }
nav, header { display: flex; align-items: center; justify-content: space-between; gap: 1.5rem; width: min(100% - 3rem, 1200px); margin-inline: auto; padding-block: 1.25rem; }
nav ul, nav ol, header ul, header ol { display: flex; align-items: center; flex-wrap: wrap; gap: 1.25rem; margin: 0; padding: 0; list-style: none; }
nav a, header a { color: var(--site-muted); font-size: .92rem; font-weight: 550; transition: color .18s ease; }
nav a:hover, header a:hover { color: var(--site-accent); }
main { width: min(100% - 3rem, 1200px); margin: 0 auto; }
main > section { margin-block: 2.25rem; }
main > section:first-child { padding-block: clamp(3rem, 9vw, 7rem); }
h1, h2, h3, p { margin-top: 0; }
h1 { max-width: 15ch; font-size: clamp(2.5rem, 7vw, 5.8rem); line-height: .98; letter-spacing: -.065em; }
h2 { font-size: clamp(1.8rem, 4vw, 3rem); line-height: 1.08; letter-spacing: -.045em; }
p { color: var(--site-muted); line-height: 1.75; }
button, .btn, [type="submit"] { display: inline-flex; align-items: center; justify-content: center; min-height: 2.9rem; padding: .75rem 1.15rem; border: 1px solid var(--site-accent); border-radius: 999px; background: var(--site-accent); color: white; font-weight: 650; cursor: pointer; transition: background .18s ease, transform .18s ease; }
button:hover, .btn:hover, [type="submit"]:hover { transform: translateY(-1px); background: var(--site-accent-dark); }
button:focus-visible, a:focus-visible, input:focus-visible, textarea:focus-visible, select:focus-visible { outline: 3px solid #a6c9ad; outline-offset: 3px; }
button:disabled { cursor: not-allowed; opacity: .55; }
input, textarea, select { width: 100%; padding: .8rem .95rem; border: 1px solid var(--site-line); border-radius: .75rem; background: var(--site-paper); color: var(--site-ink); }
img { display: block; max-width: 100%; border-radius: 1rem; object-fit: cover; }
.product-grid, .products-grid, .grid, [class*="product-grid"] { display: grid; grid-template-columns: repeat(auto-fit, minmax(min(100%, 230px), 1fr)); gap: 1.25rem; }
.product-card, [class*="product-card"], .card { overflow: hidden; padding: 1rem; border: 1px solid var(--site-line); border-radius: 1.15rem; background: var(--site-paper); box-shadow: 0 12px 34px rgb(34 47 35 / 5%); }
.product-card img, [class*="product-card"] img, .card img { width: 100%; aspect-ratio: 4 / 3; margin-bottom: 1rem; }
.product-detail { display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); align-items: start; gap: clamp(1.5rem, 5vw, 4rem); }
.product-detail img { width: 100%; }
form { display: grid; gap: 1rem; max-width: 42rem; }
footer { margin-top: 5rem; padding: 2rem max(1.5rem, calc((100% - 1200px) / 2)); border-top: 1px solid var(--site-line); color: var(--site-muted); }
@media (max-width: 640px) {
  nav, header { width: min(100% - 2rem, 1200px); align-items: flex-start; flex-direction: column; gap: .75rem; }
  nav ul, nav ol, header ul, header ol { gap: .8rem; }
  main { width: min(100% - 2rem, 1200px); }
  .product-detail { grid-template-columns: 1fr; }
  main > section:first-child { padding-block: 3rem; }
}
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after { scroll-behavior: auto !important; transition-duration: .01ms !important; animation-duration: .01ms !important; }
}
"""


# =========================================================
# HELPERS
# =========================================================


def clean_response(response: Any) -> str:
    """Remove surrounding Markdown code fences from a model response."""
    if not isinstance(response, str) or not response.strip():
        return ""

    response = response.strip()
    match = re.fullmatch(r"```(?:jsx|javascript|js|tsx|typescript)?\s*\n?(.*?)\n?```", response, re.S | re.I)
    if match:
        response = match.group(1).strip()

    code_starts = [
        match.start()
        for pattern in (
            r"(?m)^\s*import\s+",
            r"(?m)^\s*export\s+",
            r"(?m)^\s*(?:function|const|let|var|class)\s+[A-Za-z_$]",
        )
        for match in [re.search(pattern, response)]
        if match
    ]
    if code_starts:
        response = response[min(code_starts):].lstrip()

    response = re.sub(r"\n?```\s*$", "", response).strip()
    return response


def _add_fallback_styles(code: str) -> str:
    """Add a complete responsive baseline when the design response is unusable."""
    css = json.dumps(FALLBACK_STYLES)
    return (
        f"{code.rstrip()}\n\n"
        "if (typeof document !== \"undefined\" && "
        "!document.getElementById(\"generated-site-fallback-styles\")) {\n"
        "  const style = document.createElement(\"style\");\n"
        "  style.id = \"generated-site-fallback-styles\";\n"
        f"  style.textContent = {css};\n"
        "  document.head.appendChild(style);\n"
        "}\n"
    )


def _as_context_text(value: Any) -> str:
    """Convert requirement state values into readable prompt context."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    try:
        return json.dumps(value, ensure_ascii=False, indent=2, default=str)
    except (TypeError, ValueError):
        return str(value)


def _website_context(state: dict) -> str:
    """Read whichever requirement fields the current pipeline provides."""
    parts = []
    for key in ("user_requirement", "requirements"):
        value = _as_context_text(state.get(key))
        if value and value not in parts:
            parts.append(value)
    return "\n\n".join(parts) or "No separate website brief was supplied. Infer the design from the existing App.jsx content."


def validate_app_jsx(code: str) -> tuple[bool, str]:
    """Run lightweight sanity checks; this is not a JSX compiler."""
    if not isinstance(code, str) or not code.strip():
        return False, "UI/UX Agent returned an empty response."

    code = clean_response(code)
    if not re.search(r"\bexport\s+default\b", code) and not re.search(
        r"\bexport\s*\{[^}]*\bas\s+default\b[^}]*\}", code
    ):
        return False, "App.jsx is missing a default export."
    if "<" not in code or ">" not in code:
        return False, "App.jsx does not appear to contain JSX."
    if not re.search(r"\breturn\b", code):
        return False, "App.jsx does not contain a return statement."
    if re.search(r"(?m)^\s*<\s*$", code):
        return False, "App.jsx contains an incomplete JSX element."

    last_line = code.splitlines()[-1].strip()
    if last_line in {"const", "let", "var", "return", "import", "export", "=>", "=", ","}:
        return False, "App.jsx appears to end unexpectedly."
    if last_line.endswith(("=>", "className=", "onClick=", "style=")):
        return False, "App.jsx appears to be truncated."

    syntax_valid, syntax_error = validate_jsx_syntax(code)
    if not syntax_valid:
        return False, syntax_error

    return True, ""


# =========================================================
# GENERATE A WEBSITE-SPECIFIC DESIGN
# =========================================================


def generate_styled_app(original_app: str, website_context: str, retry_feedback: str = "") -> str:
    """Redesign the existing app without imposing one fixed site template."""
    feedback = f"\nPREVIOUS ATTEMPT ISSUE TO FIX:\n{retry_feedback}\n" if retry_feedback else ""

    prompt = f"""
You are a senior product designer and expert React frontend engineer.
Your job is to turn the existing React app into a polished, visually complete
website. The website type and visual direction must come from the brief and
existing content; do NOT force every site into a portfolio or generic landing page.

WEBSITE BRIEF / REQUIREMENTS:
{website_context}

DESIGN DECISION RULES:
- First infer the site's purpose, audience, key user journey, and brand personality.
- Choose a coherent visual system appropriate to this specific site: colors,
  typography, spacing scale, page width, component shapes, imagery treatment,
  borders, shadows, and interaction states.
- E-commerce: prioritize product discovery, product cards, price/availability,
  categories, and clear shopping actions when those features exist in the source.
- SaaS/product: prioritize the product value proposition, feature hierarchy,
  product UI previews, trust signals, and conversion actions where appropriate.
- Restaurant/local business: prioritize menu/services, atmosphere, opening/contact
  information, location or booking actions if present in the source.
- Blog/editorial: prioritize reading comfort, strong typography, content hierarchy,
  and article cards.
- Dashboard/admin: prioritize information density, clear navigation, readable data
  panels, filters and charts/tables only where supported by existing data.
- Portfolio/agency: prioritize the work, case studies, skills/services, and contact.
- For other website types, design specifically for their purpose instead of using
  one of the examples as a template.
- These are design cues, not permission to invent features or content.

PRESERVE FUNCTIONALITY:
- Preserve the website's purpose and all meaningful existing copy/content.
- Keep all existing sections/components unless genuinely duplicated or broken.
- Preserve React hooks, state, props, data, event handlers, form fields,
  validation, navigation links, and interaction logic.
- Do not replace working functionality with decorative mock interactions.
- Do not claim backend, checkout, login, booking, or form submission works unless
  the existing code actually implements it.
- Keep links and controls semantically correct and keyboard accessible.

VISUAL QUALITY:
- Create a deliberate, high-quality design, not merely a few colors added to plain text.
- Establish a strong first viewport/hero when appropriate, clear hierarchy, intentional
  spacing, aligned grids, polished cards, buttons, inputs, and useful empty states.
- Make it responsive for mobile, tablet, and desktop. Avoid horizontal overflow.
- Include visible hover, focus-visible, active, and disabled states where relevant.
- Use accessible contrast, semantic HTML, meaningful alt text, and reduced-motion
  support for nonessential animation.
- Avoid excessive gradients, emoji-as-icons, repetitive rounded cards, and generic
  purple gradients unless they suit the actual brief.
- Use CSS variables and scoped class names where practical. Ensure styles actually
  apply to the JSX elements; don't leave the page effectively unstyled.
- You may use a single <style> block in App.jsx. No external CSS imports should be
  added unless the referenced file already exists in the provided project files.

IMPLEMENTATION LIMITS:
1. Return one complete src/App.jsx file, from first line to last line.
2. Keep the existing named component and its default export.
3. Do not return Markdown, code fences, explanations, or a change summary.
4. Do not use Tailwind, external UI libraries, or new npm dependencies.
5. Do not create imports for packages or local files not already present.
6. Do not invent API endpoints or add fake backend behavior.
7. Ensure JSX elements, strings, and delimiters are closed.
8. Do not include placeholder filler such as Lorem ipsum.
{feedback}
EXISTING src/App.jsx:
{original_app}
"""

    system_prompt = """You are an expert React UI/UX engineer and product designer.
Return only complete, usable src/App.jsx source code. Make the design visibly
polished and tailored to the supplied website brief. Preserve existing behavior.
Do not return Markdown, code fences, or explanations. Do not add dependencies.
"""

    response = run_agent(prompt, system_prompt, agent_name="uiux")
    return clean_response(response)


# =========================================================
# UI/UX AGENT ENTRY POINT
# =========================================================


def uiux_agent(state: dict) -> dict:
    """Style src/App.jsx and preserve the rest of the generated project files."""
    if not isinstance(state, dict):
        raise ValueError("UI/UX Agent expected state to be a dictionary.")

    existing_files = state.get("react_files", {})
    if not isinstance(existing_files, dict):
        raise ValueError("UI/UX Agent expected state['react_files'] to be a dictionary.")

    # Copy rather than rebuilding the dict: keep CSS, images, assets and any
    # other files produced by earlier agents.
    final_files = dict(existing_files)
    original_app = final_files.get("src/App.jsx", "")
    if not isinstance(original_app, str) or not original_app.strip():
        raise ValueError("UI/UX Agent could not find a non-empty src/App.jsx from the React Agent.")

    original_valid, original_error = validate_app_jsx(original_app)
    if not original_valid:
        print(
            "React Agent output is invalid; asking UI/UX Agent to repair it: "
            f"{original_error}"
        )

    website_context = _website_context(state)
    print("\n--- UI/UX AGENT STARTED ---")
    print("Designing website-specific UI from requirements...")

    styled_app = ""
    last_error = original_error if not original_valid else ""
    for attempt in range(2):
        try:
            candidate = generate_styled_app(
                original_app,
                website_context,
                retry_feedback=last_error,
            )
            candidate = repair_default_export(clean_response(candidate))
            valid, error = validate_app_jsx(candidate)
            if valid:
                styled_app = candidate
                last_error = ""
                break
            last_error = error
            print(f"UI/UX attempt {attempt + 1} failed validation: {error}")
        except Exception as exc:  # Keep the website generation pipeline resilient.
            last_error = f"{type(exc).__name__}: {exc}"
            print(f"UI/UX attempt {attempt + 1} failed: {last_error}")

    styling_success = bool(styled_app)
    if not styling_success:
        if not original_valid:
            raise ValueError(
                "UI/UX Agent could not repair the invalid App.jsx from React Agent. "
                f"Last error: {last_error or original_error}"
            )

        print(
            "WARNING: UI/UX styling failed; applying the responsive fallback design. "
            f"Reason: {last_error or 'No valid styled response was returned.'}"
        )
        styled_app = _add_fallback_styles(original_app)

    # Supply required Vite files only when earlier stages did not provide them.
    final_files.setdefault("package.json", PACKAGE_JSON)
    final_files.setdefault("index.html", INDEX_HTML)
    final_files.setdefault("src/main.jsx", MAIN_JSX)
    final_files["src/App.jsx"] = styled_app

    state["react_files"] = final_files
    state["react_code"] = styled_app
    state["uiux_styling_success"] = styling_success
    state["uiux_styling_error"] = last_error if not styling_success else ""

    print("UI/UX Agent completed.")
    return state
