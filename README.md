# Azure OpenAI Agent Framework with aiohttp

A production-ready implementation of the **OpenAI Agent Framework SDK** with Azure OpenAI integration and aiohttp web server.

## Features

- 🤖 **OpenAI Agent Framework**: Uses the official `agents` SDK with `Runner.run()` pattern
- 🔀 **Multi-Agent Orchestration**: Coordinate multiple specialized agents
- 📊 **Tracing Support**: Built-in trace tracking with `trace()` and `gen_trace_id()`
- 🎯 **Structured Outputs**: Type-safe responses using Pydantic models
- ⚡ **Async/Await**: Full async support with aiohttp
- 🔐 **Azure OpenAI**: Seamless integration with Azure OpenAI endpoints
- 📡 **REST API**: Multiple endpoints for different agent capabilities

## What is the OpenAI Agent Framework?

The Agent Framework is OpenAI's official SDK for building agentic applications. Unlike simple function calling:
- Agents handle their own loop management
- `Runner.run()` executes agents asynchronously
- Built-in support for structured outputs with Pydantic
- Native tracing and monitoring
- Designed for multi-agent orchestration

## Project Structure

```
.
├── agent.py              # CLI agent (basic setup)
├── async_agent.py        # Web server with Agent Framework (RECOMMENDED)
├── agents_framework.py    # Multi-agent research orchestration example
├── requirements.txt      # Dependencies
├── .env.example         # Environment template
└── README.md           # This file
```

## Installation

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

**Key packages:**
- `agents>=0.0.11` - OpenAI Agent Framework SDK
- `openai>=1.32.0` - OpenAI SDK for Azure integration
- `aiohttp>=3.9.0` - Async web server
- `pydantic>=2.0.0` - Type validation

### 2. Set Up Azure OpenAI

Copy `.env.example` to `.env`:

```bash
cp .env.example .env
```

Fill in your Azure credentials:
```env
AZURE_OPENAI_API_KEY=your-api-key
AZURE_OPENAI_ENDPOINT=https://your-resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_ID=your-deployment-name
AZURE_OPENAI_API_VERSION=2024-08-01-preview
```

## Usage

### Option 1: Web Server with Agent Framework (RECOMMENDED)

```bash
python async_agent.py
```

Server runs on `http://localhost:8000`

**Available Endpoints:**

1. **Health Check**
   ```bash
   curl http://localhost:8000/health
   ```

2. **Chat with Assistant Agent**
   ```bash
   curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "Explain quantum computing"}'
   ```

3. **Analyze Tasks**
   ```bash
   curl -X POST http://localhost:8000/analyze \
     -H "Content-Type: application/json" \
     -d '{"task": "Create a REST API"}'
   ```

4. **Generate Code**
   ```bash
   curl -X POST http://localhost:8000/generate-code \
     -H "Content-Type: application/json" \
     -d '{"requirement": "Function to sort a list", "language": "python"}'
   ```

### Option 2: Multi-Agent Research Orchestration

```bash
python agents_framework.py
```

Demonstrates:
- Planner agent creating search strategies
- Researcher agents conducting research
- Writer agent synthesizing findings
- Quality checker validating output
- Built-in tracing with OpenAI Platform integration

### Option 3: Interactive CLI

```bash
python agent.py
```

Simple interactive agent for testing.

## Core Concepts

### Agent Definition

```python
from agents import Agent

my_agent = Agent(
    name="my-agent",
    instructions="Your system prompt here...",
    model="gpt-4",
)
```

### Running Agents

```python
from agents import Runner

result = await Runner.run(my_agent, "User input here")
response = result.final_output_as(MyResponseModel)
```

### Structured Outputs

```python
from pydantic import BaseModel, Field

class MyResponse(BaseModel):
    answer: str = Field(description="The answer")
    reasoning: str = Field(description="Why")
```

### Tracing

