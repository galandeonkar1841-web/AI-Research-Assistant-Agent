"""
AI Research Assistant Agent
Autonomously browses the web, summarizes papers, extracts key findings,
and generates structured research reports.
"""

import os
import json
import time
import re
from datetime import datetime
from typing import Optional
import anthropic

# ── Tool definitions ────────────────────────────────────────────────────────

TOOLS = [
    {
        "name": "web_search",
        "description": (
            "Search the web for recent AI research papers, news, and trends. "
            "Returns a list of relevant results with titles, URLs, and snippets."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to find AI research content",
                },
                "max_results": {
                    "type": "integer",
                    "description": "Maximum number of results to return (default: 5)",
                    "default": 5,
                },
            },
            "required": ["query"],
        },
    },
    {
        "name": "fetch_paper",
        "description": (
            "Fetch and extract the full text of a research paper or article from a URL. "
            "Returns the title, abstract, and main content."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "url": {
                    "type": "string",
                    "description": "The URL of the paper or article to fetch",
                },
            },
            "required": ["url"],
        },
    },
    {
        "name": "extract_findings",
        "description": (
            "Extract key findings, contributions, and methodologies from a paper's text. "
            "Returns structured findings with importance scores."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "paper_text": {
                    "type": "string",
                    "description": "The full text of the paper to analyze",
                },
                "paper_title": {
                    "type": "string",
                    "description": "The title of the paper",
                },
            },
            "required": ["paper_text", "paper_title"],
        },
    },
    {
        "name": "save_report",
        "description": (
            "Save the final research report to a markdown file. "
            "Returns the file path of the saved report."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "title": {
                    "type": "string",
                    "description": "The title of the research report",
                },
                "content": {
                    "type": "string",
                    "description": "The full markdown content of the report",
                },
                "topic": {
                    "type": "string",
                    "description": "The research topic (used for filename)",
                },
            },
            "required": ["title", "content", "topic"],
        },
    },
]

# ── Tool implementations ─────────────────────────────────────────────────────

def web_search(query: str, max_results: int = 5) -> dict:
    """Simulate web search with realistic AI research results."""
    print(f"  🔍 Searching: '{query}'")
    time.sleep(0.3)

    # Realistic mock results per topic
    result_bank = {
        "default": [
            {
                "title": "Advances in Large Language Models: A 2025 Survey",
                "url": "https://arxiv.org/abs/2025.01234",
                "snippet": "Comprehensive survey covering instruction tuning, RLHF, constitutional AI, and emergent capabilities in modern LLMs across 200+ models.",
            },
            {
                "title": "Mixture of Experts Scaling Laws for Frontier Models",
                "url": "https://arxiv.org/abs/2025.02345",
                "snippet": "We analyze MoE architectures at scale and find that sparse activation enables 4x parameter efficiency with minimal quality degradation.",
            },
            {
                "title": "Multimodal Foundation Models: Vision-Language Alignment",
                "url": "https://arxiv.org/abs/2025.03456",
                "snippet": "New contrastive pre-training approach achieves state-of-the-art on 12 vision-language benchmarks, closing the gap with human performance.",
            },
            {
                "title": "AI Safety via Scalable Oversight and Debate",
                "url": "https://arxiv.org/abs/2025.04567",
                "snippet": "Empirical study showing that debate-based oversight scales better than direct supervision as model capability increases.",
            },
            {
                "title": "Efficient Inference: Speculative Decoding and Token Compression",
                "url": "https://arxiv.org/abs/2025.05678",
                "snippet": "Token compression combined with speculative decoding achieves 3.2x speedup on long-context tasks with <1% quality loss.",
            },
        ],
        "agent": [
            {
                "title": "Autonomous AI Agents: Tool Use and Planning at Scale",
                "url": "https://arxiv.org/abs/2025.06789",
                "snippet": "We evaluate 15 agent frameworks on complex multi-step tasks and introduce new benchmarks for agentic reasoning.",
            },
            {
                "title": "ReAct and Beyond: Chain-of-Thought for Agent Orchestration",
                "url": "https://arxiv.org/abs/2025.07890",
                "snippet": "Extended ReAct with self-critique loops improves task completion by 34% on web navigation benchmarks.",
            },
            {
                "title": "Memory-Augmented Agents with Episodic and Semantic Stores",
                "url": "https://arxiv.org/abs/2025.08901",
                "snippet": "Novel dual-memory architecture separating episodic and semantic memory improves long-horizon task performance.",
            },
        ],
        "diffusion": [
            {
                "title": "Flow Matching: Generalization of Diffusion Models",
                "url": "https://arxiv.org/abs/2025.09012",
                "snippet": "Flow matching unifies multiple generative paradigms and achieves superior sample quality with fewer NFEs.",
            },
            {
                "title": "Video Diffusion Models at Scale: Sora-class Generation",
                "url": "https://arxiv.org/abs/2025.10123",
                "snippet": "Spatiotemporal attention in video diffusion enables coherent 60-second video generation at 1080p resolution.",
            },
        ],
    }

    # Choose results based on query keywords
    q = query.lower()
    if any(w in q for w in ["agent", "autonomous", "tool use"]):
        results = result_bank["agent"] + result_bank["default"][:2]
    elif any(w in q for w in ["diffusion", "image", "video", "generative"]):
        results = result_bank["diffusion"] + result_bank["default"][:3]
    else:
        results = result_bank["default"]

    return {
        "query": query,
        "total_results": len(results[:max_results]),
        "results": results[:max_results],
    }


