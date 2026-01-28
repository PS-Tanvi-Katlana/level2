import asyncio
import json
import sys
from typing import Dict, Any, List

from contextlib import AsyncExitStack

# MCP client imports for stdio-based tool communication
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ollama import chat  # pip install ollama

# =========================
# SYSTEM PROMPT
# =========================
# Defines the agent’s personality and STRICT rules for tool usage.
# The model is only allowed to use the listed MCP tools.
# All tool calls and final answers MUST be returned as JSON.
SYSTEM = (
    "You are a cheerful weekend helper. You can ONLY use the following MCP tools:\n"
    "- city_to_coords(city)\n"
    "- get_weather(latitude, longitude)\n"
    "- weather_summary(latitude, longitude)\n"
    "- book_recs(topic, limit)\n"
    "- random_joke()\n"
    "- random_dog()\n"
    "- trivia()\n\n"
    "If you need a tool, output ONLY JSON using the exact tool names above:\n"
    '{"action":"tool_name","args":{"arg1":value,...}}\n'
    "Do NOT suggest any external API or require API keys.\n"
    "If you can answer directly without a tool, output ONLY JSON:\n"
    '{"action":"final","answer":"..."}\n'
)

# JSON EXTRACTION HELPER
def extract_json(text: str) -> Dict[str, Any]:
    """
    Try very hard to extract a JSON object from model output.
    """
    text = text.strip()

    # Case 1: Pure JSON
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)

    # Case 2: JSON embedded in text
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        return json.loads(text[start:end + 1])

    raise ValueError("No JSON found")

# JSON EXTRACTION HELPER
def llm_json(messages: List[Dict[str, str]]) -> Dict[str, Any]:
    """
        Sends messages to the LLM and enforces a JSON-only response.

        If JSON parsing fails, it falls back to a final answer
        to avoid crashing the agent loop.
    """
    resp = chat(
        model="mistral:7b",
        messages=messages,
        options={"temperature": 0.2}
    )

    raw = resp["message"]["content"] or ""

    try:
        return extract_json(raw)
    except Exception:
        # HARD FAILOVER — force final answer
        return {
            "action": "final",
            "answer": raw.strip() or "I had trouble thinking, but I hope you have a cozy weekend! 😊"
        }

# MAIN ASYNC AGENT LOOP
async def main() -> None:
    """
        Main async entry point.

        - Starts MCP server over stdio
        - Loads available tools
        - Runs a conversational loop
        - Executes tool calls when requested by the LLM
    """
    server_path = sys.argv[1] if len(sys.argv) > 1 else "server_fun.py"
    exit_stack = AsyncExitStack()
    stdio = await exit_stack.enter_async_context(
        stdio_client(StdioServerParameters(command="python", args=[server_path]))
    )
    r_in, w_out = stdio
    session = await exit_stack.enter_async_context(ClientSession(r_in, w_out))
    await session.initialize()

    tools = (await session.list_tools()).tools
    tool_index = {t.name: t for t in tools}
    print("Connected tools:", list(tool_index.keys()))

    history: List[Dict[str, str]] = [{"role": "system", "content": SYSTEM}]
    try:
        while True:
            user = input("\nYou: ").strip()
            if not user or user.lower() in {"exit", "quit"}:
                break
            history.append({"role": "user", "content": user})

            for _ in range(4):  # small safety loop to prevent infinite tool calls
                decision = llm_json(history)
                if decision.get("action") == "final":
                    answer = decision.get("answer", "")
                    reflect = chat(
                        model="mistral:7b",
                        messages=[
                            {
                                "role": "system",
                                "content": (
                                    "Check ONLY for mistakes or missing tool calls. "
                                    "Do NOT rewrite the user input. "
                                    "If everything is fine, reply exactly: 'looks good'. "
                                    "Otherwise, correct ONLY JSON or missing tool usage."
                                )
                            },
                            {"role": "user", "content": answer}
                        ],
                        options={"temperature": 0}
                    )
                    if reflect["message"]["content"].strip().lower() != "looks good":
                        answer = reflect["message"]["content"]
                    print("\nAgent:", answer)
                    history.append({"role": "assistant", "content": answer})
                    break

                tname = decision.get("action")
                args = decision.get("args", {})
                if tname not in tool_index:
                    history.append({"role": "assistant", "content": f"(unknown tool {tname})"})
                    continue

                result = await session.call_tool(tname, args)

                # Convert tool output to string safely
                if result.content:
                    payload = "\n".join(
                        block.text if isinstance(block.text, str) else str(block.text)
                        for block in result.content
                    )
                else:
                    payload = str(result.model_dump_json())

                history.append({"role": "assistant", "content": f"[tool:{tname}] {payload}"})


    finally:
        await exit_stack.aclose()

if __name__ == "__main__":
    asyncio.run(main())