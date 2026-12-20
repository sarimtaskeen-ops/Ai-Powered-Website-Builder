from pathlib import Path
import shutil
import subprocess


FRONTEND_DIR = Path(__file__).resolve().parents[1] / "frontend"
_NODE_VALIDATOR = """
const parser = require("@babel/parser");
let source = "";
process.stdin.setEncoding("utf8");
process.stdin.on("data", (chunk) => { source += chunk; });
process.stdin.on("end", () => {
  try {
    parser.parse(source, { sourceType: "module", plugins: ["jsx"] });
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
});
"""


def validate_jsx_syntax(code: str) -> tuple[bool, str]:
    """Parse generated JSX with the same Babel parser used by the frontend toolchain."""
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js is required to validate generated JSX syntax.")
    if not (FRONTEND_DIR / "node_modules" / "@babel" / "parser").is_dir():
        raise RuntimeError(
            "The JSX parser is unavailable. Run npm install in the frontend directory."
        )

    try:
        result = subprocess.run(
            [node, "-e", _NODE_VALIDATOR],
            cwd=FRONTEND_DIR,
            input=code,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=15,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        raise RuntimeError("JSX syntax validation timed out.") from error

    if result.returncode == 0:
        return True, ""

    message = (result.stderr or result.stdout).strip()
    if not message:
        raise RuntimeError("JSX syntax validation failed without an error message.")
    return False, f"App.jsx syntax error: {message}"
