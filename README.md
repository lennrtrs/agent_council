# Agent Council

A multi-agent advisory system that provides collaborative advice through simulated councils of fictional characters and media personalities, powered by AI.

## Overview

Agent Council allows users to present problems to councils (e.g., Jedi Council, Elrond's Council) moderated by selectable personalities. The system uses multiple AI agents orchestrated through AutoGen to provide thoughtful, character-driven advice.

## Features

- 🤖 **Multi-Agent Conversations**: Agents with distinct personalities debate and provide advice
- 🎭 **Fictional Councils**: Pre-configured councils from popular media (Jedi, etc.)
- 👔 **Professional Moderators**: Various moderator personalities to guide discussions
- 🔄 **Real-time Streaming**: Server-Sent Events for live conversation updates
- 📊 **Session Management**: Distributed state management with Redis
- 💾 **Conversation History**: Full message persistence in MongoDB
- 🛡️ **Production Ready**: Circuit breakers, retries, resource limits
- 🔌 **Extensible**: Easy to add new councils and moderators via YAML

## Architecture

This project follows a monorepo structure with a production-ready architecture:

- **Frontend**: Vanilla JavaScript + Vite + Tailwind CSS + Nginx
- **Backend**: FastAPI + Python 3.12
- **Agent Framework**: AutoGen AgentChat
- **LLM Provider**: OpenRouter API
- **Session State**: Redis
- **Data Persistence**: MongoDB
- **Streaming**: Server-Sent Events (SSE)

See [ARCHITECTURE_REFINED.md](ARCHITECTURE_REFINED.md) for detailed architecture documentation.

## Quick Start

### Prerequisites

- Docker and Docker Compose
- OpenRouter API key ([get one here](https://openrouter.ai/))
- Git

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd agent_council
```

### 2. Set Up Environment

```bash
# Copy environment template
cp .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=your_key_here
```

### 3. Start the Services

```bash
# Start all services (frontend, backend, MongoDB, Redis)
docker-compose up -d

# Watch logs
docker-compose logs -f
```

### 4. Access the Application

**Web Interface** (recommended):
- Open http://localhost:3000 in your browser
- Select a council (e.g., "Council of Jedi Prompts")
- Select a moderator (e.g., "MarkusLanz")
- Enter your question (minimum 10 characters)
- Click "Start Council Session"
- Watch the live conversation stream!

**API Documentation**:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 5. Using the API Directly (Optional)

```bash
# Check health
curl http://localhost:8000/health

# List available councils
curl http://localhost:8000/api/v1/councils

# List available moderators
curl http://localhost:8000/api/v1/moderators

# Create a session
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "council_id": "jedi_prompts",
    "moderator_id": "markus_lanz",
    "user_question": "Should I pursue a career change to software development?",
    "config": {
      "max_messages": 10
    }
  }'

# Stream the conversation (replace {session_id})
curl -N http://localhost:8000/api/v1/sessions/{session_id}/stream
```

## Project Structure

```
agent_council/
├── frontend/                   # Web frontend application
│   ├── src/
│   │   ├── api/               # API client and streaming
│   │   ├── components/        # Reusable UI components
│   │   ├── pages/             # Page views (home, session)
│   │   ├── state/             # State management
│   │   ├── utils/             # Utility functions
│   │   └── main.js            # Application entry point
│   ├── nginx.conf             # Nginx configuration
│   ├── Dockerfile             # Frontend Docker build
│   ├── vite.config.js         # Vite build configuration
│   └── package.json           # Frontend dependencies
├── backend/                    # FastAPI backend service
│   ├── app/
│   │   ├── api/               # API routes and endpoints
│   │   ├── core/              # Core business logic
│   │   ├── models/            # Data models
│   │   ├── repositories/      # Data access layer
│   │   ├── services/          # Business services
│   │   └── main.py           # Application entry point
│   ├── personas/
│   │   ├── councils/         # Council YAML configurations
│   │   └── moderators/       # Moderator YAML configurations
│   ├── Dockerfile
│   └── pyproject.toml
├── docker-compose.yml         # Docker Compose configuration
├── .env.example               # Environment variables template
└── README.md                 # This file
```

## Application URLs

Once running, access:

- **Web Application**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **Health Check**: http://localhost:8000/health

### Key Endpoints

- `GET /api/v1/councils` - List available councils
- `GET /api/v1/moderators` - List available moderators
- `POST /api/v1/sessions` - Create a new conversation session
- `GET /api/v1/sessions/{id}/stream` - Stream conversation (SSE)
- `GET /api/v1/sessions/{id}/messages` - Get conversation history
- `DELETE /api/v1/sessions/{id}` - Terminate session

## Adding Custom Personas

### Add a New Council

Create a YAML file in `backend/personas/councils/`:

```yaml
# backend/personas/councils/avengers.yaml
tony_stark:
  name: "TonyStark"
  system_message: |
    You are Tony Stark, genius billionaire inventor.

    Role:
    - Innovative problem solver
    - Tech expert

    Characteristics:
    - Confident and witty
    - Pragmatic and results-driven

    Language specifics:
    - Use casual, clever language
    - Include pop culture references

steve_rogers:
  name: "SteveRogers"
  system_message: |
    You are Steve Rogers, Captain America.

    Role:
    - Moral compass
    - Strategic leader

    Characteristics:
    - Principled and honorable
    - Team-oriented

    Language specifics:
    - Speak with integrity
    - Reference values and ethics
```

### Add a New Moderator

Create or edit a YAML file in `backend/personas/moderators/`:

```yaml
# backend/personas/moderators/english_moderators.yaml
john_oliver:
  name: "JohnOliver"
  system_message: |
    You are John Oliver, satirical news host.

    Role:
    - Investigative moderator
    - Critical questioner

    Characteristics:
    - Sharp wit and humor
    - Deep analysis

    Language specifics:
    - Speak in English
    - Use British humor
    - Ask probing questions
  language: "en"
```

Restart the backend to load new personas:

```bash
docker-compose restart backend
```

## Configuration

All configuration is managed through environment variables. Key settings:

| Variable | Default | Description |
|----------|---------|-------------|
| `OPENROUTER_API_KEY` | - | **Required**: Your OpenRouter API key |
| `DEFAULT_MAX_MESSAGES` | 10 | Max messages per session |
| `DEFAULT_MAX_TOKENS` | 4000 | Max tokens per session |
| `DEFAULT_MAX_COST` | 0.10 | Max cost per session ($) |
| `DEFAULT_MODEL` | x-ai/grok-4-fast:free | Default LLM model |
| `REDIS_SESSION_TTL` | 3600 | Session expiration (seconds) |

See [.env.example](.env.example) for all available options.

## Development

### Backend Development

```bash
cd backend

# Install dependencies
pip install uv
uv pip install -e ".[dev]"

# Start dependencies (MongoDB, Redis)
docker-compose up -d mongodb redis

# Run backend locally
export OPENROUTER_API_KEY=your_key_here
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start dev server (requires backend running)
npm run dev

# Build for production
npm run build

# Preview production build
npm run preview
```

### Running Tests

```bash
# Backend tests
cd backend
pytest

# Frontend (no tests yet)
cd frontend
# TODO: Add tests
```

### Code Quality

```bash
# Backend
cd backend
black app/              # Format
ruff check app/         # Lint
mypy app/              # Type check

# Frontend
cd frontend
npm run build          # Checks for build errors
```

## Monitoring

The backend uses structured JSON logging. View logs:

```bash
# All services
docker-compose logs -f

# Backend only
docker-compose logs -f backend

# MongoDB only
docker-compose logs -f mongodb
```

Example log entry:

```json
{
  "event": "session_created",
  "timestamp": "2026-01-02T18:00:00Z",
  "level": "info",
  "session_id": "abc-123",
  "council_id": "jedi_council",
  "moderator_id": "markus_lanz"
}
```

## Troubleshooting

### Service Won't Start

Check service health:

```bash
docker-compose ps
docker-compose logs

# Check specific service
docker-compose logs frontend
docker-compose logs backend
```

### Frontend Not Loading

Check if frontend is running and healthy:

```bash
# Check frontend status
docker-compose ps frontend

# Check frontend logs
docker-compose logs frontend

# Test health endpoint
curl http://localhost:3000/health

# Rebuild if needed
docker-compose build frontend
docker-compose up -d frontend
```

### Council/Moderator Selection Not Working

This was a common issue - ensure the frontend has been rebuilt with the latest fixes:

```bash
docker-compose build frontend
docker-compose up -d frontend
```

The issue was field name mismatches between the API (`council_id`, `moderator_id`) and frontend code (`id`).

### MongoDB Connection Issues

Ensure MongoDB is healthy:

```bash
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"
```

### Redis Connection Issues

Test Redis connection:

```bash
docker-compose exec redis redis-cli ping
```

### LLM API Errors

Verify your API key:

```bash
curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  https://openrouter.ai/api/v1/models | jq
```

### Environment Variables Not Applied

After changing .env, rebuild and restart affected services:

```bash
docker-compose down
docker-compose up -d
```

### Persona Loading Errors

Validate YAML syntax:

```bash
python -c "import yaml; print(yaml.safe_load(open('backend/personas/councils/jedi_prompts.yaml')))"
```

## Roadmap

### Phase 1: MVP ✅
- ✅ Multi-agent orchestration
- ✅ Session management
- ✅ Basic councils and moderators
- ✅ SSE streaming
- ✅ Docker deployment
- ✅ Web frontend UI
- ✅ Real-time conversation streaming

### Phase 2: Enhancements
- [ ] User authentication
- [ ] Custom council creation UI
- [ ] Conversation export (PDF/MD)
- [ ] Analytics dashboard
- [ ] Session history/replay
- [ ] Frontend tests
- [ ] More council personalities

### Phase 3: Production
- [ ] Multi-tenancy
- [ ] Rate limiting
- [ ] Advanced AI features (RAG, memory)
- [ ] CDN integration
- [ ] Performance monitoring
- [ ] Enterprise features

## Contributing

Contributions are welcome! Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

See [LICENSE](LICENSE) file for details.

## Support

For issues and questions:

- **Issues**: [GitHub Issues](https://github.com/your-repo/issues)
- **Discussions**: [GitHub Discussions](https://github.com/your-repo/discussions)

## Acknowledgments

- Built with [FastAPI](https://fastapi.tiangolo.com/)
- Multi-agent framework: [AutoGen](https://github.com/microsoft/autogen)
- LLM API: [OpenRouter](https://openrouter.ai/)
