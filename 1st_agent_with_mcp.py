import asyncio
import os
import sys
import warnings

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_mcp_adapters.client import MultiServerMCPClient

warnings.filterwarnings("ignore", category=UserWarning)
load_dotenv()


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
    current_dir = os.path.dirname(os.path.abspath(__file__))
    server_path = os.path.join(current_dir, "mcp_math_server.py")

    client = MultiServerMCPClient(
        {
            "math": {
                "command": sys.executable,
                "args": [server_path],
                "transport": "stdio",
            }
        }
    )

    tools = await client.get_tools()

    print("=" * 55)
    print("  MCP Agent — Tools discovered from MCP Server")
    print("=" * 55)
    print(f"\nFound {len(tools)} tools from MCP server:\n")
    for t in tools:
        print(f"  - {t.name}: {t.description[:60]}...")
    print()

    agent = create_agent(model, tools=tools)

    async def run_agent(question: str) -> None:
        print(f"Question: {question}")
        results = await agent.ainvoke(
            {"messages": [{"role": "user", "content": question}]}
        )
        for msg in results["messages"]:
            if msg.type == "human":
                continue
            elif msg.type == "ai":
                if getattr(msg, "tool_calls", None):
                    for tc in msg.tool_calls:
                        print(f"  Agent thinks -> calling: {tc['name']}({tc['args']})")
                text = extract_text(msg.content)
                if text:
                    print(f"  Agent answer -> {text}")
            elif msg.type == "tool":
                print(f"  Tool result ({msg.name}): {extract_text(msg.content)}")

        print("-" * 55)
        print()

## TEST CASES
## Test the agent with some questions (add 15 second delay between each question to allow for tool calls to complete)
    await run_agent("What is 42 + 58?")
    await asyncio.sleep(15)

    await run_agent("What is 15 multiplied by 8, then divide by 3?")
    await asyncio.sleep(15)

    await run_agent(
        "I have a rectangle with width 12 and height 7. "
        "What is its area, and what is the square root of that area?"
    )
    await asyncio.sleep(15)

    await run_agent("What is 100 divided by 0?")


if __name__ == "__main__":
    asyncio.run(main())