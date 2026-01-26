import argparse
import asyncio
import sys

from memory.memory_store import MemoryStore
from memory.vector_memory import VectorMemory

from agents.tool_spec_agent import ToolSpecAgent
from agents.spec_enforcer_agent import SpecEnforcerAgent
from agents.builder_agent import BuilderAgent


# ==============================
# AGENTIC SYSTEM RUNNER
# ==============================

async def propose_tools(task: str) -> dict:
    # Shared memories
    memory = MemoryStore()
    vector_memory = VectorMemory()

    tool_spec_agent = ToolSpecAgent(
        name="ToolSpec",
        memory=memory,
        vector_memory=vector_memory,
    )
    return tool_spec_agent.run(task)


async def run_agentic_system(task: str, tool_choice: str | None = None) -> str:
    """
    Full agentic execution pipeline:
    1. Tool/spec agent proposes tools + specs
    2. User selects tool (optional) and specs are enforced
    3. Builder produces final output
    """

    # Shared memories
    memory = MemoryStore()
    vector_memory = VectorMemory()

    if not tool_choice:
        raise ValueError("tool_choice is required. Call propose_tools to get options.")

    # ---- Tool/spec proposal ----
    memory.write("task", task)
    tool_spec_agent = ToolSpecAgent(
        name="ToolSpec",
        memory=memory,
        vector_memory=vector_memory,
    )
    proposal = tool_spec_agent.run(task)

    # ---- Tool selection ----
    memory.write("tool_choice", tool_choice)

    # ---- Spec enforcement ----
    spec_enforcer = SpecEnforcerAgent(
        name="SpecEnforcer",
        memory=memory,
        vector_memory=vector_memory,
    )
    spec_enforcer.run(task, tool_choice)

    # ---- Builder ----
    builder = BuilderAgent(
        name="Builder",
        memory=memory,
        vector_memory=vector_memory,
    )
    final_output = builder.run(task)

    return final_output


async def run_system(task: str, tool_choice: str | None = None) -> str:
    return await run_agentic_system(task, tool_choice=tool_choice)


# ==============================
# CLI ENTRYPOINT
# ==============================

if __name__ == "__main__":
    print("Starting agentic system...\n")

    parser = argparse.ArgumentParser()
    parser.add_argument("task", nargs="?", help="Task to run")
    args = parser.parse_args()

    task = args.task
    if not task:
        task = input("Enter your task: ").strip()
        if not task:
            print("No task provided. Exiting.")
            sys.exit(1)

    proposal = asyncio.run(propose_tools(task))
    tools = proposal.get("tools") or []

    def _collect_options(field: str) -> list[str]:
        values = set()
        for t in tools:
            stack = t.get("stack") or {}
            val = stack.get(field)
            if val:
                values.add(val)
        return sorted(values)

    def _select_option(label: str, options: list[str], allow_empty: bool = False) -> str:
        if options:
            print(f"\nSelect {label}:")
            if label == "auth":
                print("- none")
                print("- auth key")
            else:
                for i, opt in enumerate(options, start=1):
                    print(f"{i}) {opt}")
        while True:
            prompt = f"{label} number"
            if label == "auth":
                prompt = "auth key"
            prompt += " (press Enter for none): "
            raw = input(prompt).strip()
            if allow_empty and not raw:
                return "None"
            if label == "auth":
                return raw
            if raw.isdigit():
                idx = int(raw) - 1
                if 0 <= idx < len(options):
                    return options[idx]
            print("Please enter a valid number from the list.")

    backends = _collect_options("backend")
    frontends = _collect_options("frontend")
    databases = _collect_options("database")
    auths = _collect_options("auth")

    backend = _select_option("backend", backends)
    frontend = _select_option("frontend", frontends)
    database = _select_option("database", databases)
    auth = _select_option("auth", auths, allow_empty=True)

    choice = f"backend={backend}; frontend={frontend}; database={database}; auth={auth}"
    final_result = asyncio.run(run_agentic_system(task, tool_choice=choice))

    print("FINAL OUTPUT:\n")
    print(final_result)
