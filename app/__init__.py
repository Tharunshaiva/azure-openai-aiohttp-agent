"""
OpenAI Agent Framework
A clean, production-ready multi-agent framework for async OpenAI integration
"""

__version__ = "1.0.0"
__author__ = "Development Team"
__description__ = "Async OpenAI multi-agent framework with aiohttp integration"

from app.config import Settings, get_settings
from app.core import get_openai_client, close_openai_client
from app.agents import AgentRunner, AgentDefinition
from app.services import ResearchManager
from app.utils import gen_trace_id, configure_logging

__all__ = [
    "Settings",
    "get_settings",
    "get_openai_client",
    "close_openai_client",
    "AgentRunner",
    "AgentDefinition",
    "ResearchManager",
    "gen_trace_id",
    "configure_logging",
]
