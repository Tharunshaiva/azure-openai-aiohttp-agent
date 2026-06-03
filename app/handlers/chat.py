"""
HTTP handlers for chat and research endpoints.
Handles request validation, business logic, and response formatting.
"""

from aiohttp import web
import json

from app.agents import AgentRunner, ASSISTANT_AGENT
from app.agents.runner import extract_json
from app.schemas import (
    ChatRequest,
    ChatResponse,
    AssistantResponse,
    ErrorResponse,
    HealthResponse,
)
from app.utils import gen_trace_id, get_logger


logger = get_logger(__name__)


async def health_handler(request: web.Request) -> web.Response:
    """Health check endpoint"""
    response = HealthResponse(
        status="ok",
        service="OpenAI Agent Framework",
        version="1.0.0"
    )
    logger.info("Health check successful")
    return web.json_response(response.model_dump())


async def chat_handler(request: web.Request) -> web.Response:
    """Chat endpoint using assistant agent"""
    trace_id = gen_trace_id()
    
    try:
        # Parse request
        data = await request.json()
        chat_request = ChatRequest(**data)
        
        logger.info(f"Chat request received (trace_id={trace_id}): {chat_request.message[:50]}...")
        
        # Run agent
        response_text = await AgentRunner.run(
            ASSISTANT_AGENT,
            chat_request.message,
            AssistantResponse
        )
        
        # Parse response with improved JSON extraction
        response_data = extract_json(response_text)
        
        if response_data:
            try:
                assistant_response = AssistantResponse(**response_data)
            except Exception as e:
                logger.warning(f"Failed to validate response data: {str(e)}")
                assistant_response = AssistantResponse(
                    response=response_text[:500],
                    reasoning="Response parsed from agent",
                    suggestions=[]
                )
        else:
            # Fallback if JSON extraction fails
            assistant_response = AssistantResponse(
                response=response_text[:500],
                reasoning="Direct response from agent",
                suggestions=[]
            )
        
        # Build response
        chat_response = ChatResponse(
            response=assistant_response.response,
            reasoning=assistant_response.reasoning,
            suggestions=assistant_response.suggestions,
            trace_id=trace_id
        )
        
        logger.info(f"Chat request successful (trace_id={trace_id})")
        return web.json_response(chat_response.model_dump())
    
    except ValueError as e:
        logger.error(f"Validation error (trace_id={trace_id}): {str(e)}")
        error_response = ErrorResponse(
            error=f"Invalid request: {str(e)}",
            trace_id=trace_id,
            status_code=400
        )
        return web.json_response(error_response.model_dump(), status=400)
    
    except Exception as e:
        logger.error(f"Chat handler error (trace_id={trace_id}): {str(e)}", exc_info=True)
        error_response = ErrorResponse(
            error=f"Internal server error: {str(e)}",
            trace_id=trace_id,
            status_code=500
        )
        return web.json_response(error_response.model_dump(), status=500)
