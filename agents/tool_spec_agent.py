import json

from agents.base_agent import BaseAgent
from utils.llm import call_llm
from config import PLANNER_MODEL


class ToolSpecAgent(BaseAgent):
    """
    Proposes full-stack options and derives initial specs from the user task.
    """

    def run(self, task: str) -> dict:
        result = call_llm(
            system_prompt="You are a senior systems designer.",
            user_prompt=(
                "Return a strict JSON object with keys: tools, specs, assumptions.\n"
                "- tools: list of full-stack options as {id, name, reason, stack}\n"
                "  - stack should be {frontend, backend, database, auth}\n"
                "  - Always include at least 3 distinct stack options so the user can choose.\n"
                "- specs: list of concise, testable requirements\n"
                "- assumptions: list of brief assumptions\n"
                "Respect the task constraints exactly (e.g., Python backend, React frontend, no auth, Postgres).\n"
                "Do NOT add authentication unless explicitly requested.\n"
                f"TASK:\n{task}\n"
            ),
            model_override=PLANNER_MODEL,
        )
        try:
            data = json.loads(result)
        except json.JSONDecodeError:
            data = {"tools": [], "specs": [], "assumptions": [], "raw": result}
        tools = data.get("tools") or []
        if not tools:
            data["tools"] = [
                # Python
                {
                    "id": "py-flask-html",
                    "name": "Python Flask + HTML/JS",
                    "reason": "Fastest minimal stack for small apps.",
                    "stack": {"frontend": "HTML/JS", "backend": "Python Flask", "database": "None", "auth": "None"},
                },
                {
                    "id": "py-fastapi-react",
                    "name": "Python FastAPI + React",
                    "reason": "Typed API + modern UI.",
                    "stack": {"frontend": "React", "backend": "Python FastAPI", "database": "PostgreSQL", "auth": "None"},
                },
                {
                    "id": "py-fastapi-next",
                    "name": "Python FastAPI + Next.js",
                    "reason": "API + SSR/SEO-friendly UI.",
                    "stack": {"frontend": "Next.js", "backend": "Python FastAPI", "database": "PostgreSQL", "auth": "None"},
                },
                # Node/TS
                {
                    "id": "node-express-react",
                    "name": "Node Express + React",
                    "reason": "Full JS stack.",
                    "stack": {"frontend": "React", "backend": "Node Express", "database": "PostgreSQL", "auth": "None"},
                },
                {
                    "id": "node-nest-vue",
                    "name": "Node NestJS + Vue",
                    "reason": "Structured backend + reactive UI.",
                    "stack": {"frontend": "Vue", "backend": "Node NestJS", "database": "PostgreSQL", "auth": "None"},
                },
                {
                    "id": "node-express-svelte",
                    "name": "Node Express + Svelte",
                    "reason": "Minimal JS UI + simple API.",
                    "stack": {"frontend": "Svelte", "backend": "Node Express", "database": "SQLite", "auth": "None"},
                },
                # Go
                {
                    "id": "go-fiber-react",
                    "name": "Go Fiber + React",
                    "reason": "High performance API + popular UI.",
                    "stack": {"frontend": "React", "backend": "Go Fiber", "database": "PostgreSQL", "auth": "None"},
                },
                # Rust
                {
                    "id": "rust-axum-react",
                    "name": "Rust Axum + React",
                    "reason": "Safety + modern UI.",
                    "stack": {"frontend": "React", "backend": "Rust Axum", "database": "PostgreSQL", "auth": "None"},
                },
                # Java
                {
                    "id": "java-spring-react",
                    "name": "Java Spring Boot + React",
                    "reason": "Enterprise-friendly backend + UI.",
                    "stack": {"frontend": "React", "backend": "Java Spring Boot", "database": "PostgreSQL", "auth": "None"},
                },
                # C#
                {
                    "id": "dotnet-aspnet-react",
                    "name": "ASP.NET Core + React",
                    "reason": "Robust backend + UI.",
                    "stack": {"frontend": "React", "backend": "ASP.NET Core", "database": "PostgreSQL", "auth": "None"},
                },
            ]
        self.memory.write("tool_spec", data)
        return data
