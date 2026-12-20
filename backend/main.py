from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from orchestrator import run_workflow

from pathlib import Path
import shutil


app = FastAPI()


# --------------------------------------------------
# CORS
# --------------------------------------------------

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# --------------------------------------------------
# Request model
# --------------------------------------------------

class WebsiteRequest(BaseModel):
    requirement: str


# --------------------------------------------------
# Home
# --------------------------------------------------

@app.get("/")
def home():

    return {
        "message": "AI Website Generator Backend is running"
    }


# --------------------------------------------------
# Generate Website
# --------------------------------------------------

@app.post("/generate")
def generate_website(data: WebsiteRequest):

    # Check user input
    if not data.requirement.strip():

        return {
            "success": False,
            "message": "Website requirement is required."
        }


    # Run AI workflow
    result = run_workflow(
        data.requirement
    )


    # --------------------------------------------------
    # Outputs folder
    # --------------------------------------------------

    outputs_dir = Path("outputs")

    outputs_dir.mkdir(
        parents=True,
        exist_ok=True
    )


    # --------------------------------------------------
    # Save requirements
    # --------------------------------------------------

    requirements_file = (
        outputs_dir / "requirements.txt"
    )

    requirements_file.write_text(
        result["requirements"],
        encoding="utf-8"
    )


    # --------------------------------------------------
    # Generated website folder
    # --------------------------------------------------

    website_dir = (
        outputs_dir / "generated_website"
    )


    # Remove old generated website
    # so old files do not remain
    if website_dir.exists():

        shutil.rmtree(
            website_dir
        )


    website_dir.mkdir(
        parents=True,
        exist_ok=True
    )


    # --------------------------------------------------
    # Save React files separately
    # --------------------------------------------------

    react_files = result["react_files"]


    for file_path, content in react_files.items():

        full_path = (
            website_dir / file_path
        )

        # Create required folders
        full_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        # Save file
        full_path.write_text(
            content,
            encoding="utf-8"
        )


    # --------------------------------------------------
    # Response to frontend
    # --------------------------------------------------

    return {

        "success": True,

        "message": (
            "Website generated successfully!"
        ),

        "requirements": result[
            "requirements"
        ],

        "react_code": result[
            "react_code"
        ],
        "testing_report": result[
            "testing_report"
        ],

        "files": list(
            react_files.keys()
        ),

        "website_path": str(
            website_dir
        )
    }