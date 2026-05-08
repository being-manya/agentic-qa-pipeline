import typer
from rich.console import Console
from rich.panel import Panel
import uuid
import json

from graph.workflow import app as workflow_app

app = typer.Typer(help="Multi-Agent QA Orchestrator CLI")
console = Console()

@app.command()
def generate(user_story: str = typer.Option(..., prompt="Enter User Story", help="The user story to process")):
    """
    Run the complete QA Orchestrator pipeline.
    """
    console.print(f"[bold cyan]Processing User Story:[/bold cyan] {user_story}")

    with console.status("[bold green]Running LangGraph orchestration...[/bold green]"):
        try:
            thread_id = str(uuid.uuid4())
            config = {"configurable": {"thread_id": thread_id}}
            initial_state = {"user_story": user_story, "thread_id": thread_id}

            result_state = workflow_app.invoke(initial_state, config=config)

            console.print("[bold green]Orchestration Complete![/bold green]\n")

            # Print Scenarios
            console.print(Panel("[bold yellow]1. Generated Scenarios[/bold yellow]"))
            scenarios = result_state.get("generated_scenarios", [])
            console.print(json.dumps(scenarios, indent=2))

            # Print Test Files
            console.print(Panel("[bold yellow]2. Generated PyTest Code[/bold yellow]"))
            files = result_state.get("generated_test_code", {})
            for name, code in files.items():
                console.print(f"[bold cyan]File: {name}[/bold cyan]")
                console.print(code)

            # Print Execution Logs
            console.print(Panel("[bold yellow]3. Execution Logs[/bold yellow]"))
            console.print(result_state.get("pytest_output", "No logs"))

            # Print Failure Analysis
            console.print(Panel("[bold yellow]4. Failure Analysis[/bold yellow]"))
            console.print(result_state.get("failure_summary", "No summary"))

        except Exception as e:
            console.print(f"[bold red]Error during orchestration:[/bold red] {e}")
            raise typer.Exit(code=1)

if __name__ == "__main__":
    app()
