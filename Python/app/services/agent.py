import time
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_groq import ChatGroq
from app.core.config import settings
from app.tools.music_gen import generate_music_ace_step
from app.tools.tavily_search_tool import search_music_knowledge
from langchain_core.messages import AIMessage
from typing import Annotated, Optional, Literal
from typing_extensions import TypedDict
from langgraph.graph.message import add_messages
from pydantic import BaseModel, Field

# 1. Define the State
class State(TypedDict):
    messages: Annotated[list, add_messages]

tools = [search_music_knowledge, generate_music_ace_step]

# Defined response schema to force the agent to separate thought and action
class AgentResponse(BaseModel):
    """The structured response from the music assistant."""
    thought: str = Field(description="Your internal reasoning for the next step.")
    message_to_user: Optional[str] = Field(description="The text to show to the user.")
    tool_to_call: Optional[Literal["search_music_knowledge", "generate_music_ace_step"]] = Field(
        None, description="The tool to trigger."
    )
    tool_input: Optional[dict] = Field(None, description="Arguments for the tool.")

def get_graph():
    # Lower temperature to 0.1 for reliability
    llm = ChatGroq(model="llama-3.3-70b-versatile", temperature=0.1, api_key=settings.GROQ_API_KEY) # "llama-3.3-70b-versatile"
    structured_llm = llm.with_structured_output(AgentResponse)

    def assistant(state: State):
        res = structured_llm.invoke(state["messages"])
        
        tool_calls = []
        if res.tool_to_call:
            tool_calls.append({
                "name": res.tool_to_call,
                "args": res.tool_input or {},
                "id": f"call_{int(time.time())}"
            })
            
        return {"messages": [AIMessage(content=res.message_to_user or "", tool_calls=tool_calls)]}

    # 5. Build the Graph
    builder = StateGraph(State)
    builder.add_node("assistant", assistant)
    builder.add_node("tools", ToolNode(tools))
    
    builder.add_edge(START, "assistant")
    builder.add_conditional_edges("assistant", tools_condition)
    builder.add_edge("tools", "assistant")
    
    return builder.compile()