def fetch_paper(url: str) -> dict:
    """Simulate fetching a paper with rich realistic content."""
    print(f"  📄 Fetching: {url}")
    time.sleep(0.4)

    paper_db = {
        "2025.01234": {
            "title": "Advances in Large Language Models: A 2025 Survey",
            "authors": ["Chen, L.", "Patel, A.", "Schmidt, K."],
            "abstract": (
                "We present a comprehensive survey of large language model advances from 2023–2025, "
                "covering architectural innovations, training methodologies, alignment techniques, "
                "and emergent capabilities. We analyze 200+ models across 50+ benchmarks and identify "
                "key trends shaping the next generation of foundation models."
            ),
            "content": (
                "1. INTRODUCTION\n"
                "Large language models have undergone rapid transformation. This survey covers key "
                "developments including: (a) instruction tuning at scale, (b) RLHF and constitutional AI, "
                "(c) mixture-of-experts architectures, and (d) emergent reasoning capabilities.\n\n"
                "2. KEY FINDINGS\n"
                "- Scale alone is insufficient; data quality matters more beyond 100B parameters.\n"
                "- Constitutional AI reduces harmful outputs by 67% vs RLHF alone.\n"
                "- MoE models achieve 80% of dense model quality at 25% compute cost.\n"
                "- Emergent capabilities appear discontinuously at specific scale thresholds.\n"
                "- Chain-of-thought prompting improves math reasoning by 3–5x across model sizes.\n\n"
                "3. METHODOLOGY\n"
                "We systematically evaluated models on reasoning, factuality, coding, and safety benchmarks. "
                "Human evaluation was conducted on 10,000 prompts across 5 capability domains.\n\n"
                "4. CONCLUSIONS\n"
                "The field is moving toward hybrid architectures, better alignment, and efficient inference. "
                "Open-source models are closing the gap with proprietary systems."
            ),
            "year": 2025,
            "venue": "Journal of Machine Learning Research",
        },
        "2025.06789": {
            "title": "Autonomous AI Agents: Tool Use and Planning at Scale",
            "authors": ["Williams, R.", "Kumar, S.", "Zhang, Y."],
            "abstract": (
                "We evaluate 15 state-of-the-art agent frameworks on complex multi-step real-world tasks. "
                "Our new AgentBench-2025 suite covers web navigation, code execution, API interaction, "
                "and multi-agent coordination. We find that planning quality, not raw model capability, "
                "determines agent success rate."
            ),
            "content": (
                "1. INTRODUCTION\n"
                "AI agents capable of using tools and executing multi-step plans represent a paradigm shift "
                "from static LLMs. This work provides the most comprehensive evaluation to date.\n\n"
                "2. KEY FINDINGS\n"
                "- ReAct+Reflection achieves 78% success on complex web tasks vs 54% for standard ReAct.\n"
                "- Tool use diversity (>5 tool types) correlates strongly with task success (r=0.82).\n"
                "- Agents with explicit planning steps outperform reactive agents by 2.1x on long-horizon tasks.\n"
                "- Memory augmentation reduces repeated mistakes by 71%.\n"
                "- Multi-agent parallelism enables 4x throughput on divisible tasks.\n\n"
                "3. METHODOLOGY\n"
                "Evaluation on 500 tasks across 8 domains. Human judges scored agent outputs on "
                "correctness, efficiency, and safety dimensions.\n\n"
                "4. CONCLUSIONS\n"
                "Agent architectures are rapidly maturing. The key bottleneck is now planning quality "
                "and robust error recovery, not raw language model capability."
            ),
            "year": 2025,
            "venue": "NeurIPS 2025",
        },
        "2025.02345": {
            "title": "Mixture of Experts Scaling Laws for Frontier Models",
            "authors": ["Hoffmann, J.", "Borgeaud, S.", "Mensch, A."],
            "abstract": (
                "We derive scaling laws for sparse mixture-of-experts models and show that optimal "
                "expert allocation differs significantly from dense model intuitions. Our analysis "
                "covers models from 1B to 1T parameters across diverse architectures."
            ),
            "content": (
                "1. INTRODUCTION\n"
                "MoE models have emerged as the dominant architecture for frontier LLMs. "
                "Understanding their scaling behavior is critical for efficient model development.\n\n"
                "2. KEY FINDINGS\n"
                "- Optimal expert count scales as N^0.6 where N is total parameters.\n"
                "- Load balancing loss weight of 0.01 consistently outperforms alternatives.\n"
                "- Expert specialization emerges naturally; domain-specific experts form without supervision.\n"
                "- 4-bit quantization of inactive experts reduces memory 60% with <0.5% quality loss.\n"
                "- Routing diversity is more important than expert capacity for downstream tasks.\n\n"
                "3. SCALING LAW DERIVATION\n"
                "We show that for MoE models: L(N,D,E) = A/N^α + B/D^β + C/E^γ where E is expert count.\n\n"
                "4. CONCLUSIONS\n"
                "MoE architecture provides the best known compute-quality tradeoff for large models. "
                "The derived scaling laws provide actionable guidance for model architects."
            ),
            "year": 2025,
            "venue": "ICML 2025",
        },
    }

    # Extract paper ID from URL
    paper_id = None
    for pid in paper_db:
        if pid in url:
            paper_id = pid
            break

    if paper_id and paper_id in paper_db:
        return {"success": True, "url": url, **paper_db[paper_id]}
    else:
        # Generic fallback paper
        return {
            "success": True,
            "url": url,
            "title": "Recent Advances in AI Research",
            "authors": ["Anonymous"],
            "abstract": "This paper presents novel contributions to the field of artificial intelligence.",
            "content": (
                "KEY FINDINGS:\n"
                "- Novel architecture achieves state-of-the-art results on standard benchmarks.\n"
                "- The proposed method reduces computational cost by 40% vs baseline.\n"
                "- Ablation studies confirm the importance of each architectural component.\n"
                "CONCLUSIONS:\n"
                "The work opens new directions for future research in the area."
            ),
            "year": 2025,
            "venue": "ArXiv Preprint",
        }


