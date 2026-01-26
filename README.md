# Blueprint AI

Spec-driven, multi-agent CLI tool that proposes full-stack options, lets you select a stack, enforces specs, and outputs design + minimal working code (plus file structure).

## Features
- Stack selection by number: backend, frontend, database, auth
- Spec-driven pipeline (tool proposal ? spec enforcement ? build)
- Optional API/UI for tool listing and runs

## Requirements
- Python 3.11+
- Ollama running locally (default backend)
- Ollama models:
  - `qwen2.5` (planner/synthesizer)
  - `deepseek-coder` (workers)

## Ollama Setup
Download Ollama from:
https://ollama.com/download

After installing Ollama on your machine and adding it to PATH, run:
```bash
ollama pull qwen2.5
ollama pull deepseek-coder
```

## Install
```bash
git clone https://github.com/sebasajeed/Blueprint-AI
cd Blueprint-AI
pip install -r requirements.txt
```

## CLI Usage
```bash
python main.py
```
You will be prompted to:
1) Enter a task
2) Select backend, frontend, database, and auth by number

## API Usage (optional UI)
Start the server:
```bash
uvicorn api:app --reload
```
Open:
```
http://127.0.0.1:8000/
```

## Config
Edit `config.py` to change model defaults and limits.
Disclaimer: The current configuration is optimized for best results; changing models or parameters may reduce output quality.

## Notes
- If you choose a database, outputs include a minimal schema + connection example.
- The mock backend is disabled by default.

## License
PolyForm Noncommercial 1.0.0. Noncommercial use is allowed; commercial use requires a paid license.
