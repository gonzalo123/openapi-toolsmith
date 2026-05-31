from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_SPEC_PATH = PROJECT_ROOT / "examples" / "support" / "openapi.yaml"
DEFAULT_TOOLS_DIR = PROJECT_ROOT / "generated_tools"


@dataclass(frozen=True)
class Settings:
    aws_region: str = os.getenv("AWS_REGION", "us-west-2")
    aws_profile: str | None = os.getenv("AWS_PROFILE")
    api_base_url: str = os.getenv("TOOLSMITH_API_BASE_URL", "http://127.0.0.1:8010")
    generated_tools_dir: Path = Path(
        os.getenv("TOOLSMITH_TOOLS_DIR", str(DEFAULT_TOOLS_DIR))
    )


def get_settings() -> Settings:
    return Settings()

