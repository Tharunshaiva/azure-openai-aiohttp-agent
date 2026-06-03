"""
Configuration management for the OpenAI Agent Framework.
Uses environment variables with defaults for safe fallbacks.
"""

import os
from dataclasses import dataclass
from typing import Optional
from dotenv import load_dotenv


# Load environment variables from .env file
load_dotenv(override=True)


@dataclass
class AzureOpenAISettings:
    """Azure OpenAI configuration"""
    api_key: str
    endpoint: str
    deployment_id: str
    api_version: str = "2024-08-01-preview"
    
    @classmethod
    def from_env(cls) -> "AzureOpenAISettings":
        """Load settings from environment variables"""
        api_key = os.getenv("AZURE_OPENAI_API_KEY")
        endpoint = os.getenv("AZURE_OPENAI_ENDPOINT")
        deployment_id = os.getenv("AZURE_OPENAI_DEPLOYMENT_ID")
        api_version = os.getenv("AZURE_OPENAI_API_VERSION", "2024-08-01-preview")
        
        if not all([api_key, endpoint, deployment_id]):
            raise ValueError(
                "Missing required Azure OpenAI configuration. "
                "Please set AZURE_OPENAI_API_KEY, AZURE_OPENAI_ENDPOINT, "
                "and AZURE_OPENAI_DEPLOYMENT_ID environment variables."
            )
        
        return cls(
            api_key=api_key,
            endpoint=endpoint,
            deployment_id=deployment_id,
            api_version=api_version
        )


@dataclass
class ServerSettings:
    """Web server configuration"""
    host: str = "0.0.0.0"
    port: int = 8080
    debug: bool = False
    
    @classmethod
    def from_env(cls) -> "ServerSettings":
        """Load settings from environment variables"""
        return cls(
            host=os.getenv("SERVER_HOST", "0.0.0.0"),
            port=int(os.getenv("SERVER_PORT", "8080")),
            debug=os.getenv("DEBUG", "false").lower() == "true"
        )


@dataclass
class AgentSettings:
    """Agent configuration"""
    temperature: float = 0.7
    max_tokens: int = 2000
    timeout: int = 30  # seconds
    
    @classmethod
    def from_env(cls) -> "AgentSettings":
        """Load settings from environment variables"""
        return cls(
            temperature=float(os.getenv("AGENT_TEMPERATURE", "0.7")),
            max_tokens=int(os.getenv("AGENT_MAX_TOKENS", "2000")),
            timeout=int(os.getenv("AGENT_TIMEOUT", "30"))
        )


@dataclass
class Settings:
    """Main application settings"""
    azure_openai: AzureOpenAISettings
    server: ServerSettings
    agent: AgentSettings
    
    @classmethod
    def from_env(cls) -> "Settings":
        """Load all settings from environment variables"""
        return cls(
            azure_openai=AzureOpenAISettings.from_env(),
            server=ServerSettings.from_env(),
            agent=AgentSettings.from_env()
        )


# Global settings instance
_settings: Optional[Settings] = None


def get_settings() -> Settings:
    """Get or initialize global settings"""
    global _settings
    if _settings is None:
        _settings = Settings.from_env()
    return _settings


def reset_settings() -> None:
    """Reset global settings (useful for testing)"""
    global _settings
    _settings = None
