import logging
import uuid
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from graph.workflow import app as workflow_app

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Multi-Agent QA Orchestrator API")

class GenerateTestsRequest(BaseModel):
    user_story: str

class GenerateTestsResponse(BaseModel):
    scenarios: list | None
    generated_files: dict | None
    execution_summary: str | None
    failure_analysis: str | None

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/generate-tests", response_model=GenerateTestsResponse)
def generate_tests(request: GenerateTestsRequest):
    try:
        thread_id = str(uuid.uuid4())
        config = {"configurable": {"thread_id": thread_id}}

        initial_state = {"user_story": request.user_story, "thread_id": thread_id}

        # Run workflow
        result_state = workflow_app.invoke(initial_state, config=config)

        return GenerateTestsResponse(
            scenarios=result_state.get("generated_scenarios"),
            generated_files=result_state.get("generated_test_code"),
            execution_summary=result_state.get("pytest_output"),
            failure_analysis=result_state.get("failure_summary")
        )
    except Exception as e:
        logger.error(f"Error during orchestration: {e}")
        raise HTTPException(status_code=500, detail=str(e))
