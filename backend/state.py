
from typing import TypedDict


class AgentState(TypedDict):
    user_requirement: str
    requirements: str
    react_code: str
    react_files: dict[str, str]
    testing_report: str
