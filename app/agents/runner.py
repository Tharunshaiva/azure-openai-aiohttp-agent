"""
Agent runner for executing agents with Azure OpenAI.
Handles prompt construction, API calls, and response parsing.
"""

import json
import asyncio
import re
from typing import Optional, Type
from pydantic import BaseModel

from app.core import get_openai_client
from app.config import get_settings
from app.utils import get_logger
from .definitions import AgentDefinition


logger = get_logger(__name__)


def extract_json(text: str) -> Optional[dict]:
    """
    Extract JSON from text that may contain markdown or extra content.
    
    Args:
        text: Text potentially containing JSON
    
    Returns:
        Parsed JSON dict or None if not found
    """
    # Try direct JSON parsing first
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass
    
    # Try extracting JSON from markdown code blocks
    json_match = re.search(r'```(?:json)?\s*\n([\s\S]*?)\n```', text)
    if json_match:
        try:
            return json.loads(json_match.group(1))
        except json.JSONDecodeError:
            pass
    
    # Try extracting JSON object from text (finds first { ... })
    brace_match = re.search(r'\{[\s\S]*\}', text)
    if brace_match:
        try:
            return json.loads(brace_match.group(0))
        except json.JSONDecodeError:
            pass
    
    # Try extracting JSON array from text (finds first [ ... ])
    bracket_match = re.search(r'\[[\s\S]*\]', text)
    if bracket_match:
        try:
            return json.loads(bracket_match.group(0))
        except json.JSONDecodeError:
            pass
    
    logger.warning(f"Could not extract JSON from text")
    return None


class AgentRunner:
    """Execute agents with Azure OpenAI"""
    
    @staticmethod
    async def run(
        agent: AgentDefinition,
        user_input: str,
        response_model: Optional[Type[BaseModel]] = None
    ) -> str:
        """
        Execute an agent and return response.
        
        Args:
            agent: Agent definition
            user_input: User input for the agent
            response_model: Optional Pydantic model for structured output
        
        Returns:
            Agent response as string
        
        Raises:
            asyncio.TimeoutError: If agent execution times out
            Exception: If API call fails
        """
        try:
            settings = get_settings()
            client = get_openai_client()
            
            # Prepare messages
            messages = [
                {"role": "system", "content": agent.instructions},
                {"role": "user", "content": user_input}
            ]
            
            # Prepare API arguments
            api_args = {
                "model": settings.azure_openai.deployment_id,
                "messages": messages,
                "temperature": settings.agent.temperature,
                "max_tokens": settings.agent.max_tokens
            }
            
            # Add response format if model provided
            if response_model:
                api_args["response_format"] = response_model
                messages[-1]["content"] += "\n\nRespond with a JSON object matching the requested schema."
            
            # Call Azure OpenAI with timeout
            if response_model:
                response = await asyncio.wait_for(
                    client.beta.chat.completions.parse(**api_args),
                    timeout=settings.agent.timeout
                )
            else:
                response = await asyncio.wait_for(
                    client.chat.completions.create(**api_args),
                    timeout=settings.agent.timeout
                )
            
            result = response.choices[0].message.content
            logger.info(f"Agent '{agent.name}' executed successfully")
            return result
            
        except asyncio.TimeoutError:
            logger.error(f"Agent '{agent.name}' execution timed out after {settings.agent.timeout}s")
            raise
        except Exception as e:
            logger.error(f"Agent '{agent.name}' execution failed: {str(e)}")
            raise
    
    @staticmethod
    async def run_and_parse(
        agent: AgentDefinition,
        user_input: str,
        response_model: Type[BaseModel]
    ) -> BaseModel:
        """
        Execute agent and parse response to Pydantic model.
        
        Args:
            agent: Agent definition
            user_input: User input for the agent
            response_model: Pydantic model for response
        
        Returns:
            Parsed response model
        
        Raises:
            json.JSONDecodeError: If response is not valid JSON
            ValueError: If response doesn't match model
        """
        response_text = await AgentRunner.run(agent, user_input, response_model)
        
        # Try to extract and parse JSON
        json_data = extract_json(response_text)
        
        if json_data is None:
            logger.error(f"Could not extract JSON from response: {response_text[:200]}")
            raise ValueError("Agent response does not contain valid JSON")
        
        try:
            return response_model(**json_data)
        except Exception as e:
            logger.error(f"Failed to validate response against model: {str(e)}")
            raise
