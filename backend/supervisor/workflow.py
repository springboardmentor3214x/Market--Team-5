
from langgraph.graph import StateGraph, START, END

from .state import ResearchState

from .nodes import (
    fundamental_node,
    technical_node,
    news_node,
    risk_node,
    supervisor_node
)


# ==========================================
# RETRY CONFIGURATION
# ==========================================

MAX_ATTEMPTS = 2


# ==========================================
# RETRY NODES
# ==========================================

def fundamental_retry_node(state: ResearchState):

    if (
        state.get("fundamental_status") == "failed"
        and state.get("fundamental_attempts", 0) < MAX_ATTEMPTS
    ):
        return fundamental_node(state)

    return {}


def technical_retry_node(state: ResearchState):

    if (
        state.get("technical_status") == "failed"
        and state.get("technical_attempts", 0) < MAX_ATTEMPTS
    ):
        return technical_node(state)

    return {}


async def news_retry_node(state: ResearchState):

    if (
        state.get("news_status") == "failed"
        and state.get("news_attempts", 0) < MAX_ATTEMPTS
    ):
        return await news_node(state)

    return {}


def risk_retry_node(state: ResearchState):

    if (
        state.get("risk_status") == "failed"
        and state.get("risk_attempts", 0) < MAX_ATTEMPTS
    ):
        return risk_node(state)

    return {}


# ==========================================
# BUILD RESEARCH WORKFLOW
# ==========================================

def build_research_workflow():

    graph = StateGraph(ResearchState)

    # Initial agent nodes
    graph.add_node("fundamental", fundamental_node)
    graph.add_node("technical", technical_node)
    graph.add_node("news", news_node)
    graph.add_node("risk", risk_node)

    # Retry nodes
    graph.add_node("fundamental_retry", fundamental_retry_node)
    graph.add_node("technical_retry", technical_retry_node)
    graph.add_node("news_retry", news_retry_node)
    graph.add_node("risk_retry", risk_retry_node)

    # Supervisor
    graph.add_node("supervisor", supervisor_node)

    # Start all four agents in parallel
    graph.add_edge(START, "fundamental")
    graph.add_edge(START, "technical")
    graph.add_edge(START, "news")
    graph.add_edge(START, "risk")

    # Wait until all four initial agents finish.
    # Then execute all four retry-check nodes in parallel.
    initial_agents = [
        "fundamental",
        "technical",
        "news",
        "risk"
    ]

    graph.add_edge(initial_agents, "fundamental_retry")
    graph.add_edge(initial_agents, "technical_retry")
    graph.add_edge(initial_agents, "news_retry")
    graph.add_edge(initial_agents, "risk_retry")

    # Wait until all retry nodes finish before the supervisor runs.
    retry_nodes = [
        "fundamental_retry",
        "technical_retry",
        "news_retry",
        "risk_retry"
    ]

    graph.add_edge(retry_nodes, "supervisor")

    # Finish workflow
    graph.add_edge("supervisor", END)

    return graph.compile()


research_graph = build_research_workflow()


# ==========================================
# RUN RESEARCH
# ==========================================

async def run_research(initial_state: ResearchState):

    result = await research_graph.ainvoke(initial_state)

    return result
