

import os

from dotenv import load_dotenv
from pydantic import BaseModel
load_dotenv(override=True)


class ModelConfig(BaseModel):
    base_url: str
    api_key: str = None
    model: str

MODEL: dict[str, ModelConfig] = {
    "chatgpt": ModelConfig(
        base_url=os.getenv("OPENAI_API_BASE"," "),
        api_key=os.getenv("OPENAI_API_KEY"," "),
        model=os.getenv("GPT_MODEL"," ")
    ),
    "claude": ModelConfig(
        base_url=os.getenv("ANTHROPIC_API_BASE"," "),
        api_key=os.getenv("ANTHROPIC_API_KEY"," "),
        model=os.getenv("CLAUDE_MODEL"," ")
    ),
    "gemini": ModelConfig(
        base_url=os.getenv("GOOGLE_API_BASE"," "),
        api_key=os.getenv("GOOGLE_API_KEY"," "),
        model=os.getenv("GEMINI_MODEL"," ")
    )

}


