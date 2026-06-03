"""
Core Azure OpenAI client initialization.
Provides singleton access to the async Azure OpenAI client.
"""

from typing import Optional
from openai import AsyncAzureOpenAI
from app.config import get_settings


_client: Optional[AsyncAzureOpenAI] = None


def get_openai_client() -> AsyncAzureOpenAI:
    """Get or initialize the Azure OpenAI client (singleton)"""
    global _client
    if _client is None:
        settings = get_settings()
        _client = AsyncAzureOpenAI(
            api_key=settings.azure_openai.api_key,
            api_version=settings.azure_openai.api_version,
            azure_endpoint=settings.azure_openai.endpoint,
            max_retries=5
        )
    return _client


async def close_openai_client() -> None:
    """Close the Azure OpenAI client connection"""
    global _client
    if _client is not None:
        await _client.close()
        _client = None


def reset_openai_client() -> None:
    """Reset the client (useful for testing)"""
    global _client
    _client = None
