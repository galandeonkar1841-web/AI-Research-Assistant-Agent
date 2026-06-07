"""
Flask web server for AI Research Assistant Agent
Provides a clean UI to run the agent and view reports.
"""

import os
import json
import threading
import queue
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response, send_from_directory
from src.agent import run_agent, TOOLS, execute_tool
import anthropic

app = Flask(__name__, static_folder="static", template_folder="static")

# Thread-safe log queue for streaming updates to frontend
log_queues: dict[str, queue.Queue] = {}


# ── Routes ───────────────────────────────────────────────────────────────────

@app.route("/")
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/research", methods=["POST"])
def start_research():
    """Start a new research task in a background thread."""
    data = request.get_json()
    topic = data.get("topic", "").strip()
    if not topic:
        return jsonify({"error": "Topic is required"}), 400

    task_id = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    log_queues[task_id] = queue.Queue()

    thread = threading.Thread(
        target=_run_agent_with_logging,
        args=(task_id, topic),
        daemon=True,
    )
    thread.start()

    return jsonify({"task_id": task_id})


@app.route("/api/stream/<task_id>")
def stream_logs(task_id: str):
    """SSE endpoint to stream agent logs to the frontend."""
    q = log_queues.get(task_id)
    if not q:
        return jsonify({"error": "Task not found"}), 404

    def generate():
        while True:
            try:
                msg = q.get(timeout=60)
                yield f"data: {json.dumps(msg)}\n\n"
                if msg.get("type") == "done":
                    break
            except queue.Empty:
                yield "data: {\"type\": \"heartbeat\"}\n\n"

    return Response(generate(), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})


@app.route("/api/reports")
def list_reports():
    """List all saved reports."""
    reports_dir = "reports"
    os.makedirs(reports_dir, exist_ok=True)
    files = []
    for f in sorted(os.listdir(reports_dir), reverse=True):
        if f.endswith(".md"):
            path = os.path.join(reports_dir, f)
            stat = os.stat(path)
            files.append({
                "filename": f,
                "size": stat.st_size,
                "modified": datetime.fromtimestamp(stat.st_mtime).strftime("%Y-%m-%d %H:%M"),
            })
    return jsonify(files)


@app.route("/api/reports/<filename>")
def get_report(filename: str):
    """Return the content of a report."""
    safe = os.path.basename(filename)
    path = os.path.join("reports", safe)
    if not os.path.exists(path):
        return jsonify({"error": "Not found"}), 404
    with open(path, encoding="utf-8") as f:
        return jsonify({"filename": safe, "content": f.read()})


# ── Background agent runner ───────────────────────────────────────────────────

SYSTEM_PROMPT = """You are an expert AI Research Assistant Agent. Your mission is to:
1. Search the web for recent, relevant research papers and articles on the given topic
2. Fetch and read at least 2-3 papers in full
3. Extract key findings and contributions from each paper
4. Synthesize all findings into a comprehensive, well-structured research report
5. Save the final report using the save_report tool

Always use the tools in a logical sequence: search → fetch papers → extract findings → synthesize → save.
Be thorough: read multiple papers before writing the report.
The final report should be in clean Markdown with sections: Executive Summary, Key Findings, Paper Summaries, Emerging Trends, and Recommendations.
"""


def _run_agent_with_logging(task_id: str, topic: str):
    """Run the agent and push log events to the SSE queue."""
    q = log_queues[task_id]

    def log(msg_type: str, **kwargs):
        q.put({"type": msg_type, "ts": datetime.now().strftime("%H:%M:%S"), **kwargs})

    try:
        api_key = os.environ.get("ANTHROPIC_API_KEY")
        if not api_key:
            log("error", message="ANTHROPIC_API_KEY not set")
            log("done", success=False)
            return

        client = anthropic.Anthropic(api_key=api_key)
        log("status", message=f"Starting research on: {topic}")

        messages = [
            {
                "role": "user",
                "content": (
                    f"Research the following AI topic and generate a comprehensive report:\n\n"
                    f"**Topic:** {topic}\n\n"
                    f"Please search for recent papers, read them carefully, extract key findings, "
                    f"and produce a well-structured markdown report. Save it when done."
                ),
            }
        ]

        report_path = None
        iteration = 0

        while iteration < 20:
            iteration += 1
            log("thinking", message=f"Step {iteration}: Consulting Claude...")

            response = client.messages.create(
                model="claude-opus-4-5",
                max_tokens=4096,
                system=SYSTEM_PROMPT,
                tools=TOOLS,
                messages=messages,
            )

            messages.append({"role": "assistant", "content": response.content})

            # Emit any text blocks
            for block in response.content:
                if hasattr(block, "text") and block.text:
                    log("text", message=block.text[:300])

            if response.stop_reason == "end_turn":
                log("status", message="Agent completed research task ✓")
                break

            if response.stop_reason != "tool_use":
                break

            tool_results = []
            for block in response.content:
                if block.type != "tool_use":
                    continue

                log("tool", tool=block.name, input=str(block.input)[:100])

                result_str = execute_tool(block.name, block.input)
                result_data = json.loads(result_str)

                if block.name == "save_report" and result_data.get("success"):
                    report_path = result_data["filepath"]

                # Emit a friendly summary of the result
                summary = _summarise_result(block.name, result_data)
                log("result", tool=block.name, summary=summary)

                tool_results.append({
                    "type": "tool_result",
                    "tool_use_id": block.id,
                    "content": result_str,
                })

            messages.append({"role": "user", "content": tool_results})

        log("done", success=True, report_path=report_path)

    except Exception as exc:
        log("error", message=str(exc))
        log("done", success=False)


def _summarise_result(tool: str, data: dict) -> str:
    if tool == "web_search":
        n = data.get("total_results", 0)
        return f"Found {n} results for '{data.get('query', '')}'"
    if tool == "fetch_paper":
        return f"Fetched: {data.get('title', 'unknown')[:60]}"
    if tool == "extract_findings":
        n = data.get("total_findings", 0)
        return f"Extracted {n} findings from paper"
    if tool == "save_report":
        return f"Saved report → {data.get('filepath', '')}"
    return str(data)[:80]


if __name__ == "__main__":
    os.makedirs("reports", exist_ok=True)
    app.run(debug=True, port=5000, threaded=True)