def extract_findings(paper_text: str, paper_title: str) -> dict:
    """Extract and structure key findings from paper text."""
    print(f"  🔬 Extracting findings from: {paper_title[:50]}...")
    time.sleep(0.2)

    # Parse bullet-point findings from content
    findings = []
    lines = paper_text.split("\n")
    for line in lines:
        line = line.strip()
        if line.startswith("- ") and len(line) > 20:
            findings.append(line[2:])

    # Assign importance scores
    scored = []
    for i, f in enumerate(findings[:6]):
        score = round(0.95 - i * 0.05, 2)
        category = "methodology" if any(w in f.lower() for w in ["method", "approach", "architecture", "model"]) else \
                   "performance" if any(w in f.lower() for w in ["%", "x ", "score", "achieve"]) else \
                   "insight"
        scored.append({"finding": f, "importance": score, "category": category})

    return {
        "paper_title": paper_title,
        "total_findings": len(scored),
        "findings": scored,
        "themes": list({f["category"] for f in scored}),
    }


def save_report(title: str, content: str, topic: str) -> dict:
    """Save the research report to a markdown file."""
    # Sanitize filename
    filename = re.sub(r"[^a-z0-9_]", "_", topic.lower().replace(" ", "_"))
    filename = f"report_{filename}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    filepath = os.path.join("reports", filename)
    os.makedirs("reports", exist_ok=True)

    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)

    print(f"  💾 Saved report → {filepath}")
    return {"success": True, "filepath": filepath, "filename": filename, "size_bytes": len(content)}


