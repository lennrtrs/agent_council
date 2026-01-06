# Quick Start Guide

Get Agent Council running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- OpenRouter API key ([sign up here](https://openrouter.ai/))
- Git (to clone the repo)

## Step-by-Step Setup

### 1. Configure Environment

```bash
# Copy the environment template
cp .env.example .env

# Edit .env and add your OpenRouter API key
# Use your favorite editor (nano, vim, code, notepad, etc.)
nano .env
```

**Required:** Set `OPENROUTER_API_KEY=your_actual_key_here`

### 2. Start Services

```bash
# Start all services in detached mode
docker-compose up -d

# This will start:
# - Frontend (Web UI on port 3000)
# - Backend (FastAPI on port 8000)
# - MongoDB (port 27017)
# - Redis (port 6379)
```

### 3. Access the Application

**Option A: Use the Web Interface** (Recommended)

Open your browser and go to:
- **http://localhost:3000**

Then:
1. Select a council (e.g., "Council of Jedi Prompts")
2. Select a moderator (e.g., "MarkusLanz")
3. Enter your question (minimum 10 characters)
4. Click "Start Council Session"
5. Watch the live conversation stream!

**Option B: Use the API Directly**

View the interactive API documentation:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### 4. Verify Everything is Running

```bash
# Check service status
docker-compose ps

# All services should show "healthy" or "running"

# Test frontend
curl http://localhost:3000/health

# Test backend
curl http://localhost:8000/health

# Check logs
docker-compose logs -f
```

Expected backend health response:
```json
{
  "status": "healthy",
  "mongodb": true,
  "redis": true,
  "timestamp": "2026-01-02T..."
}
```

### 5. Create Your First Session

```bash
# Create a session
curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{
    "council_id": "jedi_prompts",
    "moderator_id": "markus_lanz",
    "user_question": "Should I learn Python or JavaScript as my first programming language?",
    "config": {
      "max_messages": 10,
      "temperature": 0.7
    }
  }' | jq

# Save the session_id from the response!
```

### 6. Watch the Conversation Stream

```bash
# Replace {session_id} with your actual session ID
curl -N http://localhost:8000/api/v1/sessions/{session_id}/stream

# You'll see Server-Sent Events streaming in real-time:
# event: message
# data: {"message_id":"...","source":"Moderator_MarkusLanz","content":"..."}
#
# event: message
# data: {"message_id":"...","source":"MaceWindu","content":"..."}
# ...
```

### 7. Get Message History

```bash
# After the stream completes, get full history
curl http://localhost:8000/api/v1/sessions/{session_id}/messages | jq
```

## Troubleshooting

### Services Won't Start

```bash
# Check what's wrong
docker-compose logs

# Restart services
docker-compose down
docker-compose up -d
```

### "Connection refused" Errors

Wait 30 seconds for services to fully start, especially MongoDB:

```bash
# Watch logs
docker-compose logs -f

# Wait for: "MongoDB started" and "application_started"
```

### API Key Issues

```bash
# Verify your key is set
docker-compose exec backend env | grep OPENROUTER_API_KEY

# If empty, edit .env and restart
docker-compose restart backend
```

### MongoDB or Redis Connection Issues

```bash
# Test MongoDB
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"

# Test Redis
docker-compose exec redis redis-cli ping

# Should both return "ok" or "PONG"
```

## Stopping Services

```bash
# Stop but keep data
docker-compose stop

# Stop and remove containers (keeps volumes)
docker-compose down

# Stop and remove everything including data
docker-compose down -v
```

## Next Steps

- **Read the full documentation**: [README.md](../README.md)
- **Explore the architecture**: [ARCHITECTURE_REFINED.md](../ARCHITECTURE_REFINED.md)
- **Add custom personas**: See [backend/README.md](../backend/README.md)
- **Customize the frontend**: See [frontend/README.md](../frontend/README.md)

## Common API Workflows

### Workflow 1: Simple Q&A Session

```bash
# 1. Create session
SESSION=$(curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{"council_id":"jedi_prompts","moderator_id":"markus_lanz","user_question":"Your question?"}' \
  | jq -r '.session_id')

# 2. Stream it
curl -N http://localhost:8000/api/v1/sessions/$SESSION/stream
```

### Workflow 2: Get History Later

```bash
# Create session without streaming
SESSION=$(curl -X POST http://localhost:8000/api/v1/sessions \
  -H "Content-Type: application/json" \
  -d '{"council_id":"jedi_prompts","moderator_id":"markus_lanz","user_question":"Your question?"}' \
  | jq -r '.session_id')

# Wait a bit...
sleep 60

# Get the conversation history
curl http://localhost:8000/api/v1/sessions/$SESSION/messages | jq
```

### Workflow 3: Resume Interrupted Stream

```bash
# Start streaming
curl -N http://localhost:8000/api/v1/sessions/$SESSION/stream

# If interrupted, resume from last message
curl -N "http://localhost:8000/api/v1/sessions/$SESSION/stream?last_message_id={last_id}"
```

## Development Mode

To run the backend locally without Docker:

```bash
cd backend

# Install dependencies
pip install uv
uv pip install -e .

# Start only DB services
docker-compose up -d mongodb redis

# Run backend
export OPENROUTER_API_KEY=your_key
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

## Getting Help

- **Check logs**: `docker-compose logs -f backend`
- **Health check**: `curl http://localhost:8000/health`
- **API docs**: http://localhost:8000/docs
- **Full README**: [README.md](README.md)
- **Implementation details**: [IMPLEMENTATION_SUMMARY.md](IMPLEMENTATION_SUMMARY.md)

## API Reference Quick Card

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/health` | GET | Check system health |
| `/api/v1/councils` | GET | List councils |
| `/api/v1/councils/{id}` | GET | Get council details |
| `/api/v1/moderators` | GET | List moderators |
| `/api/v1/moderators/{id}` | GET | Get moderator details |
| `/api/v1/sessions` | POST | Create new session |
| `/api/v1/sessions/{id}/stream` | GET | Stream conversation (SSE) |
| `/api/v1/sessions/{id}/messages` | GET | Get message history |
| `/api/v1/sessions/{id}` | DELETE | Terminate session |

Happy coding! 🚀
