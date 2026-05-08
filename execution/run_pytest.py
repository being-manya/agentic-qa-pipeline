import os
import subprocess
import logging
from graph.state import GraphState

logger = logging.getLogger(__name__)

def run_tests(state: GraphState) -> dict:
    """
    Executes generated PyTest scripts and captures the output.
    """
    thread_id = state.get("thread_id", "default")
    test_dir = os.path.join("generated_tests", thread_id)

    if not os.path.exists(test_dir) or not os.listdir(test_dir):
        logger.warning(f"No tests found in directory: {test_dir}")
        return {"pytest_output": "No tests to run.", "execution_status": "skipped"}

    logger.info(f"Running pytest on directory: {test_dir}")

    # We use subprocess to isolate test execution
    try:
        result = subprocess.run(
            ["pytest", test_dir, "-v", "--tb=short"],
            capture_output=True,
            text=True
        )

        output = result.stdout
        if result.stderr:
            output += f"\n--- STDERR ---\n{result.stderr}"

        status = "success" if result.returncode == 0 else "failed"

        # Save report
        os.makedirs("reports", exist_ok=True)
        with open(os.path.join("reports", "pytest_report.log"), "w") as f:
            f.write(output)

        logger.info(f"Test execution completed with status: {status}")

        return {
            "pytest_output": output,
            "execution_status": status
        }
    except Exception as e:
        logger.error(f"Failed to execute pytest: {e}")
        return {
            "pytest_output": str(e),
            "execution_status": "error"
        }
