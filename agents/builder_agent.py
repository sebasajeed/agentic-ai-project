from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import SYNTHESIZER_MODEL


class BuilderAgent(BaseAgent):
    """
    Builds the final response (design + minimal working code) from enforced specs.
    """

    def run(self, task: str) -> str:
        final_specs = self.memory.read("final_specs") or {}
        selected_stack = self.memory.read("selected_stack") or {}
        db = (selected_stack.get("database") or "None").strip()
        response = call_llm(
            system_prompt="You are a senior full-stack engineer.",
            user_prompt=(
                "Use the enforced specs below to produce the output.\n"
                "STRICT RULES:\n"
                "- Only include what is required by the specs/constraints\n"
                "- No authentication unless explicitly requested\n"
                "- If database is not None, include a minimal schema and connection config\n"
                "- Keep code minimal but runnable\n"
                "\n"
                "REQUIRED SECTIONS (use these exact headers):\n"
                "1. Specs\n"
                "2. System Design\n"
                "3. File Structure\n"
                "4. Minimal Working Code\n"
                "5. Gaps (if any)\n"
                "\n"
                f"TASK:\n{task}\n"
                f"SELECTED_STACK:\n{selected_stack}\n"
                f"ENFORCED_SPECS:\n{final_specs}\n"
            ),
            model_override=SYNTHESIZER_MODEL,
        )
        if db.lower() != "none":
            needs_schema = "create table" not in response.lower()
            needs_conn = "database_url" not in response.lower() and "postgres" not in response.lower() and "sqlite" not in response.lower()
            if needs_schema or needs_conn:
                response = call_llm(
                    system_prompt="You are a senior full-stack engineer.",
                    user_prompt=(
                        "Your previous response missed required database details.\n"
                        "Return the same sections, but include:\n"
                        "- A minimal schema (CREATE TABLE)\n"
                        "- Connection/config example for the selected DB\n"
                        "Keep code minimal.\n"
                        f"TASK:\n{task}\n"
                        f"SELECTED_STACK:\n{selected_stack}\n"
                        f"ENFORCED_SPECS:\n{final_specs}\n"
                    ),
                    model_override=SYNTHESIZER_MODEL,
                )
        return response