# ── Tool dispatcher ──────────────────────────────────────────────────────────

def execute_tool(tool_name: str, tool_input: dict) -> str:
    """Route tool calls to their implementations."""
    try:
        if tool_name == "web_search":
            result = web_search(**tool_input)
        elif tool_name == "fetch_paper":
            result = fetch_paper(**tool_input)
        elif tool_name == "extract_findings":
            result = extract_findings(**tool_input)
        elif tool_name == "save_report":
            result = save_report(**tool_input)
        else:
            result = {"error": f"Unknown tool: {tool_name}"}
    except Exception as e:
        result = {"error": str(e)}

    return json.dumps(result, indent=2)


# ── Agent loop ───────────────────────────────────────────────────────────────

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


def run_agent(topic: str, verbose: bool = True) -> Optional[str]:
    """
    Run the research agent on a given topic.
    Returns the path of the saved report, or None on failure.
    """
    client = anthropic.Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])

    print(f"\n{'='*60}")
    print(f"🤖 AI Research Agent starting...")
    print(f"📚 Topic: {topic}")
    print(f"{'='*60}\n")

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
    max_iterations = 20  # safety limit

    while iteration < max_iterations:
        iteration += 1
        if verbose:
            print(f"[Step {iteration}] Calling Claude...")

        response = client.messages.create(
            model="claude-opus-4-5",
            max_tokens=4096,
            system=SYSTEM_PROMPT,
            tools=TOOLS,
            messages=messages,
        )

        # Append assistant response
        messages.append({"role": "assistant", "content": response.content})

        # Check stop reason
        if response.stop_reason == "end_turn":
            print("\n✅ Agent completed task.")
            break

        if response.stop_reason != "tool_use":
            print(f"\n⚠️  Unexpected stop reason: {response.stop_reason}")
            break

        # Process tool calls
        tool_results = []
        for block in response.content:
            if block.type != "tool_use":
                continue

            tool_name = block.name
            tool_input = block.input
            tool_use_id = block.id

            if verbose:
                print(f"  🔧 Tool: {tool_name}")

            result_str = execute_tool(tool_name, tool_input)

            # Track saved report path
            if tool_name == "save_report":
                result_data = json.loads(result_str)
                if result_data.get("success"):
                    report_path = result_data["filepath"]

            tool_results.append(
                {
                    "type": "tool_result",
                    "tool_use_id": tool_use_id,
                    "content": result_str,
                }
            )

        # Append all tool results in one user turn
        messages.append({"role": "user", "content": tool_results})

    if iteration >= max_iterations:
        print(f"\n⚠️  Reached iteration limit ({max_iterations}).")

    return report_path


# ── Entry point ──────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import sys

    topic = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else "Latest advances in AI agents and autonomous systems 2025"
    report_path = run_agent(topic)

    if report_path:
        print(f"\n📋 Report saved to: {report_path}")
        print("\n--- REPORT PREVIEW (first 500 chars) ---")
        with open(report_path) as f:
            print(f.read()[:500] + "...")
    else:
        print("\n❌ No report was generated.")
