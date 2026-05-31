from __future__ import annotations

from pathlib import Path

import click
from rich.console import Console
from rich.table import Table

from meta.agent.factory import create_agent
from meta.agent.prompts import build_user_prompt
from meta.demo_api import run_demo_api
from meta.meta_tooling.generator import generate_tools_from_openapi
from meta.meta_tooling.openapi import load_openapi
from meta.settings import DEFAULT_SPEC_PATH, DEFAULT_TOOLS_DIR, get_settings


console = Console()


@click.group()
def cli() -> None:
    """Generate Strands tools from OpenAPI contracts."""


@cli.command("inspect")
@click.option("--spec", default=str(DEFAULT_SPEC_PATH), type=click.Path(exists=True))
def inspect_command(spec: str) -> None:
    """Show the operations available in an OpenAPI file."""
    openapi = load_openapi(spec)
    table = Table(title=f"{openapi.title} ({openapi.version})")
    table.add_column("Tool")
    table.add_column("Method")
    table.add_column("Path")
    table.add_column("Summary")

    for operation in openapi.operations:
        table.add_row(
            operation.python_name,
            operation.method,
            operation.path,
            operation.summary,
        )

    console.print(table)


@cli.command("build")
@click.option("--spec", default=str(DEFAULT_SPEC_PATH), type=click.Path(exists=True))
@click.option("--out", "output_dir", default=str(DEFAULT_TOOLS_DIR), type=click.Path())
def build_command(spec: str, output_dir: str) -> None:
    """Generate Python tool files from an OpenAPI file."""
    generated = generate_tools_from_openapi(spec, output_dir)
    for item in generated:
        console.print(f"[green]created[/green] {item.path}")


@cli.command("agent")
@click.option("--spec", default=str(DEFAULT_SPEC_PATH), type=click.Path(exists=True))
@click.option("--tools-dir", default=str(DEFAULT_TOOLS_DIR), type=click.Path())
@click.argument("question", required=False)
def agent_command(spec: str, tools_dir: str, question: str | None) -> None:
    """Ask the Strands agent to create and use API tools."""
    settings = get_settings()
    agent = create_agent(settings)
    task = question or (
        "Find delayed orders in Spain and create a 15 percent discount voucher "
        "for each affected customer."
    )
    result = agent(build_user_prompt(spec, tools_dir, task))
    console.print(result)


@cli.command("demo-api")
@click.option("--host", default="127.0.0.1")
@click.option("--port", default=8010, type=int)
def demo_api_command(host: str, port: int) -> None:
    """Run the small HTTP API used by the README example."""
    run_demo_api(host=host, port=port)


def absolute_path(path: str) -> str:
    return str(Path(path).resolve())


if __name__ == "__main__":
    cli()