```python
from agents import trace, gen_trace_id

trace_id = gen_trace_id()
with trace("Task Name", trace_id=trace_id):
    result = await Runner.run(agent, input)
    # View at: https://platform.openai.com/traces/trace?trace_id={trace_id}
```

## Architecture

### Agent Framework Loop

```
User Input
    ↓
[Runner.run(agent, input)]
    ↓
Agent generates response with tools/structured output
    ↓
[Tool calls executed if needed]
    ↓
Final output returned
    ↓
[result.final_output_as(ModelClass)]
    ↓
Structured response
```

### Multi-Agent Orchestration

```
ResearchManager.run(query)
    ├── Planner Agent (create search plan)
    ├── Researcher Agents (parallel searches)
    ├── Writer Agent (synthesize findings)
    └── Checker Agent (quality validation)
```

## Configuration

### Environment Variables

```env
# Azure OpenAI
AZURE_OPENAI_API_KEY=your-key
AZURE_OPENAI_ENDPOINT=https://resource.openai.azure.com/
AZURE_OPENAI_DEPLOYMENT_ID=gpt-4
AZURE_OPENAI_API_VERSION=2024-08-01-preview

# Server
PORT=8000
```

### Agent Model Selection

Change model in agent definitions:
```python
agent = Agent(
    name="my-agent",
    instructions="...",
    model="gpt-4",  # or "gpt-4-turbo", etc.
)
```

## Examples

### Create a Simple Agent

```python
from agents import Agent, Runner
from pydantic import BaseModel

class Answer(BaseModel):
    answer: str

agent = Agent(
    name="qa",
    instructions="Answer questions accurately",
    model="gpt-4"
)

result = await Runner.run(agent, "What is AI?")
answer = result.final_output_as(Answer)
print(answer.answer)
```

### Multi-Agent Workflow

```python
search_result = await Runner.run(searcher, query)
analysis = await Runner.run(analyzer, search_result.final_output)
report = await Runner.run(writer, analysis.final_output)
```

### API Integration

```python
async def chat_handler(request):
    data = await request.json()
    result = await Runner.run(agent, data["message"])
    return web.json_response({
        "response": result.final_output_as(Response).answer
    })
```

## Monitoring & Tracing

### View Traces

All agent runs are automatically traced. View them at:
```
https://platform.openai.com/traces
```

### Access trace_id

The API responses include `trace_id`:
```json
{
  "response": "...",
  "trace_id": "abc123..."
}
```

View specific trace:
```
https://platform.openai.com/traces/trace?trace_id={trace_id}
```

## Best Practices

1. **Use Structured Outputs**: Define Pydantic models for all agent responses
2. **Add Tracing**: Wrap important operations with `trace()`
3. **Async Everything**: Use async/await throughout
4. **Type Hints**: Leverage Python type hints for better IDE support
5. **Error Handling**: Wrap `Runner.run()` calls in try/except
6. **Parallel Execution**: Use `asyncio.gather()` for concurrent agents

## Troubleshooting

### Import Error: `No module named 'agents'`
```bash
pip install agents>=0.0.11
```

### Azure OpenAI Connection Error
- Verify API key and endpoint in `.env`
- Check API version compatibility
- Ensure deployment exists in Azure

### Response Parsing Error
- Ensure Pydantic model matches agent output
- Check model field descriptions are clear
- Verify agent instructions mention the output format

## Advanced Features

### Custom Tool Integration
Agents can call tools via function calling patterns supported by the framework.

### Streaming Responses
Use `result.stream_events()` for real-time output.

### Batch Processing
Run multiple queries with `asyncio.gather()`:
```python
results = await asyncio.gather(
    Runner.run(agent, query1),
    Runner.run(agent, query2),
)
```

## Resources

- [OpenAI Agent Framework Docs](https://platform.openai.com/docs/agents)
- [OpenAI Python SDK](https://github.com/openai/openai-python)
- [Azure OpenAI Docs](https://learn.microsoft.com/en-us/azure/ai-services/openai/)
- [aiohttp Documentation](https://docs.aiohttp.org/)

## License

MIT
