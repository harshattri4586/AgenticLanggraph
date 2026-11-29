import os
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from typing import Annotated
from langchain_core.tools import tool
from typing_extensions import TypedDict
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_core.messages import BaseMessage

load_dotenv()

os.environ["GROQ_API_KEY"] = os.getenv("GROQ_API_KEY")
os.environ["LANGSMITH_API_KEY"] = os.getenv("LANGSMITH_API_KEY")
os.environ["LANGSMITH_TRACING"] = "true"
os.environ["LANGSMITH_PROJECT"] = "Test_Project"

llm = init_chat_model("groq:qwen/qwen3.8-27b")

class State(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]

def make_tool_graph():
    ## Graph with tool call

    @tool
    def add(a:float, b:float):
        """Add two numbers."""
        return a+b

    tool_node = ToolNode([add])

    llm_with_tools = llm.bind_tools([add])

    ## Node definition
    def tool_calling_llm(state: State):
        return {"messages": [llm_with_tools.invoke(state["messages"])]}

    ## Graph
    builder = StateGraph(State)
    builder.add_node("tool_calling_llm", tool_calling_llm)
    builder.add_node("tools", tool_node)

    ## Add Edges
    builder.add_edge(START, "tool_calling_llm")
    builder.add_conditional_edges(
        "tool_calling_llm",
        tools_condition
    )
    builder.add_edge("tools", END)

    ## Compile the Graph
    graph = builder.compile()

    return graph

tool_agent = make_tool_graph()
