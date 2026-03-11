# Deep-Research Agent

A multi-agent research system built with **LangGraph** and **Ollama**. This project uses an orchestrator-worker architecture to autonomously perform comprehensive web research, synthesize findings, and generate detailed reports with full citations.

### Project Summary
- **Orchestration**: Uses a hierarchical agent structure where a main orchestrator plans tasks and delegates to specialized research sub-agents.
- **Web Research**: Integrates Tavily for search discovery and custom HTTP fetching logic to extract and convert webpage content into Markdown.
- **Strategic Reasoning**: Employs a "think-tool" to force agents to reflect on search results, identify gaps, and optimize subsequent queries.
- **Output**: Automatically generates structured reports (`final_report.md`) based on user-defined research requests.

### File Structure
```text
/home/tanay/projects/Deep-Research/
├── agent.py                # Main agent logic, prompts, and tool definitions
├── langgraph.json          # LangGraph CLI configuration and graph entry points
├── pyproject.toml          # Project dependencies (LangGraph, Marimo, Ollama)
├── uv.lock                 # Dependency lock file
├── .env.dev                # Environment variables (Tavily API keys, etc.)
├── LICENSE                 # Project license
├── README.md               # Project documentation
├── notebooks/              # Interactive research and testing
│   └── notebook.py         # Marimo notebook for experimentation
└── .langgraph_api/         # Persistent state for LangGraph checkpoints
```
