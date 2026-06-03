# OpenAI Agent Framework

A production-ready, clean architecture multi-agent framework for async OpenAI integration with Azure OpenAI support.

## Features

✨ **Core Features**
- 🤖 Multi-agent architecture for specialized tasks
- 🔄 Async/await throughout for high performance
- 📊 Built-in request tracing and logging
- 🛡️ Type-safe with Pydantic validation
- 🏗️ Clean architecture with proper separation of concerns
- ⚡ FastAPI-like routing with aiohttp
- 🎯 Structured agent outputs with JSON schemas

## Architecture

```
app/
├── config/              # Configuration management
│   └── settings.py      # Environment-based configuration
├── core/                # Core OpenAI client
│   └── client.py        # Singleton Azure OpenAI client
├── agents/              # Agent definitions and runners
│   ├── definitions.py   # Agent definitions and registry
│   └── runner.py        # Agent execution engine
├── services/            # Business logic
│   └── research_manager.py  # Multi-agent research orchestration
├── handlers/            # HTTP request handlers
│   ├── chat.py         # Chat endpoint
│   └── research.py     # Research endpoint
├── schemas/             # Pydantic models
│   └── models.py       # All request/response schemas
└── utils/               # Utilities
    ├── tracing.py      # Request tracing
    └── logging_config.py # Logging setup

main.py                 # Entry point - web server initialization
```

## Setup

### 1. Prerequisites

- Python 3.10+
- Azure OpenAI subscription
- Virtual environment (recommended)

### 2. Install Dependencies

```bash
# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

Copy `.env.example` to `.env` and update with your Azure OpenAI credentials:

```bash
cp .env.example .env
```

Edit `.env`:
```env
AZURE_OPENAI_API_KEY=your_api_key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_ID=your_deployment_id
AZURE_OPENAI_API_VERSION=2024-08-01-preview

SERVER_HOST=0.0.0.0
SERVER_PORT=8080
DEBUG=false

AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=2000
AGENT_TIMEOUT=30
```

## Usage

### Start the Server

```bash
python main.py
```

Server will start at `http://0.0.0.0:8080`

### API Endpoints

#### 1. Health Check
```bash
curl http://localhost:8080/health
```

Response:
```json
{
  "status": "ok",
  "service": "OpenAI Agent Framework",
  "version": "1.0.0"
}
```

#### 2. Chat Endpoint
```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "What is artificial intelligence?"
  }'
```

Request Schema:
```json
{
  "message": "string (required, min length 1)",
  "trace_id": "string (optional)"
}
```

Response:
```json
{
  "response": "AI is...",
  "reasoning": "Based on the query...",
  "suggestions": ["Follow-up question 1", "Follow-up question 2"],
  "trace_id": "uuid"
}
```

#### 3. Research Endpoint
```bash
curl -X POST http://localhost:8080/api/research \
  -H "Content-Type: application/json" \
  -d '{
    "query": "Latest advances in quantum computing"
  }'
```

Request Schema:
```json
{
  "query": "string (required, min length 1)",
  "trace_id": "string (optional)"
}
```

Response:
```json
{
  "query": "Latest advances in quantum computing",
  "report": "Full research report in markdown...",
  "trace_id": "uuid",
  "status": "completed"
}
```

## Agents

The framework includes pre-configured agents:

- **assistant** - General-purpose helpful assistant
- **task-analyzer** - Analyzes and breaks down complex requests
- **code-generator** - Generates high-quality code
- **research-planner** - Plans multi-step research
- **researcher** - Conducts detailed research
- **report-writer** - Writes professional reports
- **quality-checker** - Reviews and validates outputs

## Configuration

All configuration is managed through environment variables (see `.env.example`):

### Azure OpenAI Settings
- `AZURE_OPENAI_API_KEY` - Your Azure OpenAI API key
- `AZURE_OPENAI_ENDPOINT` - Your Azure OpenAI endpoint URL
- `AZURE_OPENAI_DEPLOYMENT_ID` - Your deployment ID
- `AZURE_OPENAI_API_VERSION` - API version (default: 2024-08-01-preview)

### Server Settings
- `SERVER_HOST` - Server host (default: 0.0.0.0)
- `SERVER_PORT` - Server port (default: 8080)
- `DEBUG` - Enable debug mode (default: false)

### Agent Settings
- `AGENT_TEMPERATURE` - Temperature for agent responses (default: 0.7)
- `AGENT_MAX_TOKENS` - Max tokens per response (default: 2000)
- `AGENT_TIMEOUT` - Agent execution timeout in seconds (default: 30)

## Best Practices

### 1. Error Handling
All endpoints return standardized error responses with trace IDs for debugging:

```json
{
  "error": "Error message",
  "trace_id": "uuid",
  "status_code": 400
}
```

### 2. Request Tracing
Every request gets a unique trace ID for tracking:
- Provided by client (optional)
- Generated automatically if not provided
- Included in all responses for correlation

### 3. Logging
Structured logging throughout the application:
```python
from app.utils import get_logger

logger = get_logger(__name__)
logger.info("Operation completed successfully")
```

### 4. Async/Await
All I/O operations are async:
```python
response = await AgentRunner.run(agent, user_input)
```

## Development

### Adding a New Agent

```python
# In app/agents/definitions.py
MY_AGENT = AgentDefinition(
    name="my-agent",
    instructions="Your agent instructions here"
)

# Register in AGENT_REGISTRY
AGENT_REGISTRY["my-agent"] = MY_AGENT
```

### Adding a New Endpoint

```python
# In app/handlers/my_handler.py
async def my_handler(request: web.Request) -> web.Response:
    try:
        data = await request.json()
        # Process request
        return web.json_response({"result": "success"})
    except Exception as e:
        return web.json_response({"error": str(e)}, status=500)

# In main.py setup_routes()
app.router.add_post("/api/my-endpoint", my_handler)
```

## Testing

```bash
# Test with curl
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello, agent!"}'
```

## Performance Considerations

- **Connection Pooling**: Azure OpenAI client is a singleton
- **Async I/O**: All network calls are non-blocking
- **Timeouts**: Configurable agent execution timeouts
- **Concurrency**: Handle multiple concurrent requests efficiently

## Troubleshooting

### Connection Errors
- Verify Azure OpenAI credentials in `.env`
- Check network connectivity to Azure endpoints
- Enable debug mode: `DEBUG=true`

### Timeout Issues
- Increase `AGENT_TIMEOUT` if models are slow
- Check Azure OpenAI quota and rate limits

### JSON Parsing Errors
- Verify agent response format
- Check `response_model` schema matches expected output

## Security

- Keep `.env` file out of version control
- Use strong API keys
- Enable request validation with Pydantic
- Implement rate limiting for production
- Add authentication middleware as needed

## License

[Your License Here]

## Support

For issues and questions, please open an issue or contact the development team.
