from agents.requirement_agent import requirement_agent
from agents.react_agent import react_agent
from agents.uiux_agent import uiux_agent
from agents.testing_agent import testing_agent

REQUIRED_REACT_FILES = [
    "package.json",
    "index.html",
    "src/main.jsx",
    "src/App.jsx",
]


def validate_state(state: dict, stage: str) -> None:
    """Validate workflow output after each agent."""

    if not isinstance(state, dict):
        raise TypeError(
            f"{stage} Agent returned an invalid state. Expected a dictionary."
        )

    if stage == "Requirement":
        requirements = state.get("requirements")

        if not isinstance(requirements, str) or not requirements.strip():
            raise ValueError(
                "Requirement Agent returned empty requirements."
            )

    elif stage == "React":
        react_files = state.get("react_files")

        if not isinstance(react_files, dict):
            raise ValueError(
                "React Agent did not return a valid react_files dictionary."
            )

        missing_files = [
            filename
            for filename in REQUIRED_REACT_FILES
            if not isinstance(react_files.get(filename), str)
            or not react_files[filename].strip()
        ]

        if missing_files:
            raise ValueError(
                f"React Agent is missing valid files: {missing_files}"
            )

        app_code = react_files["src/App.jsx"]

        if "export default" not in app_code:
            raise ValueError(
                "React Agent generated App.jsx without a default export."
            )

    elif stage == "UI/UX":
        react_files = state.get("react_files")

        if not isinstance(react_files, dict):
            raise ValueError(
                "UI/UX Agent did not return a valid react_files dictionary."
            )

        missing_files = [
            filename
            for filename in REQUIRED_REACT_FILES
            if not isinstance(react_files.get(filename), str)
            or not react_files[filename].strip()
        ]

        if missing_files:
            raise ValueError(
                f"UI/UX Agent returned missing or empty files: {missing_files}"
            )

        app_code = react_files["src/App.jsx"]

        if "export default" not in app_code:
            raise ValueError(
                "UI/UX Agent generated App.jsx without a default export."
            )

    # Keep react_code synchronized with the final App.jsx.
    if stage in ("React", "UI/UX"):
        state["react_code"] = state["react_files"]["src/App.jsx"]


def run_workflow(user_requirement: str) -> dict:
    """Run requirement, React generation, and UI/UX agents in sequence."""

    if not isinstance(user_requirement, str) or not user_requirement.strip():
        raise ValueError(
            "user_requirement must be a non-empty string."
        )

    state = {
        "user_requirement": user_requirement.strip(),
        "requirements": "",
        "react_code": "",
        "react_files": {},
        "testing_report": "",
    }

    try:
        print("[Workflow] Starting Requirement Agent...")
        state = requirement_agent(state)
        validate_state(state, "Requirement")
        print("[Workflow] Requirement Agent completed.")

        print("[Workflow] Starting React Agent...")
        state = react_agent(state)
        validate_state(state, "React")
        print("[Workflow] React Agent completed.")

        print("[Workflow] Starting UI/UX Agent...")
        state = uiux_agent(state)
        validate_state(state, "UI/UX")
        print("[Workflow] UI/UX Agent completed.")

        print("[Workflow] Starting Testing Agent...")
        state = testing_agent(state)
        print("[Workflow] Testing Agent completed.")

        print("[Workflow] All agents completed successfully.")
        return state

    except Exception as error:
        print(
            f"[Workflow Error] {type(error).__name__}: {error}"
        )
        # Preserve the original exception so FastAPI can log its traceback.
        raise
