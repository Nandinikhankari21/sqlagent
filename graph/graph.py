# graph.py

from langgraph.graph import StateGraph, END
from .state import SQLAgentState
from .node import generate_sql, execute_sql

def build_graph():

    graph = StateGraph(SQLAgentState)

    # Add nodes
    graph.add_node("generate_sql", generate_sql)
    graph.add_node("execute_sql", execute_sql)

    # Define flow
    graph.set_entry_point("generate_sql")
    graph.add_edge("generate_sql", "execute_sql")
    graph.add_edge("execute_sql", END)

    return graph.compile()