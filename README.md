# 🤖 AI Research Assistant Agent

An autonomous agent that browses the web, reads research papers, extracts key findings, and generates structured reports — all powered by Claude with real tool use.

---

## 📁 Project Structure

```
ai-research-agent/
├── app.py                  # Flask web server + SSE streaming
├── requirements.txt        # Python dependencies
├── .env.example            # Environment variable template
├── src/
│   ├── __init__.py
│   └── agent.py            # Core agent loop + tool implementations
├── static/
│   └── index.html          # Single-page UI (no build step)
└── reports/                # Auto-created; saved .md reports appear here
```

---

## 🚀 How to Run — Step by Step

### Step 1 — Prerequisites

Make sure you have:
- Python 3.10 or higher
- An [Anthropic API key](https://console.anthropic.com/)

Check your Python version:
```bash
python --version
```

---

### Step 2 — Go into the project folder

```bash
cd ai-research-agent
```

---

### Step 3 — Create a virtual environment

```bash
python -m venv venv
```

Activate it:

**macOS / Linux:**
```bash
source venv/bin/activate
```

**Windows (CMD):**
```bash
venv\Scripts\activate.bat
```

**Windows (PowerShell):**
```bash
venv\Scripts\Activate.ps1
```

---

### Step 4 — Install dependencies

```bash
pip install -r requirements.txt
```

This installs:
- `anthropic` — Claude SDK for tool use / agentic calls
- `flask` — lightweight web server for the UI

---

### Step 5 — Set your API key

Copy the example env file:
```bash
cp .env.example .env
```

Open `.env` and replace the placeholder:
```
ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

Then export it to your shell:

**macOS / Linux:**
```bash
export ANTHROPIC_API_KEY=$(grep ANTHROPIC_API_KEY .env | cut -d= -f2)
```

**Windows (CMD):**
```bash
set ANTHROPIC_API_KEY=sk-ant-your-actual-key-here
```

**Windows (PowerShell):**
```powershell
$env:ANTHROPIC_API_KEY="sk-ant-your-actual-key-here"
```

---

### Step 6A — Run the Web UI (Recommended)

```bash
python app.py
```

Then open your browser at:
```
http://localhost:5000
```

You'll see a split-pane interface:
- **Left sidebar** — enter a topic, pick a preset, click Run
- **Top right** — live agent activity log (streams in real-time)
- **Bottom right** — rendered markdown report viewer

---

### Step 6B — Run from the Terminal (CLI mode)

```bash
python -m src.agent "Latest advances in AI agents and autonomous systems 2025"
```

Or using the script directly:
```bash
python src/agent.py "Mixture of experts LLM architectures"
```

The agent will:
1. Search the web for papers
2. Fetch and read 2–3 papers
3. Extract key findings
4. Write a structured report
5. Save it to `reports/report_*.md`

---

## 🔧 How the Agent Works

```
User Prompt
     │
     ▼
┌─────────────────────┐
│  Claude (Orchestrator)│  ← sees all tools, decides what to call
└─────────────────────┘
     │ tool_use
     ▼
┌──────────────────────────────────────────────┐
│  Tools                                        │
│  ┌──────────────┐  ┌──────────────────────┐  │
│  │  web_search  │  │    fetch_paper       │  │
│  └──────────────┘  └──────────────────────┘  │
│  ┌───────────────────┐  ┌───────────────┐    │
│  │ extract_findings  │  │  save_report  │    │
│  └───────────────────┘  └───────────────┘    │
└──────────────────────────────────────────────┘
     │ tool_result
     ▼
Claude synthesizes findings → writes report → calls save_report → done
```

The agent uses Claude's **tool use** (function calling) in a loop:
- Claude decides which tool to call and with what arguments
- The Python code executes the tool and returns results
- Claude receives the results and decides the next step
- Loop continues until Claude calls `save_report` and returns `end_turn`

---

## 📋 Sample Report Topics

- `AI agents and autonomous systems 2025`
- `Mixture of experts LLM architectures`
- `Multimodal vision language models`
- `AI safety and alignment techniques`
- `Diffusion models for video generation`
- `Efficient inference and model compression`
- `Retrieval augmented generation advances`

---

## 🛠 Extending the Agent

To add a real web search tool, replace `web_search()` in `src/agent.py` with:

```python
import requests

def web_search(query: str, max_results: int = 5) -> dict:
    # Use SerpAPI, Brave Search, or Tavily
    response = requests.get(
        "https://api.tavily.com/search",
        json={"api_key": os.environ["TAVILY_KEY"], "query": query, "max_results": max_results}
    )
    return response.json()
```

To add a real paper fetcher, replace `fetch_paper()` with:

```python
from newspaper import Article

def fetch_paper(url: str) -> dict:
    article = Article(url)
    article.download()
    article.parse()
    return {"title": article.title, "content": article.text, "url": url}
```

---

## 📦 Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| anthropic | ≥0.40.0 | Claude API + tool use |
| flask | ≥3.0.0 | Web server + SSE streaming |

No frontend build step required — the UI is a single HTML file.
