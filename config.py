# ==============================
# LLM BACKEND CONFIGURATION
# ==============================

LLM_BACKEND = "ollama"

# Use the lighter, faster model
OLLAMA_MODEL = "qwen2.5"

# Optional model overrides by role
PLANNER_MODEL = OLLAMA_MODEL
WORKER_MODEL = "deepseek-coder"
SYNTHESIZER_MODEL = OLLAMA_MODEL

# Ollama API endpoint (WSL exposes this automatically)
OLLAMA_URL = "http://localhost:11434/api/generate"


# ==============================
# GENERATION PARAMETERS
# ==============================

# Higher output for fuller responses
MAX_TOKENS = 1600
TEMPERATURE = 0.2


# ==============================
# AGENT BEHAVIOR
# ==============================

# Retry count for worker self-critique
MAX_RETRIES = 1

# Vector memory retrieval size (not heavy)
VECTOR_TOP_K = 3

# Limit concurrent workers to reduce local load
MAX_CONCURRENT_WORKERS = 1
