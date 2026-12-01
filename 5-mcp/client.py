from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain.agents import create_agent
from langchain_groq import ChatGroq

from dotenv import load_dotenv
load_dotenv()

import asyncio
import os

async def main():
    client = MultiServerMCPClient(
        {
            "math": {
                "command": "python",
                "args": ["mathserver.py"],
                "transport": "stdio"
            },
            "weather": {
                "url": "http://localhost:8000/mcp",
                "transport": "streamable_http"
            }
        }
    )

    os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")

    tools = await client.get_tools()

    model = ChatGroq(
        model = "qwen/qwen3.8-27b"
        )
    
    agent = create_agent(
        model=model,
        tools=tools
    )

    math_response = await agent.ainvoke(
        {"messages": [{"role": "user", "content": "What's (3 + 5) * 12?"}]}
    )

    print(f"Math response: {math_response["messages"][-1].content}")
    print()
    weather_response = await agent.ainvoke(
        {"messages": [{"role":"user", "content": "what is the weather in nyc?"}]}
    )

    print(f"Weather response: {weather_response["messages"][-1].content}")


asyncio.run(main())