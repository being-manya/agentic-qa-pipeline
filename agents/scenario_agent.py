import json
import logging
from langchain_openai import ChatOpenAI
from langchain_core.messages import SystemMessage, HumanMessage

from graph.state import GraphState
from prompts.scenario_prompt import SCENARIO_SYSTEM_PROMPT

logger = logging.getLogger(__name__)

def generate_scenarios(state: GraphState) -> dict:
    """
    Generates QA scenarios from a user story using LLM.
    """
    user_story = state["user_story"]
    logger.info("Generating scenarios for user story.")

    llm = ChatOpenAI(model="gpt-4o", temperature=0.2)

    messages = [
        SystemMessage(content=SCENARIO_SYSTEM_PROMPT),
        HumanMessage(content=f"User Story:\n{user_story}")
    ]

    try:
        response = llm.invoke(messages)
        content = response.content

        # Clean up code blocks if present
        if content.startswith("```json"):
            content = content[7:-3].strip()
        elif content.startswith("```"):
            content = content[3:-3].strip()

        scenarios = json.loads(content)
        logger.info(f"Successfully generated {len(scenarios)} scenarios.")

        return {"generated_scenarios": scenarios}
    except Exception as e:
        logger.error(f"Failed to generate scenarios: {e}")
        return {"generated_scenarios": [], "execution_status": "error"}
