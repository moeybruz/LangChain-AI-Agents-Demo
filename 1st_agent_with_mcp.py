import os
import asyncio
from dotenv import load_dotenv
import sys
import warnings
warnings.filterwarnings("ignore", category=UserWarning)
load_dotenv()

# ─────────────────────────────────────────────
# STEP 1: Initialize the Model & Define Your Tools
# ─────────────────────────────────────────────


from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient




def extract_text(content) -> str:
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        return "".join(
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        )
    return str(content)


async def main() -> None:
    # model = init_chat_model("google_genai:gemini-3.5-flash", temperature=0)
    model = init_chat_model("google_genai:gemini-3.5-flash-lite", temperature=0)
    

    # ─────────────────────────────────────────
    # Connect to the MCP Server
    # ─────────────────────────────────────────

    current_dir = os.path.dirname(os.path.abspath(__file__))
    server_path = os.path.join(current_dir, "mcp_math_server.py")

    client = MultiServerMCPClient(
        {
            "math": {
                "command": sys.executable,
                "args": [server_path],
                "transport": "stdio",
            },
            # ── Example of MORE tools? Just add more servers! ──
            # No code changes to the agent logic needed.
            #
            # "github": {
            #     "command": "npx",
            #     "args": ["-y", "@modelcontextprotocol/server-github"],
            #     "transport": "stdio",
            #     "env": {"GITHUB_TOKEN": os.getenv("GITHUB_TOKEN")},
            # },
            #
            # "weather": {
            #     "url": "http://localhost:8000/mcp",
            #     "transport": "http",       # Remote server
            # },
        }
    )

    # ─────────────────────────────────────────
    # Discover Tools from the MCP Server
    # ─────────────────────────────────────────
    tools = await client.get_tools()

    print("=" * 55)
    print("  🔌 MCP Agent — Tools discovered from MCP Server")
    print("=" * 55)
    print(f"\n📋 Found {len(tools)} tools from MCP server:\n")
    for t in tools:
        print(f"  🔧 {t.name}: {t.description[:60]}...")
    print()

    # ─────────────────────────────────────────
    # STEP 2: Create the Agent
    # ─────────────────────────────────────────

    # agent = create_agent(model, tools=tools)
    agent = create_agent(
        model,
        tools=tools,
        system_prompt=(
            "Use the provided math tools when needed. "
            "If a tool returns an error or cannot complete a calculation, "
            "always explain the error clearly in your final response."
        ),
    )

    # ─────────────────────────────────────────
    # STEP 3: Run the Agent
    # ─────────────────────────────────────────

    async def run_agent(question: str) -> None:
        print(f"🧑 User: {question}")
        print("-" * 50)

        results = await agent.ainvoke(
            {"messages": [("user", question)]}
        )
        for msg in results["messages"]:
            if msg.type == "human":
                continue
            elif msg.type == "ai":
                if msg.tool_calls:
                    for tc in msg.tool_calls:
                        print(f"🤖 Agent thinks → calling: {tc['name']}({tc['args']})")
            elif msg.content:
                    print(f"🤖 Agent answer: {msg.content}")
            elif msg.type == "tool":
                # Extract clean result from MCP tool response
                content = msg.content
                # MCP returns structured content as a list of dicts
                # e.g. [{'type': 'text', 'text': '120.0', ...}]
                # Extract just the text value for clean display
                if isinstance(content, list):
                    texts = [item["text"] for item in content if isinstance(item, dict) and "text" in item]
                    content = ", ".join(texts) if texts else str(content)
                print(f"🔧 Tool result: {content}")

        print("-" * 55)
        print()

# ─────────────────────────────────────────
# STEP 4: Run tests
# Test the agent with some questions (add 15 second delay between each question to allow for tool calls to complete)
# ─────────────────────────────────────────
    await run_agent("What is 42 + 58?")
    await asyncio.sleep(10)

    await run_agent("What is 15 multiplied by 8, then divide by 3?")
    await asyncio.sleep(10)

    await run_agent(
        "I have a rectangle with width 12 and height 7. "
        "What is its area, and what is the square root of that area?"
    )
    await asyncio.sleep(10)

    await run_agent("What is 100 divided by 0?")


if __name__ == "__main__":
    asyncio.run(main())