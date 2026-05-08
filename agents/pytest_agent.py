import json
import logging
import os
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from graph.state import GraphState
from prompts.pytest_prompt import PYTEST_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

def generate_pytest_code(state: GraphState) -> dict:
    """
    Generates PyTest code from scenarios.
    """
    scenarios = state.get("generated_scenarios", [])

    if not scenarios:
        logger.warning("No scenarios available to generate tests.")
        return {"generated_test_code": {}}

    logger.info("Generating PyTest code for scenarios.")

    llm = ChatOpenAI(model="gpt-4o", temperature=0.2)

    scenarios_json = json.dumps(scenarios, indent=2)
    messages = [
        SystemMessage(content=PYTEST_SYSTEM_PROMPT),
        HumanMessage(content=f"Scenarios:\n{scenarios_json}")
    ]

    try:
        response = llm.invoke(messages)
        content = response.content

        # Clean up code blocks if present
        if content.startswith("```json"):
            content = content[7:-3].strip()
        elif content.startswith("```"):
            content = content[3:-3].strip()

        test_files = json.loads(content)

        # Write files to generated_tests directory
        thread_id = state.get("thread_id", "default")
        test_dir = os.path.join("generated_tests", thread_id)
        os.makedirs(test_dir, exist_ok=True)
        for filename, code in test_files.items():
            filepath = os.path.join(test_dir, filename)
            with open(filepath, "w") as f:
                f.write(code)
            logger.info(f"Wrote generated test file: {filepath}")

        return {"generated_test_code": test_files}
    except Exception as e:
        logger.error(f"Failed to generate pytest code: {e}")
        return {"generated_test_code": {}, "execution_status": "error"}
