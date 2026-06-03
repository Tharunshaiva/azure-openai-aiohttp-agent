# OpenAI Agent Framework - Architecture Guide

## Overview

This is a production-ready, clean architecture multi-agent framework designed for async OpenAI integration with Azure OpenAI support. The framework follows SOLID principles and industry best practices.

## Project Structure

```
.
├── app/                              # Main application package
│   ├── __init__.py                   # Package initialization
│   ├── config/                       # Configuration management
│   │   ├── __init__.py
│   │   └── settings.py              # Environment-based configuration (dataclasses)
│   ├── core/                         # Core infrastructure
│   │   ├── __init__.py
│   │   └── client.py                # Singleton Azure OpenAI client
│   ├── agents/                       # Agent system
│   │   ├── __init__.py
│   │   ├── definitions.py           # Agent definitions and registry
│   │   └── runner.py                # Agent execution engine
│   ├── services/                     # Business logic layer
│   │   ├── __init__.py
│   │   └── research_manager.py      # Multi-agent orchestration
│   ├── handlers/                     # HTTP request handlers
│   │   ├── __init__.py
│   │   ├── chat.py                  # Chat endpoint handler
│   │   └── research.py              # Research endpoint handler
│   ├── schemas/                      # Data validation
│   │   ├── __init__.py
│   │   └── models.py                # Pydantic models
│   └── utils/                        # Utilities
│       ├── __init__.py
│       ├── tracing.py               # Request tracing
│       └── logging_config.py        # Logging configuration
├── main.py                           # Application entry point
├── dev.py                            # Development helper utilities
├── test_client.py                    # API test client
├── requirements.txt                  # Python dependencies
├── .env.example                      # Environment variables template
├── .gitignore                        # Git ignore rules
└── README_NEW.md                     # User documentation
```

## Architecture Layers

### 1. **Configuration Layer** (`app/config/`)
Manages all application settings using environment variables with type safety.

```python
# Usage
from app.config import get_settings
settings = get_settings()
print(settings.server.host)  # Type-safe access
```

**Responsibilities:**
- Load environment variables
- Provide type-safe configuration access
- Support multiple configurations (dev, test, prod)

---

### 2. **Core Layer** (`app/core/`)
Provides singleton instances of external dependencies (Azure OpenAI client).

```python
# Usage
from app.core import get_openai_client
client = get_openai_client()
response = await client.chat.completions.create(...)
```

**Responsibilities:**
- Initialize Azure OpenAI client once
- Manage client lifecycle
- Provide clean connection management

---

### 3. **Agent System** (`app/agents/`)

#### Definitions (`definitions.py`)
- Defines agent personalities and instructions
- Maintains agent registry
- Allows dynamic agent lookup

```python
# Pre-configured agents
ASSISTANT_AGENT              # General assistant
TASK_ANALYZER_AGENT         # Analyzes requests
CODE_GENERATOR_AGENT        # Generates code
RESEARCH_PLANNER_AGENT      # Plans research
RESEARCHER_AGENT            # Conducts research
REPORT_WRITER_AGENT         # Writes reports
QUALITY_CHECKER_AGENT       # Quality assurance
```

#### Runner (`runner.py`)
- Executes agents with configured settings
- Handles structured JSON output
- Provides timeout and error handling

```python
# Usage
response = await AgentRunner.run(
    agent=ASSISTANT_AGENT,
    user_input="Your question here",
    response_model=AssistantResponse  # Optional
)
```

---

### 4. **Services Layer** (`app/services/`)
Business logic orchestration - implements workflows and complex operations.

```python
# Usage
manager = ResearchManager()
async for status in manager.run("Your query"):
    print(status)  # Status updates
```

**Responsibilities:**
- Orchestrate multi-agent workflows
- Implement business logic
- Manage service-level operations

---

### 5. **Handlers Layer** (`app/handlers/`)
HTTP request handlers - processes incoming requests and returns responses.

```python
# Handler signature
async def chat_handler(request: web.Request) -> web.Response:
    data = await request.json()
    # Process and return response
    return web.json_response(response)
```

**Endpoints:**
- `GET /health` - Health check
- `POST /api/chat` - Chat with assistant
- `POST /api/research` - Conduct research

---

### 6. **Schemas Layer** (`app/schemas/`)
Pydantic models for request/response validation and type safety.

```python
# Agent output models
SearchPlan              # Search planning output
ResearchFindings        # Research results
ReportData             # Report structure

# API models
ChatRequest            # Chat endpoint request
ChatResponse           # Chat endpoint response
ResearchRequest        # Research endpoint request
ResearchResponse       # Research endpoint response
```

---

### 7. **Utilities** (`app/utils/`)

#### Tracing (`tracing.py`)
Request tracing for distributed debugging and monitoring.

```python
from app.utils import gen_trace_id, trace

trace_id = gen_trace_id()
with trace("operation_name", trace_id):
    # Operation code
    pass
```

#### Logging (`logging_config.py`)
Structured logging setup.

```python
from app.utils import get_logger

logger = get_logger(__name__)
logger.info("Operation completed")
```

---

### 8. **Entry Point** (`main.py`)
Application initialization and server startup.

```bash
python main.py
# Starts server at http://0.0.0.0:8080
```

## Design Patterns

### 1. **Singleton Pattern**
Azure OpenAI client is initialized once and reused:
```python
def get_openai_client() -> AsyncAzureOpenAI:
    global _client
    if _client is None:
        _client = AsyncAzureOpenAI(...)
    return _client
```

