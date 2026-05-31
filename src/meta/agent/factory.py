from __future__ import annotations

import boto3
from strands import Agent, tool
from strands.models import BedrockModel
from strands_tools import load_tool

from meta.agent.prompts import TOOLSMITH_SYSTEM_PROMPT
from meta.meta_tooling.generator import generate_tools_from_openapi as generate_tools
from meta.meta_tooling.openapi import describe_openapi
from meta.settings import Settings


@tool
def inspect_openapi(spec_path: str) -> dict:
    """Inspect an OpenAPI file and list the operations available for tool generation."""
    return describe_openapi(spec_path)


@tool
def generate_openapi_tools(spec_path: str, output_dir: str) -> dict:
    """Generate Strands Python tools from an OpenAPI file into the selected directory."""
    generated = generate_tools(spec_path, output_dir)
    return {
        "created": [
            {
                "name": item.name,
                "path": str(item.path),
                "method": item.operation.method,
                "api_path": item.operation.path,
            }
            for item in generated
        ]
    }


def create_agent(settings: Settings) -> Agent:
    session_kwargs = {"region_name": settings.aws_region}
    if settings.aws_profile:
        session_kwargs["profile_name"] = settings.aws_profile

    boto_session = boto3.Session(**session_kwargs)
    model = BedrockModel(
        model_id="us.anthropic.claude-sonnet-4-5-20250929-v1:0",
        boto_session=boto_session,
        temperature=0.2,
    )
    return Agent(
        system_prompt=TOOLSMITH_SYSTEM_PROMPT,
        model=model,
        tools=[inspect_openapi, generate_openapi_tools, load_tool],
    )

