import os
from anthropic import Anthropic
from tavily import TavilyClient
from dotenv import load_dotenv

load_dotenv()

claude = Anthropic()
tavily = TavilyClient(api_key=os.getenv("TAVILY_API_KEY"))

tools = [
    {
        "name": "web_search",
        "description": (
            "Search the web for current, factual information. "
            "Use this when the question requires recent data, "
            "specific facts, or anything you're not certain about."
        ),
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "The search query to look up"
                },
                "num_results": {
                    "type": "integer",
                    "description": "Number of results to return (default 5, max 10)",
                    "default": 5
                }
            },
            "required": ["query"]
        }
    }
]


def execute_tool(tool_name, tool_input):
    if tool_name == "web_search":
        query = tool_input["query"]
        num_results = tool_input.get("num_results", 5)
        print(f"\n🔍 Searching: '{query}'...")
        response = tavily.search(
            query=query,
            max_results=num_results,
            include_answer=True
        )
        formatted = []
        for i, result in enumerate(response["results"], 1):
            formatted.append(
                f"[Source {i}] {result['title']}\n"
                f"URL: {result['url']}\n"
                f"Content: {result['content']}\n"
            )
        return "\n---\n".join(formatted)
    return f"Unknown tool: {tool_name}"


def run_research_agent(question):
    print(f"\n📋 Question: {question}")
    print("=" * 60)

    messages = [{"role": "user", "content": question}]

    system_prompt = """You are a research assistant with access to a web search tool.

When answering questions:
1. Search the web for current, accurate information
2. You may search multiple times with different queries if needed
3. Synthesize information from multiple sources
4. Always cite your sources by referencing which source the info came from
5. Be clear about what you found vs. what you already knew

Be thorough but concise in your final answer."""

    while True:
        response = claude.messages.create(
            model="claude-opus-4-5",
            max_tokens=4096,
            system=system_prompt,
            tools=tools,
            messages=messages
        )

        messages.append({"role": "assistant", "content": response.content})

        if response.stop_reason == "end_turn":
            for block in response.content:
                if hasattr(block, "text"):
                    return block.text

        elif response.stop_reason == "tool_use":
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":
                    result = execute_tool(block.name, block.input)
                    tool_results.append({
                        "type": "tool_result",
                        "tool_use_id": block.id,
                        "content": result
                    })
            messages.append({"role": "user", "content": tool_results})

        else:
            return f"Agent stopped unexpectedly: {response.stop_reason}"