from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import MAX_RETRIES
from config import WORKER_MODEL

class WorkerAgent(BaseAgent):
    async def run(self, subtask: str):
        task = self.memory.read("task") or ""
        for _ in range(MAX_RETRIES + 1):
            result = call_llm(
                "You are a senior software engineer.",
                (
                    "Execute this subtask and return:\n"
                    "SPEC: clear, testable requirements (inputs, outputs, constraints)\n"
                    "DESIGN: brief design notes tied to the spec\n"
                    "CODE: minimal working code snippets that satisfy the spec\n"
                    "Do NOT invent microservices, auth, or unrelated infrastructure.\n"
                    "If the overall task mentions both frontend and backend, include both in code.\n"
                    "Frontend must be a real UI (HTML/JS or React), not just a proxy server.\n"
                    "Echo the task context briefly so it stays on-topic.\n"
                    f"TASK:\n{task}\n"
                    f"SUBTASK:\n{subtask}"
                ),
                model_override=WORKER_MODEL,
            )

            critique = call_llm(
                "You are a critique AI.",
                f"Review this output:\n{result}\nReturn PASS or FAIL."
            )

            if critique == "PASS":
                self.vector_memory.add(result)
                return result

        return result
