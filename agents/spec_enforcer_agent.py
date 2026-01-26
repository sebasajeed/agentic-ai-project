import json

from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import PLANNER_MODEL


class SpecEnforcerAgent(BaseAgent):
    """
    Normalizes and enforces specs based on selected tools.
    """

    def run(self, task: str, tool_choice: str) -> dict:
        tool_spec = self.memory.read("tool_spec") or {}
        selected_stack = {}
        for part in tool_choice.split(";"):
            if "=" in part:
                k, v = part.split("=", 1)
                selected_stack[k.strip()] = v.strip()
        self.memory.write("selected_stack", selected_stack)
        result = call_llm(
            system_prompt="You are a rigorous requirements engineer.",
            user_prompt=(
                "Return a strict JSON object with keys: final_specs, constraints.\n"
                "- final_specs: list of concise, testable requirements\n"
                "- constraints: list of non-negotiable constraints\n"
                "Use the selected tool and the provided tool/spec proposal.\n"
                "The selected stack is authoritative and must be enforced exactly.\n"
                "If database is not None, require a minimal schema + connection details.\n"
                "Do NOT add authentication unless explicitly requested.\n"
                f"TASK:\n{task}\n"
                f"SELECTED_TOOL:\n{tool_choice}\n"
                f"SELECTED_STACK:\n{json.dumps(selected_stack)}\n"
                f"PROPOSED:\n{json.dumps(tool_spec)}\n"
            ),
            model_override=PLANNER_MODEL,
        )
        try:
            data = json.loads(result)
        except json.JSONDecodeError:
            data = {"final_specs": [], "constraints": [], "raw": result}
        self.memory.write("final_specs", data)
        return data
