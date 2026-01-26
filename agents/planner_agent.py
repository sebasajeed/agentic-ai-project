from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import PLANNER_MODEL

class PlannerAgent(BaseAgent):
    def run(self, task: str):
        result = call_llm(
            "You are a senior system designer.",
            (
                "Break the task into numbered subtasks. Each subtask must be specific to the task "
                "and include spec-driven expectations (inputs, outputs, constraints) plus minimal implementation notes. "
                "Do NOT introduce microservices, authentication, or unrelated infrastructure unless explicitly asked.\n"
                f"TASK:\n{task}\n"
                "REQUIRED SUBTASKS:\n"
                "1) Backend API (Python)\n"
                "2) Frontend UI (Node.js) with actual user interface (not a proxy server)\n"
                "3) Integration contract (request/response)\n"
            ),
            model_override=PLANNER_MODEL,
        )
        subtasks = [l for l in result.split("\n") if l.strip() and l[0].isdigit()]
        self.memory.write("subtasks", subtasks)
        return subtasks
