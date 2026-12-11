from langchain.agents import create_agent
from langchain.chat_models import init_chat_model
from langchain_core.tools import tool

# 1. Initialise the Gemini model
model = init_chat_model("google_genai:gemini-3.5-flash")


# 2. Define your tools
@tool
def multiply(a: float, b: float) -> float:
    """Multiplies two numbers together, use for multiplication operations."""
    return a * b


@tool
def divide(a: float, b: float) -> float:
    """Divides two numbers, use for division operations."""
    if b == 0:
        raise ValueError("Cannot divide by zero.")
    return a / b


# 3. Create a LangChain agent
agent = create_agent(model, [multiply, divide], system_prompt="You are a math assistant. Always use the provided tools for arithmetic.")

# 4. Run it
results = agent.invoke({
    "messages": [
        {"role": "user", "content": "What is 15 multiplied by 8, then divide by 3?"}
    ]
})

for msg in results["messages"]:
    if getattr(msg, "tool_calls", None):
        print("Tool calls:", msg.tool_calls)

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


print(extract_text(results["messages"][-1].content))


# from langchain.chat_models import init_chat_model
# from langchain_agents import create_agents
# from langchain_core.output_parsers import tool

# # 1. Initialise the model
# model = init_chat_model("gemini-3.5-flash")

# # 2. Define your tools
# @tool
# def multiply(a: float, b: float) -> float:
#     """Multiplies two numbers together, use for multiplication operations."""
#     return a * b

# @tool
# def divide(a: float, b: float) -> float:
#     """Divides two numbers, use for division operations."""
#     if b == 0:
#         raise ValueError("Cannot divide by zero.")
#     return a / b

# # 3. Create a LangChainagent
# agent = create_agents(model, [multiply, divide])

# # 4. Run it
# results = agent.invoke({"message": [(user, "What is 15 multiplied by 8, then divide by 3?")]})

