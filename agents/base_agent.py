class BaseAgent:
    def __init__(self, name, memory, vector_memory):
        self.name = name
        self.memory = memory
        self.vector_memory = vector_memory
