import asyncio
from agents.worker_agent import WorkerAgent
from config import MAX_CONCURRENT_WORKERS


class CoordinatorAgent:
    def __init__(self, memory, vector_memory):
        self.memory = memory
        self.vector_memory = vector_memory
        self.semaphore = asyncio.Semaphore(MAX_CONCURRENT_WORKERS)

    async def _run_limited(self, worker, task):
        async with self.semaphore:
            return await worker.run(task)

    async def execute(self):
        subtasks = self.memory.read("subtasks")

        workers = [
            WorkerAgent(
                name=f"Worker-{i}",
                memory=self.memory,
                vector_memory=self.vector_memory,
            )
            for i in range(len(subtasks))
        ]

        results = await asyncio.gather(
            *[
                self._run_limited(workers[i], subtasks[i])
                for i in range(len(subtasks))
            ]
        )

        self.memory.write("results", results)
        return results
