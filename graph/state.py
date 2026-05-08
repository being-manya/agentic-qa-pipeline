from typing import TypedDict, Optional, List, Dict, Any
import operator
from typing import Annotated

class GraphState(TypedDict):
    """
    State dictionary for the LangGraph orchestrator.
    """
    user_story: str
    generated_scenarios: Optional[List[Dict[str, Any]]]
    generated_test_code: Optional[Dict[str, str]]  # Maps filename to code
    pytest_output: Optional[str]
    failure_summary: Optional[str]
    execution_status: Optional[str] # e.g. "success", "failed", "error"
    thread_id: Optional[str]
