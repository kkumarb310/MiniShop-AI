import anthropic
import json
import os
from dotenv import load_dotenv
from scraper import scrape_flipkart

# Load .env file from backend folder
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))

# Get the key
api_key = os.getenv("ANTHROPIC_API_KEY")
print(f"API Key loaded: {api_key[:10] if api_key else 'NOT FOUND'}")

client = anthropic.Anthropic(api_key=api_key)

# Tools Claude can use
TOOLS = [
    {
        "name": "search_products",
        "description": "Search Flipkart for products matching the query",
        "input_schema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query e.g. Samsung phone 5G"
                }
            },
            "required": ["query"]
        }
    }
]

SYSTEM = """You are MiniShop AI, a helpful shopping assistant.
When user asks for products ALWAYS use the search_products tool first.
Then recommend the top 3 results in a friendly way with prices.
Keep responses short and helpful. Use Indian Rupees."""


def run_agent(user_message: str) -> str:
    """Run Claude agent and return response"""
    messages = [{"role": "user", "content": user_message}]

    # Tool use loop
    for _ in range(5):
        response = client.messages.create(
            model="claude-sonnet-4-20250514",
            max_tokens=1000,
            system=SYSTEM,
            tools=TOOLS,
            messages=messages,
        )

        # Claude finished — return answer
        if response.stop_reason == "end_turn":
            return response.content[0].text

        # Claude wants to use a tool
        if response.stop_reason == "tool_use":
            messages.append({
                "role": "assistant",
                "content": response.content
            })

            # Find which tool Claude called
            tool_results = []
            for block in response.content:
                if block.type == "tool_use":

                    # Call our search function
                    if block.name == "search_products":
                        result = scrape_flipkart(block.input["query"])
                    else:
                        result = {"error": "unknown tool"}

                    tool_results.append({
                        "type":        "tool_result",
                        "tool_use_id": block.id,
                        "content":     json.dumps(result),
                    })

            messages.append({
                "role":    "user",
                "content": tool_results
            })

    return "Sorry I could not complete your request."