import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from graph.state import GraphState
from prompts.failure_prompt import FAILURE_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

def analyze_failures(state: GraphState) -> dict:
    """
    Analyzes PyTest output and generates a human-readable summary.
    """
    pytest_output = state.get("pytest_output", "")

    if not pytest_output:
        logger.warning("No PyTest output available for analysis.")
        return {"failure_summary": "No test output provided."}

    logger.info("Analyzing PyTest execution output.")

    llm = ChatOpenAI(model="gpt-4o", temperature=0.3)

    messages = [
        SystemMessage(content=FAILURE_SYSTEM_PROMPT),
        HumanMessage(content=f"PyTest Output Logs:\n{pytest_output}")
    ]

    try:
        response = llm.invoke(messages)
        summary = response.content
        logger.info("Successfully generated failure summary.")

        return {"failure_summary": summary}
    except Exception as e:
        logger.error(f"Failed to generate failure summary: {e}")
        return {"failure_summary": f"Failed to analyze output: {e}", "execution_status": "error"}
