from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
from main import run_system

app = FastAPI()

class TaskRequest(BaseModel):
    task: str
    tool_choice: Optional[str] = None
    backend: Optional[str] = None
    frontend: Optional[str] = None
    database: Optional[str] = None
    auth: Optional[str] = None


class ProposeRequest(BaseModel):
    task: str

@app.get("/", response_class=HTMLResponse)
async def index():
    return """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <title>Agentic LRM Console</title>
    <style>
      @import url("https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;600;700&family=Spectral:wght@500;700&display=swap");

      :root {
        --bg: #0f1114;
        --panel: #171a1f;
        --accent: #ff7a59;
        --accent-2: #6fd3ff;
        --text: #e8edf2;
        --muted: #9aa4af;
      }

      * { box-sizing: border-box; }
      body {
        margin: 0;
        font-family: "Space Grotesk", "Segoe UI", sans-serif;
        color: var(--text);
        min-height: 100vh;
        background:
          radial-gradient(800px 400px at 10% 0%, rgba(111,211,255,0.15), transparent 60%),
          radial-gradient(600px 300px at 90% 10%, rgba(255,122,89,0.18), transparent 60%),
          linear-gradient(180deg, #0b0d10, #0f1114 35%, #0f1114);
      }
      .wrap {
        max-width: 960px;
        margin: 0 auto;
        padding: 48px 20px 80px;
      }
      header {
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        margin-bottom: 28px;
      }
      h1 {
        font-family: "Spectral", serif;
        font-size: 32px;
        margin: 0;
        letter-spacing: 0.5px;
      }
      .tag {
        color: var(--muted);
        font-size: 14px;
      }
      .panel {
        background: var(--panel);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 18px;
        padding: 20px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.35);
        animation: float-in 600ms ease-out;
      }
      textarea, input {
        width: 100%;
        min-height: 140px;
        background: #0e1116;
        color: var(--text);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 12px;
        padding: 14px;
        font-size: 16px;
        resize: vertical;
        outline: none;
      }
      input {
        min-height: 0;
        margin-top: 12px;
      }
      .actions {
        display: flex;
        align-items: center;
        gap: 12px;
        margin-top: 14px;
      }
      button {
        background: linear-gradient(135deg, var(--accent), #ffb199);
        color: #101216;
        border: none;
        border-radius: 999px;
        padding: 10px 18px;
        font-weight: 700;
        cursor: pointer;
        transition: transform 120ms ease, box-shadow 120ms ease;
      }
      button:hover {
        transform: translateY(-1px);
        box-shadow: 0 8px 20px rgba(255,122,89,0.35);
      }
      .output {
        margin-top: 22px;
        white-space: pre-wrap;
        background: #0b0e12;
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 12px;
        padding: 16px;
        font-size: 15px;
        line-height: 1.5;
        max-height: 420px;
        overflow: auto;
      }
      .pulse {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        color: var(--muted);
        font-size: 13px;
      }
      .dot {
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: var(--accent-2);
        box-shadow: 0 0 10px rgba(111,211,255,0.8);
        animation: ping 1.2s ease-in-out infinite;
      }
      @keyframes float-in {
        from { transform: translateY(8px); opacity: 0; }
        to { transform: translateY(0); opacity: 1; }
      }
      @keyframes ping {
        0%, 100% { transform: scale(1); opacity: 0.7; }
        50% { transform: scale(1.6); opacity: 1; }
      }
    </style>
  </head>
  <body>
    <div class="wrap">
      <header>
        <div>
          <h1>Agentic LRM Console</h1>
          <div class="tag">Orchestrated planner → workers → synthesizer</div>
        </div>
        <div class="pulse"><span class="dot"></span>Local Ollama</div>
      </header>
      <div class="panel">
        <textarea id="task" placeholder="Describe the system you want designed..."></textarea>
        <div class="actions">
          <button id="propose">Get tool list</button>
          <button id="run">Run task</button>
          <div class="tag" id="status"></div>
        </div>
        <div class="output" id="tools"></div>
        <input id="backend" placeholder="Select backend (number)" inputmode="numeric" />
        <input id="frontend" placeholder="Select frontend (number)" inputmode="numeric" />
        <input id="database" placeholder="Select database (number)" inputmode="numeric" />
        <input id="auth" placeholder="Select auth (number, optional)" inputmode="numeric" />
        <input id="toolChoice" placeholder="Or paste stack id/name" />
        <div class="output" id="output"></div>
      </div>
    </div>
    <script>
      const proposeBtn = document.getElementById("propose");
      const runBtn = document.getElementById("run");
      const toolsBox = document.getElementById("tools");
      let backendOptions = [];
      let frontendOptions = [];
      let databaseOptions = [];
      let authOptions = [];

      function formatList(label, items) {
        if (!items.length) return `${label}: (none)`;
        return `${label}:\n` + items.map((v, i) => `${i + 1}) ${v}`).join("\n");
      }

      function mapNumber(value, options) {
        if (!value) return null;
        if (/^\\d+$/.test(value)) {
          const idx = parseInt(value, 10) - 1;
          return options[idx] || null;
        }
        return value;
      }
      const output = document.getElementById("output");
      const status = document.getElementById("status");
      proposeBtn.addEventListener("click", async () => {
        const task = document.getElementById("task").value.trim();
        if (!task) {
          status.textContent = "Please enter a task.";
          return;
        }
        status.textContent = "Proposing tools...";
        toolsBox.textContent = "";
        try {
          const res = await fetch("/propose", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ task }),
          });
          const data = await res.json();
          const tools = (data.proposal && data.proposal.tools) || [];
          if (!tools.length) {
            toolsBox.textContent = "No tools proposed.";
          } else {
            const stacks = tools.map(t => t.stack || {});
            backendOptions = [...new Set(stacks.map(s => s.backend).filter(Boolean))];
            frontendOptions = [...new Set(stacks.map(s => s.frontend).filter(Boolean))];
            databaseOptions = [...new Set(stacks.map(s => s.database).filter(Boolean))];
            authOptions = [...new Set(stacks.map(s => s.auth).filter(Boolean))];

            const toolLines = tools.map(t => {
              const label = `${t.id || t.name}: ${t.name || ""} ${t.reason ? "- " + t.reason : ""}`;
              const stack = t.stack ? `\n  stack: ${JSON.stringify(t.stack)}` : "";
              return `${label}${stack}`;
            });

            toolsBox.textContent = [
              "Stacks:",
              toolLines.join("\n"),
              "",
              formatList("Backends", backendOptions),
              "",
              formatList("Frontends", frontendOptions),
              "",
              formatList("Databases", databaseOptions),
              "",
              formatList("Auth", authOptions),
            ].join("\n");
          }
          status.textContent = "Tool list ready.";
        } catch (err) {
          status.textContent = "Error proposing tools.";
          toolsBox.textContent = String(err);
        }
      });

      runBtn.addEventListener("click", async () => {
        const task = document.getElementById("task").value.trim();
        const toolChoice = document.getElementById("toolChoice").value.trim();
        const backend = mapNumber(document.getElementById("backend").value.trim(), backendOptions);
        const frontend = mapNumber(document.getElementById("frontend").value.trim(), frontendOptions);
        const database = mapNumber(document.getElementById("database").value.trim(), databaseOptions);
        const auth = mapNumber(document.getElementById("auth").value.trim(), authOptions);
        if (!task) {
          status.textContent = "Please enter a task.";
          return;
        }
        status.textContent = "Running...";
        output.textContent = "";
        try {
          const res = await fetch("/run", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
              task,
              tool_choice: toolChoice || null,
              backend: backend || null,
              frontend: frontend || null,
              database: database || null,
              auth: auth || null,
            }),
          });
          const data = await res.json();
          if (data.error) {
            output.textContent = data.error;
          } else {
            output.textContent = data.result || "No result returned.";
          }
          status.textContent = "Done.";
        } catch (err) {
          status.textContent = "Error running task.";
          output.textContent = String(err);
        }
      });
    </script>
  </body>
</html>
"""

@app.post("/run")
async def run_task(req: TaskRequest):
    tool_choice = req.tool_choice
    if not tool_choice:
        if req.backend or req.frontend or req.database or req.auth:
            backend = req.backend or "None"
            frontend = req.frontend or "None"
            database = req.database or "None"
            auth = req.auth or "None"
            tool_choice = f"backend={backend}; frontend={frontend}; database={database}; auth={auth}"
        else:
            return {"error": "tool_choice is required. Call /propose to get options or provide backend/frontend/database/auth."}
    result = await run_system(req.task, tool_choice=tool_choice)
    return {"result": result}


@app.post("/propose")
async def propose_tools(req: ProposeRequest):
    from main import propose_tools as propose
    proposal = await propose(req.task)
    return {"proposal": proposal}
