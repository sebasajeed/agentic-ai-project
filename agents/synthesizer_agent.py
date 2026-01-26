from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import SYNTHESIZER_MODEL


class SynthesizerAgent(BaseAgent):
    """
    Combines worker outputs into a concise design + minimal code response.
    This agent is responsible ONLY for synthesis, not teaching.
    """

    def run(self, results: list[str]) -> str:
        # Join worker outputs into a single context block
        joined_results = "\n".join(results)
        task = self.memory.read("task") or ""

        return call_llm(
            system_prompt="You are a senior software architect.",
            user_prompt=f"""
Using ONLY the information below, produce a concise response.

STRICT RULES:
- Do NOT write a tutorial
- Do NOT explain how to install frameworks
- Do NOT include step-by-step guides
- Do NOT include shell commands
- Keep code minimal and focused
- Avoid authentication unless explicitly requested
- Be concise and professional

REQUIRED SECTIONS (use these exact headers):
1. Specs
2. System Design
3. Minimal Working Code
4. Coverage Checklist
5. Gaps (if any)

CONSTRAINTS:
- Stay specific to the task; no generic microservices unless explicitly requested.
- If the task asks for Python backend + Node.js frontend, include both and name the integration contract.
- Frontend must be a real UI (HTML/JS or React), not a proxy server.

TASK:
{task}

INPUTS FROM WORKER AGENTS:
{joined_results}
"""
        ,
            model_override=SYNTHESIZER_MODEL,
        )
