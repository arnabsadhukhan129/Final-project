from langgraph.graph import START, END, StateGraph
from typing import TypedDict
from agents import *

class AgentState(TypedDict):
    question:str
    result:str

builder = StateGraph(AgentState)
builder.add_node("reader",reader_agent)
builder.set_entry_point("reader")
builder.add_edge("reader",END)

graph = builder.compile()
print("Workflow or Graph created successfully")
