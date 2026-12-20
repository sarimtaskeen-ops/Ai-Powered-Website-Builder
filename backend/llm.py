
import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_groq import ChatGroq

load_dotenv()


# =========================================================
# MODEL CONFIGURATION
# =========================================================

AGENT_MODELS = {
    "requirement": {
        "primary": os.getenv(
            "REQUIREMENT_MODEL",
            "openai/gpt-oss-20b",
        ),
        "backup": os.getenv(
            "REQUIREMENT_BACKUP_MODEL",
            "openai/gpt-oss-120b",
        ),
    },
    "react": {
        "primary": os.getenv(
            "REACT_MODEL",
            "openai/gpt-oss-120b",
        ),
        "backup": os.getenv(
            "REACT_BACKUP_MODEL",
            "openai/gpt-oss-20b",
        ),
    },
    "uiux": {
        "primary": os.getenv(
            "UIUX_MODEL",
            "openai/gpt-oss-20b",
        ),
        "backup": os.getenv(
            "UIUX_BACKUP_MODEL",
            "openai/gpt-oss-120b",
        ),
  
    },
    "testing": {
            "primary": os.getenv(
                "TESTING_MODEL",
                "openai/gpt-oss-20b",
            ),
            "backup": os.getenv(
                "TESTING_BACKUP_MODEL",
                "openai/gpt-oss-120b",
            ),
        },
}


# =========================================================
# LLM CLIENT
# =========================================================

@lru_cache(maxsize=8)
def get_llm(model_name: str):
    """Create and cache a Groq chat model client."""
    return ChatGroq(
        model=model_name,
        temperature=0,
    )


# =========================================================
# ERROR CLASSIFICATION
# =========================================================

def is_retryable_error(error: Exception) -> bool:
    """
    Identify errors for which switching to another model
    may help.
    """
    message = str(error).lower()

    retryable_terms = (
        "429",
        "rate limit",
        "rate_limit",
        "quota",
        "timeout",
        "timed out",
        "connection",
        "connectionerror",
        "503",
        "502",
        "504",
        "500",
        "overloaded",
        "service unavailable",
        "server error",
        "internal server error",
        "temporarily unavailable",
        "empty model response",
        "empty response",
    )

    return any(term in message for term in retryable_terms)


# =========================================================
# RESPONSE EXTRACTION
# =========================================================

def extract_response(result) -> str:
    """Safely extract the final text from an agent result."""

    if not isinstance(result, dict):
        raise ValueError("LLM agent returned an unexpected result.")

    messages = result.get("messages", [])

    if not messages:
        raise ValueError("LLM agent returned no messages.")

    # Search backwards for the most recent non-empty message.
    for message in reversed(messages):
        content = getattr(message, "content", None)

        if isinstance(content, str) and content.strip():
            return content.strip()

        # Some models may return content as text blocks.
        if isinstance(content, list):
            text_parts = []

            for block in content:
                if isinstance(block, dict):
                    if block.get("type") == "text":
                        text = block.get("text", "")
                        if isinstance(text, str) and text.strip():
                            text_parts.append(text)

            if text_parts:
                return "\n".join(text_parts).strip()

    raise ValueError("LLM agent returned an empty model response.")


# =========================================================
# RUN AGENT WITH PRIMARY / BACKUP FALLBACK
# =========================================================

def run_agent(
    prompt: str,
    system_prompt: str,
    agent_name: str = "requirement",
) -> str:
    """
    Run an agent with its own primary and backup Groq models.

    The backup model is attempted when the primary fails
    with a retryable error or returns an empty response.
    """

    if not isinstance(prompt, str) or not prompt.strip():
        raise ValueError("The agent prompt cannot be empty.")

    if not isinstance(system_prompt, str) or not system_prompt.strip():
        raise ValueError("The system prompt cannot be empty.")

    if agent_name not in AGENT_MODELS:
        raise ValueError(
            f"Unknown agent name: {agent_name}. "
            f"Available agents: {', '.join(AGENT_MODELS.keys())}"
        )

    models = AGENT_MODELS[agent_name]

    primary_model = models["primary"].strip()
    backup_model = models["backup"].strip()

    # Avoid calling the same model twice.
    model_list = [primary_model]

    if backup_model and backup_model != primary_model:
        model_list.append(backup_model)

    errors = []

    for attempt, model_name in enumerate(model_list, start=1):
        try:
            print(
                f"[{agent_name}] Attempt {attempt}/{len(model_list)} "
                f"using model: {model_name}"
            )

            agent = create_agent(
                model=get_llm(model_name),
                tools=[],
                system_prompt=system_prompt,
            )

            result = agent.invoke({
                "messages": [
                    {
                        "role": "user",
                        "content": prompt,
                    }
                ]
            })

            response = extract_response(result)

            print(
                f"[{agent_name}] Successfully received a response "
                f"from {model_name}."
            )

            return response

        except Exception as error:
            errors.append((model_name, error))

            print(
                f"[{agent_name}] Model {model_name} failed: "
                f"{type(error).__name__}: {error}"
            )

            is_last_model = attempt == len(model_list)

            if is_last_model:
                break

            # Empty responses should also permit fallback.
            retryable = (
                is_retryable_error(error)
                or isinstance(error, ValueError)
            )

            if retryable:
                print(
                    f"[{agent_name}] Switching to backup model: "
                    f"{model_list[attempt]}"
                )
                continue

            # Do not hide programming or configuration errors
            # by automatically retrying them.
            raise

    error_details = "; ".join(
        f"{model}: {type(error).__name__}: {error}"
        for model, error in errors
    )

    raise RuntimeError(
        f"All configured models failed for agent '{agent_name}'. "
        f"Details: {error_details}"
    ) from errors[-1][1]


# =========================================================
# BACKWARD COMPATIBILITY
# =========================================================

def call_llm(prompt: str) -> str:
    """Keep compatibility with existing call_llm(prompt) usage."""

    return run_agent(
        prompt=prompt,
        system_prompt="You are a helpful assistant.",
        agent_name="requirement",
    )
