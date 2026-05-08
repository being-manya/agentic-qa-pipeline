import logging
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver

from graph.state import GraphState
from agents.scenario_agent import generate_scenarios
from agents.pytest_agent import generate_pytest_code
from execution.run_pytest import run_tests
from agents.failure_agent import analyze_failures

logger = logging.getLogger(__name__)

def build_workflow():
    """
    Builds and compiles the LangGraph orchestration workflow.
    """
    logger.info("Building workflow graph...")

    workflow = StateGraph(GraphState)

    # Add nodes
    workflow.add_node("scenario_agent", generate_scenarios)
    workflow.add_node("pytest_agent", generate_pytest_code)
    workflow.add_node("execute_tests", run_tests)
    workflow.add_node("failure_agent", analyze_failures)

    # Define edges sequentially
    workflow.set_entry_point("scenario_agent")
    workflow.add_edge("scenario_agent", "pytest_agent")
    workflow.add_edge("pytest_agent", "execute_tests")
    workflow.add_edge("execute_tests", "failure_agent")
    workflow.add_edge("failure_agent", END)

    # Checkpointer for memory
    checkpointer = MemorySaver()

    # Compile graph
    app = workflow.compile(checkpointer=checkpointer)
    logger.info("Workflow graph compiled successfully.")

    return app

# Singleton-like instance for easy importing
app = build_workflow()
