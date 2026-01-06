# Getting Started with Agent Council

Complete guide to running the full-stack Agent Council application.

## Quick Start

```bash
# 1. Clone the repository (if not already done)
git clone https://github.com/your-username/agent-council.git
cd agent-council

# 2. Configure environment
cp .env.example .env
# Edit .env and add your OPENROUTER_API_KEY

# 3. Start all services with Docker Compose
docker-compose up -d

# 4. Wait for services to be healthy (~30 seconds)
docker-compose ps

# 5. Access the application
# Frontend: http://localhost:3000
# Backend API: http://localhost:8000
# API Docs: http://localhost:8000/docs
```

## Services

The application consists of 4 services:

| Service | Port | Description |
|---------|------|-------------|
| Frontend | 3000 | Web UI (Nginx + Vanilla JS) |
| Backend | 8000 | FastAPI REST API |
| MongoDB | 27017 | Message persistence |
| Redis | 6379 | Session state management |

## Architecture

```
┌─────────────┐
│   Browser   │
└──────┬──────┘
       │ HTTP / SSE
       ↓
┌─────────────────────────────┐
│  Frontend (Nginx)           │
│  - Static HTML/CSS/JS       │
│  - Reverse proxy to backend │
└──────────┬──────────────────┘
           │ /api proxy
           ↓
┌─────────────────────────────┐
│  Backend (FastAPI)          │
│  - REST API endpoints       │
│  - SSE streaming            │
│  - Agent orchestration      │
└─────┬────────────┬──────────┘
      │            │
      ↓            ↓
┌──────────┐  ┌────────┐
│ MongoDB  │  │ Redis  │
└──────────┘  └────────┘
```

## Development

### Frontend Development

```bash
cd frontend

# Install dependencies
npm install

# Start development server (with hot reload)
npm run dev
# Opens on http://localhost:3000
# API calls proxied to http://localhost:8000

# Build for production
npm run build

# Preview production build
npm run preview
```

### Backend Development

```bash
cd backend

# Create virtual environment
python3 -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# Install dependencies
pip install -e .

# Start only database services
docker-compose up -d mongodb redis

# Run backend locally
export OPENROUTER_API_KEY=your_key
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Running Tests

```bash
# Backend tests
cd backend
./run_tests.sh

# Or with pytest directly
pytest tests/ -v
```

## Usage

### 1. Select a Council

Choose from available advisory councils:
- **Jedi Council** - Wisdom from Star Wars Jedi Masters
- More councils can be added in `backend/personas/councils/`

### 2. Select a Moderator

Choose a moderator to guide the discussion:
- **Markus Lanz** - German talk show host style
- **Maybrit Illner** - Political discussion moderator
- **Frank Plasberg** - Balanced, analytical moderator

### 3. Ask Your Question

Enter your question or problem (minimum 10 characters)

### 4. Watch the Conversation

See the council members discuss your question in real-time:
- Messages stream live via Server-Sent Events (SSE)
- Each member provides their perspective
- The moderator summarizes and concludes

## Configuration

### Environment Variables

Edit `.env` to customize:

```bash
# Required
OPENROUTER_API_KEY=your_key_here

# Optional - Model selection
DEFAULT_MODEL=x-ai/grok-4-fast:free  # or anthropic/claude-3.5-sonnet

# Optional - Session limits
DEFAULT_MAX_MESSAGES=10
DEFAULT_MAX_TOKENS=4000
DEFAULT_TEMPERATURE=0.7
```

### Available Models

Free models:
- `x-ai/grok-4-fast:free`
- `meta-llama/llama-3.3-70b-instruct`

Paid models (higher quality):
- `anthropic/claude-3.5-sonnet`
- `openai/gpt-4-turbo`
- `google/gemini-pro`

See [OpenRouter](https://openrouter.ai/models) for full list.

## Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs

# Restart services
docker-compose down
docker-compose up -d
```

### Backend connection errors

```bash
# Verify backend is healthy
curl http://localhost:8000/health

# Check backend logs
docker-compose logs backend

# Restart backend
docker-compose restart backend
```

### Frontend can't reach backend

```bash
# Check if backend is running
docker-compose ps

# Test API directly
curl http://localhost:8000/api/v1/councils

# Check frontend logs
docker-compose logs frontend
```

### Database connection issues

```bash
# Test MongoDB
docker-compose exec mongodb mongosh --eval "db.adminCommand('ping')"

# Test Redis
docker-compose exec redis redis-cli ping

# Should return "ok" or "PONG"
```

### Stream not working

1. Check browser console for errors
2. Verify SSE connection in Network tab
3. Check backend logs for stream errors
4. Try refreshing the page

### API key issues

```bash
# Verify key is set in backend container
docker-compose exec backend env | grep OPENROUTER_API_KEY

# If empty, edit .env and restart
docker-compose restart backend
```

## Adding Custom Personas

### Add a New Council

1. Create YAML file in `backend/personas/councils/`:

```yaml
# backend/personas/councils/my_council.yaml
id: my_council
name: My Custom Council
description: Your council description
members:
  - id: member1
    name: Member One
    role: Expert
    system_prompt: |
      You are Member One, an expert in...
```

2. Restart backend:
```bash
docker-compose restart backend
```

### Add a New Moderator

1. Add to `backend/personas/moderators/german_moderators.yaml`:

```yaml
- id: my_moderator
  name: My Moderator
  role: moderator
  style: Professional and balanced
  system_prompt: |
    You are a skilled moderator who...
```

2. Restart backend:
```bash
docker-compose restart backend
```

## Stopping Services

```bash
# Stop but keep data
docker-compose stop

# Stop and remove containers (keeps volumes/data)
docker-compose down

# Stop and remove everything including data
docker-compose down -v
```

## Performance Tips

1. **Use free models for testing** - `x-ai/grok-4-fast:free`
2. **Limit messages** - Set `DEFAULT_MAX_MESSAGES=5` for faster sessions
3. **Monitor costs** - Check OpenRouter dashboard
4. **Clean old data** - Periodically clear MongoDB messages

## Security Notes

- **Never commit `.env`** - Contains API keys
- **Use environment variables** - Not hardcoded keys
- **HTTPS in production** - Use reverse proxy (Nginx/Caddy)
- **Rate limiting** - Built into backend (configurable)

## Production Deployment

For production deployment, consider:

1. **Use HTTPS** - Add SSL certificate to Nginx
2. **Set LOG_LEVEL=INFO** - Reduce verbose logging
3. **Set DEBUG=False** - Disable debug mode
4. **Use paid models** - Better quality responses
5. **Backup databases** - Regular MongoDB backups
6. **Monitor costs** - Set up OpenRouter alerts

## Support

- **Backend README**: [backend/README.md](backend/README.md)
- **Frontend README**: [frontend/README.md](frontend/README.md)
- **Architecture**: [ai_files/ARCHITECTURE_REFINED.md](ai_files/ARCHITECTURE_REFINED.md)
- **Frontend Architecture**: [ai_files/FRONTEND_ARCHITECTURE.md](ai_files/FRONTEND_ARCHITECTURE.md)

## License

MIT