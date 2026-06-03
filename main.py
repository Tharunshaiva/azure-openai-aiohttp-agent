"""
Main application entry point.
Initializes and runs the aiohttp web server with all routes and handlers.
"""

import asyncio
from aiohttp import web

from app.config import get_settings
from app.core import close_openai_client
from app.handlers import health_handler, chat_handler, research_handler
from app.utils import configure_logging, get_logger


logger = get_logger(__name__)


def setup_routes(app: web.Application) -> None:
    """Setup API routes"""
    app.router.add_get("/health", health_handler)
    app.router.add_post("/api/chat", chat_handler)
    app.router.add_post("/api/research", research_handler)
    
    logger.info("Routes configured")


def setup_middleware(app: web.Application) -> None:
    """Setup middleware for request/response handling"""
    
    @web.middleware
    async def error_middleware(request: web.Request, handler) -> web.Response:
        """Middleware for error handling"""
        try:
            return await handler(request)
        except web.HTTPException:
            raise
        except Exception as e:
            logger.error(f"Unhandled error: {str(e)}", exc_info=True)
            from app.schemas import ErrorResponse
            error = ErrorResponse(
                error="Internal server error",
                trace_id=None,
                status_code=500
            )
            return web.json_response(error.model_dump(), status=500)
    
    app.middlewares.append(error_middleware)
    logger.info("Middleware configured")


async def on_startup(app: web.Application) -> None:
    """Handle application startup"""
    logger.info("Application starting up")
    settings = get_settings()
    logger.info(f"Configuration loaded: {settings.server.host}:{settings.server.port}")


async def on_cleanup(app: web.Application) -> None:
    """Handle application cleanup"""
    logger.info("Application cleaning up")
    await close_openai_client()
    logger.info("OpenAI client closed")


def create_app() -> web.Application:
    """Create and configure the aiohttp application"""
    app = web.Application()
    
    # Setup event handlers
    app.on_startup.append(on_startup)
    app.on_cleanup.append(on_cleanup)
    
    # Setup middleware and routes
    setup_middleware(app)
    setup_routes(app)
    
    logger.info("Application created successfully")
    return app


async def main() -> None:
    """Main entry point"""
    # Configure logging
    configure_logging(level=50)
    logger.info("OpenAI Agent Framework - Starting server")
    
    # Get settings
    settings = get_settings()
    
    # Create app
    app = create_app()
    
    # Run server
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, settings.server.host, settings.server.port)
    await site.start()
    
    logger.info(f"Server running at http://{settings.server.host}:{settings.server.port}")
    logger.info(f"API Documentation:")
    logger.info(f"   - Health Check: GET /health")
    logger.info(f"   - Chat: POST /api/chat")
    logger.info(f"   - Research: POST /api/research")
    
    # Keep server running
    try:
        await asyncio.Event().wait()
    except KeyboardInterrupt:
        logger.info("Shutdown signal received")
    finally:
        await runner.cleanup()
        logger.info("Server shutdown complete")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Application interrupted by user")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}", exc_info=True)
        raise
