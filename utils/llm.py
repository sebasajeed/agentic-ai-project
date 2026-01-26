import requests
from typing import Optional

from config import (
    LLM_BACKEND,
    OLLAMA_MODEL,
    OLLAMA_URL,
    MAX_TOKENS,
    TEMPERATURE,
)


def call_llm(
    system_prompt: str,
    user_prompt: str,
    *,
    model_override: Optional[str] = None,
) -> str:
    """
    Unified LLM interface.

    - Routes calls based on LLM_BACKEND
    - Currently supports:
        - ollama (local models via WSL)

    This function is intentionally simple and synchronous.
    """

    # ==============================
    # MOCK BACKEND (DISABLED)
    # ==============================
    if LLM_BACKEND == "mock":
        raise ValueError("Mock backend is disabled. Set LLM_BACKEND to 'ollama'.")

    # ==============================
    # OLLAMA BACKEND (LOCAL LLM)
    # ==============================
    if LLM_BACKEND == "ollama":
        model = model_override or OLLAMA_MODEL

        prompt = f"""SYSTEM:
{system_prompt}

USER:
{user_prompt}
"""

        response = requests.post(
            OLLAMA_URL,
            json={
                "model": model,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": TEMPERATURE,
                    "num_predict": MAX_TOKENS,
                },
            },
            timeout=1800,
        )

        response.raise_for_status()
        data = response.json()

        # Ollama returns text under "response"
        return data.get("response", "").strip()

    # ==============================
    # SAFETY NET
    # ==============================
    raise ValueError(f"Unsupported LLM_BACKEND: {LLM_BACKEND}")