### 2. **Registry Pattern**
Agents are registered and accessible by name:
```python
AGENT_REGISTRY = {
    "assistant": ASSISTANT_AGENT,
    "researcher": RESEARCHER_AGENT,
    ...
}

agent = get_agent("researcher")
```

### 3. **Builder Pattern**
Configuration is built from environment variables:
```python
settings = Settings.from_env()
```

### 4. **Strategy Pattern**
Different agents implement different strategies:
```python
await AgentRunner.run(
    agent=strategy_agent,
    user_input=input
)
```

### 5. **Observer Pattern**
Async generator for status updates:
```python
async for status in manager.run(query):
    # Handle status update
    pass
```

## Data Flow

### Chat Request Flow
```
Request
  ↓
ChatHandler receives POST /api/chat
  ↓
Validate ChatRequest schema
  ↓
Generate trace_id
  ↓
AgentRunner.run(ASSISTANT_AGENT, message)
  ↓
Agent processes with Azure OpenAI
  ↓
Parse response to AssistantResponse
  ↓
Build ChatResponse
  ↓
Return JSON response
```

### Research Request Flow
```
Request
  ↓
ResearchHandler receives POST /api/research
  ↓
Validate ResearchRequest schema
  ↓
ResearchManager.run(query)
  ↓
Step 1: Plan research → SearchPlan
  ↓
Step 2: Conduct research → List[ResearchFindings]
  ↓
Step 3: Write report → ReportData
  ↓
Step 4: Quality check → Feedback
  ↓
Aggregate results and return ResearchResponse
```

## Key Features

### Type Safety
- Pydantic models for all requests/responses
- Type hints throughout codebase
- Runtime validation with clear error messages

### Error Handling
- Centralized error handling in handlers
- Standardized error responses with trace IDs
- Detailed logging of all errors

### Tracing & Monitoring
- Unique trace ID per request
- Operation tracking within requests
- Structured logging output

### Async Throughout
- All I/O operations are async
- Efficient concurrent request handling
- Non-blocking agent execution

### Configuration Management
- Environment-based configuration
- Type-safe setting access
- Support for multiple environments

## Development Workflow

### 1. Add New Agent
```python
# app/agents/definitions.py
MY_AGENT = AgentDefinition(
    name="my-agent",
    instructions="Instructions..."
)

AGENT_REGISTRY["my-agent"] = MY_AGENT
```

### 2. Add New Endpoint
```python
# app/handlers/my_handler.py
async def my_handler(request: web.Request) -> web.Response:
    # Implementation
    return web.json_response(response)

# main.py
app.router.add_post("/api/my-endpoint", my_handler)
```

### 3. Add New Service
```python
# app/services/my_service.py
class MyService:
    async def do_something(self):
        # Implementation
        pass

# Use in handlers
service = MyService()
result = await service.do_something()
```

## Configuration Reference

### Environment Variables
```env
# Azure OpenAI
AZURE_OPENAI_API_KEY=...
AZURE_OPENAI_ENDPOINT=...
AZURE_OPENAI_DEPLOYMENT_ID=...
AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Server
SERVER_HOST=0.0.0.0
SERVER_PORT=8080
DEBUG=false

# Agent
AGENT_TEMPERATURE=0.7
AGENT_MAX_TOKENS=2000
AGENT_TIMEOUT=30
```

## Performance Considerations

1. **Connection Pooling**: Azure OpenAI client is a singleton
2. **Async Processing**: Non-blocking I/O throughout
3. **Concurrency**: Multiple requests handled concurrently
4. **Timeouts**: Configurable operation timeouts
5. **Resource Cleanup**: Proper async context management

## Security Best Practices

1. **Environment Variables**: Never commit `.env` file
2. **API Keys**: Keep API keys confidential
3. **Input Validation**: All inputs validated with Pydantic
4. **Error Messages**: Don't expose sensitive info in errors
5. **Logging**: Avoid logging sensitive data

## Testing Strategy

### Health Check Test
```bash
python dev.py check-env
python dev.py test
```

### API Testing
```bash
python test_client.py
```

### Manual Testing
```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello"}'
```

## Deployment Considerations

### Production Checklist
- [ ] Set all environment variables
- [ ] Enable logging
- [ ] Disable debug mode
- [ ] Configure appropriate timeouts
- [ ] Set up monitoring
- [ ] Implement rate limiting
- [ ] Add authentication if needed
- [ ] Use production OpenAI keys

### Scaling
- Use load balancer for multiple instances
- Share configuration across instances
- Use distributed tracing for debugging
- Monitor Azure OpenAI quotas

## Future Enhancements

- [ ] WebSocket support for streaming responses
- [ ] Database integration for request logging
- [ ] Advanced caching layer
- [ ] Rate limiting and throttling
- [ ] Authentication/Authorization
- [ ] Request batching
- [ ] Fine-tuning support
- [ ] Custom agent training

## Troubleshooting

### Common Issues

**Issue**: Connection refused
- Solution: Check Azure OpenAI endpoint and API key

**Issue**: Timeout errors
- Solution: Increase AGENT_TIMEOUT for slow models

**Issue**: JSON parsing errors
- Solution: Verify agent response format matches schema

**Issue**: Configuration not loading
- Solution: Check .env file exists and is readable

## Support & Contributing

For issues, questions, or contributions, please refer to the project documentation.

---

**Version**: 1.0.0  
**Last Updated**: 2024  
**Status**: Production Ready
