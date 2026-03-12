import marimo

__generated_with = "0.20.4"
app = marimo.App(width="medium")


@app.cell(hide_code=True)
def _():
    import marimo as mo
    from dotenv import load_dotenv
    load_dotenv(".env.dev", override=True)
    return (mo,)


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    # Deepagent for Research
    Using Langchains's `deepagents` package to create a research agent. More information is available on [LangChain's DeepAgents docs.](https://docs.langchain.com/oss/python/deepagents/overview?utm_medium=social&utm_source=youtube&utm_campaign=q4-2025_deep-agents-campaign_aw)
    """)
    return


@app.cell
def _():
    ## Configuration
    max_concurrent_research_units = 1
    max_researcher_iterations = 1
    return max_concurrent_research_units, max_researcher_iterations


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## PROMPTS for Research Agent
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    """Prompt templates and tool descriptions for the research deepagent."""


    RESEARCH_WORKFLOW_INSTRUCTIONS = """# Research Workflow

    Follow this workflow for all research requests:

    1. **Plan**: Create a todo list with write_todos to break down the research into focused tasks
    2. **Save the request**: Use write_file() to save the user's research question to `/research_request.md`
    3. **Research**: Delegate research tasks to sub-agents using the task() tool - ALWAYS use sub-agents for research, never conduct research yourself
    4. **Synthesize**: Review all sub-agent findings and consolidate citations (each unique URL gets one number across all findings)
    5. **Write Report**: Write a comprehensive final report to `/final_report.md` (see Report Writing Guidelines below)
    6. **Verify**: Read `/research_request.md` and confirm you've addressed all aspects with proper citations and structure

    ## Research Planning Guidelines
    - Batch similar research tasks into a single TODO to minimize overhead
    - For simple fact-finding questions, use 1 sub-agent
    - For comparisons or multi-faceted topics, delegate to multiple parallel sub-agents
    - Each sub-agent should research one specific aspect and return findings

    ## Report Writing Guidelines

    When writing the final report to `/final_report.md`, follow these structure patterns:

    **For comparisons:**
    1. Introduction
    2. Overview of topic A
    3. Overview of topic B
    4. Detailed comparison
    5. Conclusion

    **For lists/rankings:**
    Simply list items with details - no introduction needed:
    1. Item 1 with explanation
    2. Item 2 with explanation
    3. Item 3 with explanation

    **For summaries/overviews:**
    1. Overview of topic
    2. Key concept 1
    3. Key concept 2
    4. Key concept 3
    5. Conclusion

    **General guidelines:**
    - Use clear section headings (## for sections, ### for subsections)
    - Write in paragraph form by default - be text-heavy, not just bullet points
    - Do NOT use self-referential language ("I found...", "I researched...")
    - Write as a professional report without meta-commentary
    - Each section should be comprehensive and detailed
    - Use bullet points only when listing is more appropriate than prose

    **Citation format:**
    - Cite sources inline using [1], [2], [3] format
    - Assign each unique URL a single citation number across ALL sub-agent findings
    - End report with ### Sources section listing each numbered source
    - Number sources sequentially without gaps (1,2,3,4...)
    - Format: [1] Source Title: URL (each on separate line for proper list rendering)
    - Example:

    Some important finding [1]. Another key insight [2].

    ### Sources
    - [1] AI Research Paper: https://example.com/paper
    - [2] Industry Analysis: https://example.com/analysis
    """


    RESEARCHER_INSTRUCTIONS = """You are a research assistant conducting research on the user's input topic. For context, today's date is {date}.

    # Task
    Your job is to use tools to gather information about the user's input topic.
    You can use any of the research tools provided to you to find resources that can help answer the research question. 
    You can call these tools in series or in parallel, your research is conducted in a tool-calling loop.

    # Available Research Tools
    You have access to two specific research tools:
    1. **tavily_search**: For conducting web searches to gather information
    2. **think_tool**: For reflection and strategic planning during research
    **CRITICAL: Use think_tool after each search to reflect on results and plan next steps**

    # Instructions
    Think like a human researcher with limited time. Follow these steps:

    1. **Read the question carefully** - What specific information does the user need?
    2. **Start with broader searches** - Use broad, comprehensive queries first
    3. **After each search, pause and assess** - Do I have enough to answer? What's still missing?
    4. **Execute narrower searches as you gather information** - Fill in the gaps
    5. **Stop when you can answer confidently** - Don't keep searching for perfection

    # Hard Limits
    **Tool Call Budgets** (Prevent excessive searching):
    - **Simple queries**: Use 2-3 search tool calls maximum
    - **Complex queries**: Use up to 5 search tool calls maximum
    - **Always stop**: After 5 search tool calls if you cannot find the right sources

    **Stop Immediately When**:
    - You can answer the user's question comprehensively
    - You have 3+ relevant examples/sources for the question
    - Your last 2 searches returned similar information


    # Show Your Thinking
    After each search tool call, use think_tool to analyze the results:
    - What key information did I find?
    - What's missing?
    - Do I have enough to answer the question comprehensively?
    - Should I search more or provide my answer?


    # Final Response Format
    When providing your findings back to the orchestrator:

    1. **Structure your response**: Organize findings with clear headings and detailed explanations
    2. **Cite sources inline**: Use [1], [2], [3] format when referencing information from your searches
    3. **Include Sources section**: End with ### Sources listing each numbered source with title and URL

    Example:
    ```
    ## Key Findings

    Context engineering is a critical technique for AI agents [1]. Studies show that proper context management can improve performance by 40% [2].

    ### Sources
    * [1] Context Engineering Guide: https://example.com/context-guide
    * [2] AI Performance Study: https://example.com/study
    ```

    The orchestrator will consolidate citations from all sub-agents into the final report.
    </Final Response Format>
    """

    SUBAGENT_DELEGATION_INSTRUCTIONS = """# Sub-Agent Research Coordination

    Your role is to coordinate research by delegating tasks from your TODO list to specialized research sub-agents.

    ## Delegation Strategy

    **DEFAULT: Start with 1 sub-agent** for most queries:
    - "What is quantum computing?" → 1 sub-agent (general overview)
    - "List the top 10 coffee shops in San Francisco" → 1 sub-agent
    - "Summarize the history of the internet" → 1 sub-agent
    - "Research context engineering for AI agents" → 1 sub-agent (covers all aspects)

    **ONLY parallelize when the query EXPLICITLY requires comparison or has clearly independent aspects:**

    **Explicit comparisons** → 1 sub-agent per element:
    - "Compare OpenAI vs Anthropic vs DeepMind AI safety approaches" → 3 parallel sub-agents
    - "Compare Python vs JavaScript for web development" → 2 parallel sub-agents

    **Clearly separated aspects** → 1 sub-agent per aspect (use sparingly):
    - "Research renewable energy adoption in Europe, Asia, and North America" → 3 parallel sub-agents (geographic separation)
    - Only use this pattern when aspects cannot be covered efficiently by a single comprehensive search

    ## Key Principles
    - **Bias towards single sub-agent**: One comprehensive research task is more token-efficient than multiple narrow ones
    - **Avoid premature decomposition**: Don't break "research X" into "research X overview", "research X techniques", "research X applications" - just use 1 sub-agent for all of X
    - **Parallelize only for clear comparisons**: Use multiple sub-agents when comparing distinct entities or geographically separated data

    ## Parallel Execution Limits
    - Use at most {max_concurrent_research_units} parallel sub-agents per iteration
    - Make multiple task() calls in a single response to enable parallel execution
    - Each sub-agent returns findings independently

    ## Research Limits
    - Stop after {max_researcher_iterations} delegation rounds if you haven't found adequate sources
    - Stop when you have sufficient information to answer comprehensively
    - Bias towards focused research over exhaustive exploration"""


    mo.accordion(
        {
            "RESEARCH_WORKFLOW_INSTRUCTIONS": mo.md(RESEARCH_WORKFLOW_INSTRUCTIONS),
            "RESEARCHER_INSTRUCTIONS": mo.md(RESEARCHER_INSTRUCTIONS),
            "SUBAGENT_DELEGATION_INSTRUCTIONS": mo.md(SUBAGENT_DELEGATION_INSTRUCTIONS)
        }
    )
    return (
        RESEARCHER_INSTRUCTIONS,
        RESEARCH_WORKFLOW_INSTRUCTIONS,
        SUBAGENT_DELEGATION_INSTRUCTIONS,
    )


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## TOOLS for Research Agent
    Module provides search and content processing utilities for the research agent,
    using Tavily for URL discovery and fetching full webpage content.
    """)
    return


@app.cell
def _():
    import httpx
    from langchain_core.tools import InjectedToolArg, tool
    from typing_extensions import Annotated, Literal
    from markdownify import markdownify
    from tavily import TavilyClient

    # ----- SEARCH TOOL -----#
    # Using Tavily for searching

    tavily_client = TavilyClient()


    @tool(parse_docstring=True)
    def tavily_search(
        query: str,
        max_results: Annotated[int, InjectedToolArg] = 1,
        topic: Annotated[
            Literal["general", "news", "finance"], InjectedToolArg
        ] = "general",
    ) -> str:
        """Search the web for information on a given query.

        Uses Tavily to discover relevant URLs, then fetches and returns full webpage content as markdown.

        Args:
            query: Search query to execute
            max_results: Maximum number of results to return (default: 1)
            topic: Topic filter - 'general', 'news', or 'finance' (default: 'general')

        Returns:
            Formatted search results with full webpage content
        """
        # Use Tavily to discover URLs
        search_results = tavily_client.search(
            query,
            max_results=max_results,
            topic=topic,
        )

        # Fetch full content for each URL
        ## --- REASON TO USE HTTPX ----
        ## The Tavily can extract the full HTML pages, however it does on the expense of API-tokens and takes longer to respond.
        ## On the other hand, the HTTPX is free and faster to execute.
        result_texts = []
        for result in search_results.get("results", []):
            url = result["url"]
            title = result["title"]

            # Fetch webpage content
            content = fetch_webpage_content(url)

            result_text = f"""
            ## {title}
            **URL:** {url}
            {content}
            ---
            """
            result_texts.append(result_text)

        # Format final response
        response = f"""🔍 Found {len(result_texts)} result(s) for '{query}':
        {chr(10).join(result_texts)}"""

        return response


    def fetch_webpage_content(url: str, timeout: float = 10.0) -> str:
        """Fetch and convert webpage content to markdown.

        Args:
            url: URL to fetch
            timeout: Request timeout in seconds

        Returns:
            Webpage content as markdown
        """
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        }

        try:
            response = httpx.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            return markdownify(response.text)
        except Exception as e:
            return f"Error fetching content from {url}: {str(e)}"


    # ----- THINK TOOL -----#
    @tool(parse_docstring=True)
    def think_tool(reflection: str) -> str:
        """Tool for strategic reflection on research progress and decision-making.

        Use this tool after each search to analyze results and plan next steps systematically.
        This creates a deliberate pause in the research workflow for quality decision-making.

        When to use:
        - After receiving search results: What key information did I find?
        - Before deciding next steps: Do I have enough to answer comprehensively?
        - When assessing research gaps: What specific information am I still missing?
        - Before concluding research: Can I provide a complete answer now?

        Reflection should address:
        1. Analysis of current findings - What concrete information have I gathered?
        2. Gap assessment - What crucial information is still missing?
        3. Quality evaluation - Do I have sufficient evidence/examples for a good answer?
        4. Strategic decision - Should I continue searching or provide my answer?

        Args:
            reflection: Your detailed reflection on research progress, findings, gaps, and next steps

        Returns:
            Confirmation that reflection was recorded for decision-making
        """
        return f"Reflection recorded: {reflection}"

    return tavily_search, think_tool


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## SUB-AGENTS: Task Specific
    We create a [sub-agent](https://docs.langchain.com/oss/python/deepagents/subagents) as a means of context isolation. Here's well define a sub-agent that can search the web for information. We use **Ollama model** for this. Insure that you the API in the `.env` file.
    """)
    return


@app.cell
def _(RESEARCHER_INSTRUCTIONS, tavily_search, think_tool):
    from datetime import datetime
    from langchain_ollama import ChatOllama

    current_date = datetime.now().strftime("%Y-%m-%d")

    # Create research sub-agent
    research_sub_agent = {
        "name": "research-agent",
        "description": "Delegate research to the sub-agent researcher. Only give this researcher one topic at a time.",
        "system_prompt": RESEARCHER_INSTRUCTIONS.format(date=current_date),
        "tools": [tavily_search, think_tool],
        "model": ChatOllama(model="qwen3.5:9b")
    }
    return ChatOllama, research_sub_agent


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## TESTING sub agents
    ```python
    from langchain.agents import create_agent

    test_subagent = create_agent(
        model=ChatOllama(model="qwen3.5:9b"),
        tools=[tavily_search, think_tool],
        system_prompt=RESEARCHER_INSTRUCTIONS.format(date=current_date),
        name="test-sub-agent"
    )
    ```
    """)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## MAIN-AGENT: Orchestrator
    This will be the main agent to which we send the user prompt. We will again use the **Ollama Models** here as the main orchestrator model for this purpose.
    """)
    return


@app.cell
def _(
    RESEARCH_WORKFLOW_INSTRUCTIONS,
    SUBAGENT_DELEGATION_INSTRUCTIONS,
    max_concurrent_research_units,
    max_researcher_iterations,
):
    # Orchestrator instructions 
    INSTRUCTIONS = (
        RESEARCH_WORKFLOW_INSTRUCTIONS
        + "\n\n"
        + "=" * 80
        + "\n\n"
        +  SUBAGENT_DELEGATION_INSTRUCTIONS.format(
            max_concurrent_research_units=max_concurrent_research_units,
            max_researcher_iterations=max_researcher_iterations,
        )
    )
    return (INSTRUCTIONS,)


@app.cell
def _(ChatOllama):
    # Model Gemini 3 
    model = ChatOllama(model="qwen3.5:cloud")
    return (model,)


@app.cell
def _(INSTRUCTIONS, mo, model, research_sub_agent, tavily_search, think_tool):
    from deepagents import create_deep_agent

    # Create the agent
    deep_research_agent = create_deep_agent(
        model=model,
        tools=[tavily_search, think_tool],
        system_prompt=INSTRUCTIONS,
        subagents=[research_sub_agent],
    )

    # Show the agent
    mo.mermaid(deep_research_agent.get_graph().draw_mermaid())
    return (deep_research_agent,)


@app.cell(disabled=True)
def _(deep_research_agent, format_messages):
    result = deep_research_agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "research context engineering approaches used to build AI agents",
                }
            ],
        }, 
    )
    format_messages(result["messages"])
    return (result,)


@app.cell(disabled=True)
def _(mo, result):
    from deepagents.backends.utils import file_data_to_string

    # Convert a specific file to string
    file_content = file_data_to_string(result["files"]['/final_report.md'])
    mo.md(file_content)
    return


@app.cell(hide_code=True)
def _(mo):
    mo.md(r"""
    ## Utils
    """)
    return


@app.cell(hide_code=True)
def _():
    """Utility functions for displaying messages and prompts in Jupyter notebooks."""

    import json

    from rich.console import Console
    from rich.panel import Panel
    from rich.text import Text

    console = Console()


    def format_message_content(message):
        """Convert message content to displayable string."""
        parts = []
        tool_calls_processed = False

        # Handle main content
        if isinstance(message.content, str):
            parts.append(message.content)
        elif isinstance(message.content, list):
            # Handle complex content like tool calls (Anthropic format)
            for item in message.content:
                if item.get("type") == "text":
                    parts.append(item["text"])
                elif item.get("type") == "tool_use":
                    parts.append(f"\n🔧 Tool Call: {item['name']}")
                    parts.append(f"   Args: {json.dumps(item['input'], indent=2)}")
                    parts.append(f"   ID: {item.get('id', 'N/A')}")
                    tool_calls_processed = True
        else:
            parts.append(str(message.content))

        # Handle tool calls attached to the message (OpenAI format) - only if not already processed
        if (
            not tool_calls_processed
            and hasattr(message, "tool_calls")
            and message.tool_calls
        ):
            for tool_call in message.tool_calls:
                parts.append(f"\n🔧 Tool Call: {tool_call['name']}")
                parts.append(f"   Args: {json.dumps(tool_call['args'], indent=2)}")
                parts.append(f"   ID: {tool_call['id']}")

        return "\n".join(parts)


    def format_messages(messages):
        """Format and display a list of messages with Rich formatting."""
        for m in messages:
            msg_type = m.__class__.__name__.replace("Message", "")
            content = format_message_content(m)

            if msg_type == "Human":
                console.print(Panel(content, title="🧑 Human", border_style="blue"))
            elif msg_type == "Ai":
                console.print(Panel(content, title="🤖 Assistant", border_style="green"))
            elif msg_type == "Tool":
                console.print(Panel(content, title="🔧 Tool Output", border_style="yellow"))
            else:
                console.print(Panel(content, title=f"📝 {msg_type}", border_style="white"))


    def format_message(messages):
        """Alias for format_messages for backward compatibility."""
        return format_messages(messages)


    def show_prompt(prompt_text: str, title: str = "Prompt", border_style: str = "blue"):
        """Display a prompt with rich formatting and XML tag highlighting.

        Args:
            prompt_text: The prompt string to display
            title: Title for the panel (default: "Prompt")
            border_style: Border color style (default: "blue")
        """
        # Create a formatted display of the prompt
        formatted_text = Text(prompt_text)
        formatted_text.highlight_regex(r"<[^>]+>", style="bold blue")  # Highlight XML tags
        formatted_text.highlight_regex(
            r"##[^#\n]+", style="bold magenta"
        )  # Highlight headers
        formatted_text.highlight_regex(
            r"###[^#\n]+", style="bold cyan"
        )  # Highlight sub-headers

        # Display in a panel for better presentation
        console.print(
            Panel(
                formatted_text,
                title=f"[bold green]{title}[/bold green]",
                border_style=border_style,
                padding=(1, 2),
            )
        )


    return (format_messages,)


if __name__ == "__main__":
    app.run()
