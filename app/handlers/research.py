"""
Research endpoint handlers.
Handles multi-agent research workflows with streaming responses.
"""

from aiohttp import web

from app.services import ResearchManager
from app.schemas import ResearchRequest, ResearchResponse, ErrorResponse
from app.utils import gen_trace_id, get_logger


logger = get_logger(__name__)


async def research_handler(request: web.Request) -> web.Response:
    """Research endpoint for multi-agent research"""
    trace_id = gen_trace_id()
    
    try:
        # Parse request
        data = await request.json()
        research_request = ResearchRequest(**data)
        
        logger.info(f"Research request received (trace_id={trace_id}): {research_request.query[:50]}...")
        
        # Run research manager
        manager = ResearchManager()
        report_lines = []
        
        async for status in manager.run(research_request.query, trace_id):
            report_lines.append(status)
            logger.debug(f"Research progress (trace_id={trace_id}): {status}")
        
        # Build response
        report = "\n".join(report_lines)
        research_response = ResearchResponse(
            query=research_request.query,
            report=report,
            trace_id=trace_id,
            status="completed"
        )
        
        logger.info(f"Research request successful (trace_id={trace_id})")
        return web.json_response(research_response.model_dump())
    
    except ValueError as e:
        logger.error(f"Validation error (trace_id={trace_id}): {str(e)}")
        error_response = ErrorResponse(
            error=f"Invalid request: {str(e)}",
            trace_id=trace_id,
            status_code=400
        )
        return web.json_response(error_response.model_dump(), status=400)
    
    except Exception as e:
        logger.error(f"Research handler error (trace_id={trace_id}): {str(e)}", exc_info=True)
        error_response = ErrorResponse(
            error=f"Internal server error: {str(e)}",
            trace_id=trace_id,
            status_code=500
        )
        return web.json_response(error_response.model_dump(), status=500)
