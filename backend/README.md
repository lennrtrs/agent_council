# Agent Council Backend

Multi-agent advisory council backend service built with FastAPI, AutoGen, and Redis.

## Architecture

This backend follows the refined architecture documented in [ARCHITECTURE_REFINED.md](../ARCHITECTURE_REFINED.md):

- **FastAPI** for REST API endpoints
- **Redis** for distributed session state management
- **MongoDB** for message persistence
- **AutoGen** for multi-agent orchestration
- **OpenRouter** for LLM API access

## Features

- ✅ Distributed session state with Redis
- ✅ Individual message persistence in MongoDB
- ✅ Circuit breaker and retry logic for LLM calls
- ✅ Server-Sent Events (SSE) streaming with resume capability
- ✅ Async persona loading with hot-reload support
- ✅ Resource limits (tokens, cost, duration)
- ✅ Comprehensive structured logging
- ✅ Production-ready error handling

## Quick Start

### Prerequisites

- Python 3.12+
- Docker and Docker Compose
- OpenRouter API key

### Local Development with Docker Compose

1. **Set up environment variables:**

```bash
cp ../.env.example ../.env
# Edit .env and add your OPENROUTER_API_KEY
```

2. **Start all services:**

```bash
cd ..
docker-compose up -d
```

3. **Check health:**

```bash
curl http://localhost:8000/health
```

4. **View logs:**

```bash
docker-compose logs -f backend
```

### Local Development without Docker

1. **Install dependencies:**

```bash
pip install uv
uv pip install -e .
```

2. **Start MongoDB and Redis:**

```bash
docker run -d -p 27017:27017 mongo:7.0
docker run -d -p 6379:6379 redis:7-alpine
```

3. **Set environment variables:**

```bash
export OPENROUTER_API_KEY=your_key_here
export MONGODB_URL=mongodb://localhost:27017
export REDIS_URL=redis://localhost:6379/0
export PERSONAS_DIRECTORY=personas
```

4. **Run the application:**

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, visit:

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc

## API Endpoints

### Councils

- `GET /api/v1/councils` - List all councils
- `GET /api/v1/councils/{council_id}` - Get council details

### Moderators

- `GET /api/v1/moderators` - List all moderators
- `GET /api/v1/moderators/{moderator_id}` - Get moderator details

### Sessions

- `POST /api/v1/sessions` - Create new session
- `GET /api/v1/sessions/{session_id}/stream` - Stream conversation (SSE)
- `GET /api/v1/sessions/{session_id}/messages` - Get message history
- `DELETE /api/v1/sessions/{session_id}` - Terminate session

### Health

- `GET /health` - Health check endpoint

## Example Usage

### 1. List available councils

```bash
curl http://localhost:8000/api/v1/councils
```

### 2. Create a session

```bash
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "council_id": "jedi_council",
    "moderator_id": "markus_lanz",
    "user_question": "Should I change my career to become a software developer?",
    "config": {
      "max_messages": 10,
      "max_tokens": 4000,
      "temperature": 0.7
    }
  }'
```

### 3. Stream the conversation

```bash
curl -N http://localhost:8000/api/v1/sessions/{session_id}/stream
```

## Project Structure

```
backend/
├── app/
│   ├── api/
│   │   ├── v1/routes/          # API route handlers
│   │   └── dependencies.py     # Dependency injection
│   ├── core/
│   │   ├── session/            # Session management
│   │   ├── agents/             # Agent orchestration
│   │   ├── streaming/          # SSE streaming
│   │   └── llm/                # LLM client pool
│   ├── models/
│   │   └── domain/             # Domain models
│   ├── repositories/           # Data access layer
│   ├── services/               # Business logic
│   ├── schemas/                # Request/response schemas
│   ├── utils/                  # Utilities and errors
│   ├── config.py               # Configuration
│   └── main.py                 # Application entry point
├── personas/
│   ├── councils/               # Council YAML files
│   └── moderators/             # Moderator YAML files
├── tests/                      # Test files
├── Dockerfile
├── pyproject.toml
└── README.md
```

## Configuration

All configuration is managed through environment variables. See [.env.example](../.env.example) for all available options.

Key settings:

- `OPENROUTER_API_KEY` - Required for LLM access
- `DEFAULT_MAX_MESSAGES` - Maximum messages per session (default: 10)
- `DEFAULT_MAX_TOKENS` - Maximum tokens per session (default: 4000)
- `DEFAULT_MAX_COST` - Maximum cost per session (default: $0.10)
- `REDIS_SESSION_TTL` - Session expiration time in seconds (default: 3600)

## Adding New Personas

### Add a Council

Create a YAML file in `personas/councils/`:

```yaml
# personas/councils/my_council.yaml
member_1:
  name: "Member One"
  system_message: |
    You are Member One...

member_2:
  name: "Member Two"
  system_message: |
    You are Member Two...
```

The file will be automatically loaded on startup. Council ID will be the filename (without .yaml).

### Add a Moderator

Create a YAML file in `personas/moderators/`:

```yaml
# personas/moderators/my_moderators.yaml
moderator_1:
  name: "Moderator One"
  system_message: |
    You are a moderator...
  language: "en"
```

## Monitoring

The application uses structured JSON logging. All logs include:

- Timestamp
- Log level
- Event name
- Contextual data (session_id, user_id, etc.)

Example log entry:

```json
{
  "event": "session_created",
  "timestamp": "2026-01-02T18:00:00Z",
  "level": "info",
  "session_id": "uuid",
  "council_id": "jedi_council",
  "moderator_id": "markus_lanz"
}
```

## Troubleshooting

### Connection Errors

If you see connection errors to MongoDB or Redis, ensure the services are running:

```bash
docker-compose ps
```

### Persona Loading Errors

Check that persona YAML files are valid:

```bash
python -c "import yaml; yaml.safe_load(open('personas/councils/jedi_council.yaml'))"
```

### LLM API Errors

Verify your OpenRouter API key is set correctly:

```bash
curl -H "Authorization: Bearer $OPENROUTER_API_KEY" https://openrouter.ai/api/v1/models
```

## Development

### Running Tests

```bash
pytest
```

### Code Quality

```bash
# Format code
black app/

# Lint
ruff check app/

# Type checking
mypy app/
```

## License

See [LICENSE](../LICENSE) file.
