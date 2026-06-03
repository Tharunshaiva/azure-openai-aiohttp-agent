# Quick Start Guide

## 5-Minute Setup

### 1. Install Dependencies
```bash
# Activate virtual environment
.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # macOS/Linux

# Install packages
uv  pip install -r requirements.txt
```

### 2. Configure Environment
```bash
# Copy template
cp .env.example .env

# Edit .env with your Azure OpenAI credentials
# Required fields:
# - AZURE_OPENAI_API_KEY
# - AZURE_OPENAI_ENDPOINT
# - AZURE_OPENAI_DEPLOYMENT_ID
```

### 3. Verify Setup
```bash
# Check environment
python dev.py check-env

# Test connection
python dev.py test
```

### 4. Start Server
```bash
# Option 1: Direct
python main.py

# Option 2: Using dev script
python dev.py server
```

Server starts at `http://localhost:8080`

---

## Test the API

### Health Check
```bash
curl http://localhost:8080/health
```

### Chat Endpoint
```bash
curl -X POST http://localhost:8080/api/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello! What is AI?"}'
```

### Research Endpoint
```bash
curl -X POST http://localhost:8080/api/research \
  -H "Content-Type: application/json" \
  -d '{"query": "Latest AI advances"}'
```

### Using Python Client
```bash
python test_client.py
```

---

## Key Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| GET | `/health` | Health check |
| POST | `/api/chat` | Chat with assistant |
| POST | `/api/research` | Conduct research |

---

## File Structure Overview

```
project/
├── app/                  # Main application
│   ├── config/          # Configuration
│   ├── core/            # Core clients
│   ├── agents/          # Agent system
│   ├── services/        # Business logic
│   ├── handlers/        # HTTP handlers
│   ├── schemas/         # Data models
│   └── utils/           # Utilities
├── main.py              # Entry point
├── dev.py               # Development tools
├── test_client.py       # API tester
├── requirements.txt     # Dependencies
├── .env.example         # Config template
├── README_NEW.md        # Full documentation
└── ARCHITECTURE.md      # Architecture guide
```

---

## Common Commands

```bash
# Development
python dev.py server              # Start server
python dev.py check-env           # Check configuration
python dev.py test                # Test connection
python dev.py install             # Install dependencies

# Testing
python test_client.py             # Test all endpoints
curl http://localhost:8080/health # Health check

# Code
python -m black app/              # Format code
python -m pytest                  # Run tests (if configured)
```

---

## Next Steps

1. **Customize Agents**: Edit `app/agents/definitions.py`
2. **Add Endpoints**: Create handlers in `app/handlers/`
3. **Extend Services**: Add logic in `app/services/`
4. **Deploy**: Use Docker or your cloud platform
5. **Monitor**: Add logging and tracing integrations

---

## Troubleshooting

**"No module named 'app'"**
- Solution: Run from project root directory

**"Missing required variables"**
- Solution: Check .env file and run `python dev.py check-env`

**"Connection refused"**
- Solution: Verify Azure OpenAI endpoint is correct

**"Timeout errors"**
- Solution: Increase AGENT_TIMEOUT in .env

---

## Documentation

- **README_NEW.md**: Full user documentation
- **ARCHITECTURE.md**: Technical architecture details
- **dev.py**: Development helper utilities

---

Happy coding! 🚀
