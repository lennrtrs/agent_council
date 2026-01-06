# Agent Council - Architecture Design Documentation

## Table of Contents
1. [Executive Summary](#executive-summary)
2. [System Overview](#system-overview)
3. [Architecture Diagram](#architecture-diagram)
4. [Component Architecture](#component-architecture)
5. [Data Models](#data-models)
6. [API Design](#api-design)
7. [Technology Stack](#technology-stack)
8. [Deployment Architecture](#deployment-architecture)
9. [Security Considerations](#security-considerations)
10. [Scalability & Performance](#scalability--performance)
11. [Monitoring & Observability](#monitoring--observability)
12. [Future Enhancements](#future-enhancements)

---

## Executive Summary

The Agent Council is a multi-agent system that provides advisory services through simulated councils of fictional characters and media personalities. Users present problems to councils (e.g., Jedi Council, Elrond's Council) moderated by selectable personalities, receiving collaborative advice through an agent-based conversation system.

**Key Architectural Decisions:**
- **Framework**: AutoGen AgentChat for multi-agent orchestration
- **LLM Provider**: OpenRouter API for flexible model selection
- **Frontend**: React-based web application for rich user experience
- **Backend**: Python FastAPI for REST API services
- **Database**: MongoDB for flexible conversation storage
- **Infrastructure**: Docker-based containerized deployment

---

## System Overview

### High-Level Architecture

The system follows a **three-tier architecture** with clear separation of concerns:

```
┌─────────────────────────────────────────────────────────────────┐
│                         Client Layer                            │
│                    (React Web Application)                      │
└────────────────────────────┬────────────────────────────────────┘
                             │ HTTPS/REST
┌────────────────────────────┴────────────────────────────────────┐
│                       Application Layer                         │
│                     (FastAPI Backend Service)                   │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │              Agent Orchestration Engine                   │  │
│  │                  (AutoGen Framework)                      │  │
│  └──────────────────────────────────────────────────────────┘  │
└────────────────────────────┬────────────────────────────────────┘
                             │
            ┌────────────────┼────────────────┐
            │                │                │
┌───────────▼──────┐  ┌──────▼──────┐  ┌─────▼────────┐
│   MongoDB        │  │  OpenRouter │  │ File Storage │
│ (Conversations)  │  │  LLM API    │  │  (Personas)  │
└──────────────────┘  └─────────────┘  └──────────────┘
```

### Core Principles

1. **Modularity**: Each component is independently deployable and replaceable
2. **Extensibility**: Easy addition of new councils, moderators, and personas
3. **Observability**: Complete conversation tracking and monitoring
4. **Statelessness**: Backend API services are stateless for horizontal scaling
5. **Open Source**: All components use open-source technologies

---

## Architecture Diagram

### System Component Diagram

```
┌─────────────────────────────────────────────────────────────────────────┐
│                              Frontend (React)                           │
│  ┌────────────────┐  ┌────────────────┐  ┌─────────────────────────┐  │
│  │ Council        │  │ Conversation   │  │ Configuration           │  │
│  │ Selection UI   │  │ Display        │  │ Panel                   │  │
│  └────────────────┘  └────────────────┘  └─────────────────────────┘  │
└────────────────────────────────┬────────────────────────────────────────┘
                                 │ REST API
┌────────────────────────────────┴────────────────────────────────────────┐
│                         FastAPI Backend                                 │
│  ┌────────────────────────────────────────────────────────────────┐    │
│  │                      API Router Layer                          │    │
│  │  /api/councils  /api/moderators  /api/sessions  /api/stream   │    │
│  └───────────────────────────┬────────────────────────────────────┘    │
│  ┌───────────────────────────┴────────────────────────────────────┐    │
│  │                    Service Layer                               │    │
│  │  ┌──────────────┐  ┌──────────────┐  ┌──────────────────────┐ │    │
│  │  │ Council      │  │ Session      │  │ Conversation         │ │    │
│  │  │ Service      │  │ Service      │  │ Service              │ │    │
│  │  └──────────────┘  └──────────────┘  └──────────────────────┘ │    │
│  └───────────────────────────┬────────────────────────────────────┘    │
│  ┌───────────────────────────┴────────────────────────────────────┐    │
│  │              Agent Orchestration Layer                         │    │
│  │  ┌────────────────────────────────────────────────────────┐   │    │
│  │  │         AutoGen SelectorGroupChat Coordinator          │   │    │
│  │  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌──────────┐  │   │    │
│  │  │  │ Council  │ │ Council  │ │ Council  │ │Moderator │  │   │    │
│  │  │  │ Agent 1  │ │ Agent 2  │ │ Agent N  │ │  Agent   │  │   │    │
│  │  │  └──────────┘ └──────────┘ └──────────┘ └──────────┘  │   │    │
│  │  └────────────────────────────────────────────────────────┘   │    │
│  └───────────────────────────┬────────────────────────────────────┘    │
└────────────────────────────────┼────────────────────────────────────────┘
                                 │
                    ┌────────────┼────────────┐
                    │            │            │
         ┌──────────▼──┐  ┌──────▼──────┐  ┌─▼──────────────┐
         │  MongoDB    │  │ OpenRouter  │  │ YAML Persona   │
         │  Database   │  │  API        │  │ Configuration  │
         └─────────────┘  └─────────────┘  └────────────────┘
```

---

## Component Architecture

### 1. Frontend Layer (React Application)

**Responsibilities:**
- User interface for council selection
- Real-time conversation display
- Moderator selection
- Session configuration (max messages, model selection)
- Conversation history viewing

**Key Components:**

#### 1.1 Council Selection Component
```
CouncilSelector
├── Lists available councils from backend
├── Displays council description and member preview
└── Triggers council initialization
```

#### 1.2 Moderator Selection Component
```
ModeratorSelector
├── Lists available moderators
├── Shows moderator personality traits
└── Updates session configuration
```

#### 1.3 Conversation Interface
```
ConversationView
├── ChatInput: User question submission
├── MessageStream: Real-time agent messages
│   ├── AgentAvatar: Visual identifier
│   ├── MessageBubble: Styled message content
│   └── Timestamp: Message timing
└── ConversationControls: Export, stop, restart
```

#### 1.4 Configuration Panel
```
ConfigPanel
├── Model selection dropdown
├── Max message slider
├── Temperature control
└── Advanced settings toggle
```

**Technology Stack:**
- React 18+ with TypeScript
- State Management: React Context API or Zustand
- UI Library: Material-UI or shadcn/ui
- Real-time Communication: Server-Sent Events (SSE) or WebSocket
- HTTP Client: Axios or Fetch API
- Build Tool: Vite

---

### 2. Backend Layer (FastAPI Application)

**Responsibilities:**
- REST API endpoints
- Agent orchestration
- Session management
- Conversation persistence
- Streaming responses

**Directory Structure:**
```
backend/
├── app/
│   ├── main.py                 # FastAPI application entry point
│   ├── config.py               # Configuration management
│   ├── api/
│   │   ├── routes/
│   │   │   ├── councils.py     # Council endpoints
│   │   │   ├── moderators.py  # Moderator endpoints
│   │   │   ├── sessions.py    # Session management
│   │   │   └── conversations.py # Conversation endpoints
│   │   └── dependencies.py     # Shared dependencies
│   ├── services/
│   │   ├── council_service.py  # Council business logic
│   │   ├── agent_orchestrator.py # AutoGen orchestration
│   │   ├── session_service.py  # Session management
│   │   └── conversation_service.py # Conversation storage
│   ├── models/
│   │   ├── domain/             # Domain models
│   │   │   ├── council.py
│   │   │   ├── moderator.py
│   │   │   ├── agent.py
│   │   │   └── session.py
│   │   └── database/           # Database models
│   │       └── mongodb_models.py
│   ├── schemas/                # Pydantic schemas for API
│   │   ├── requests.py
│   │   └── responses.py
│   └── utils/
│       ├── persona_loader.py   # YAML persona loading
│       └── monitoring.py       # Logging and monitoring
├── personas/
│   ├── councils/
│   │   ├── jedi_council.yaml
│   │   ├── elrond_council.yaml
│   │   └── ...
│   └── moderators/
│       ├── german_moderators.yaml
│       └── ...
└── tests/
```

---

### 3. Agent Orchestration Layer

**Core Components:**

#### 3.1 Agent Factory
```python
class AgentFactory:
    """Creates agent instances from persona configurations"""

    def create_council_agent(
        persona_config: PersonaConfig,
        model_client: OpenAIChatCompletionClient
    ) -> AssistantAgent

    def create_moderator_agent(
        moderator_config: ModeratorConfig,
        model_client: OpenAIChatCompletionClient
    ) -> AssistantAgent
```

#### 3.2 Session Manager
```python
class SessionManager:
    """Manages conversation sessions and agent lifecycles"""

    def create_session(
        council_id: str,
        moderator_id: str,
        config: SessionConfig
    ) -> Session

    def get_session(session_id: str) -> Session

    def terminate_session(session_id: str)

    async def stream_conversation(
        session_id: str,
        user_message: str
    ) -> AsyncIterator[AgentMessage]
```

#### 3.3 Orchestration Engine
```python
class AgentOrchestrator:
    """Orchestrates multi-agent conversations using AutoGen"""

    def __init__(self, session: Session):
        self.council = self._create_selector_group_chat(session)

    async def run_conversation(
        self, task: str
    ) -> AsyncIterator[AgentMessage]:
        """Streams agent messages as they occur"""

    def _create_selector_group_chat(
        self, session: Session
    ) -> SelectorGroupChat:
        """Creates AutoGen SelectorGroupChat instance"""
```

**Key Features:**
- **Selector-based agent selection**: Moderator controls conversation flow
- **Termination conditions**: TERMINATE keyword or max message limit
- **Streaming support**: Real-time message delivery to frontend
- **Conversation history**: Full message logging to database

---

### 4. Data Layer

#### 4.1 MongoDB Collections

**Collections Schema:**

**`councils` Collection:**
```json
{
  "_id": "ObjectId",
  "council_id": "jedi_council",
  "name": "Council of Jedi",
  "description": "Wise council of Jedi Masters from Star Wars",
  "members": [
    {
      "agent_id": "mace_windu",
      "name": "Mace Windu",
      "persona_file": "councils/jedi_prompts.yaml",
      "persona_key": "mace_windu"
    },
    // ... more members
  ],
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

**`moderators` Collection:**
```json
{
  "_id": "ObjectId",
  "moderator_id": "markus_lanz",
  "name": "Markus Lanz",
  "description": "German TV host known for serious talk shows",
  "persona_file": "moderators/german_moderators.yaml",
  "persona_key": "markus_lanz",
  "language": "de",
  "created_at": "ISODate"
}
```

**`sessions` Collection:**
```json
{
  "_id": "ObjectId",
  "session_id": "uuid",
  "council_id": "jedi_council",
  "moderator_id": "markus_lanz",
  "config": {
    "model": "x-ai/grok-4-fast:free",
    "max_messages": 10,
    "temperature": 0.7
  },
  "status": "active|completed|terminated",
  "created_at": "ISODate",
  "completed_at": "ISODate",
  "user_question": "string"
}
```

**`conversations` Collection:**
```json
{
  "_id": "ObjectId",
  "session_id": "uuid",
  "messages": [
    {
      "message_id": "uuid",
      "source": "MaceWindu",
      "content": "string",
      "timestamp": "ISODate",
      "tokens_used": 150,
      "model": "x-ai/grok-4-fast:free"
    },
    // ... more messages
  ],
  "total_tokens": 1500,
  "total_cost": 0.0015,
  "created_at": "ISODate",
  "updated_at": "ISODate"
}
```

#### 4.2 Data Access Layer

```python
class MongoDBRepository:
    """Base repository for MongoDB operations"""

    def __init__(self, collection_name: str):
        self.collection = db[collection_name]

    async def find_one(self, filter: dict)
    async def find_many(self, filter: dict)
    async def insert_one(self, document: dict)
    async def update_one(self, filter: dict, update: dict)
    async def delete_one(self, filter: dict)

class ConversationRepository(MongoDBRepository):
    """Repository for conversation data"""

    async def save_message(
        self, session_id: str, message: AgentMessage
    )

    async def get_conversation_history(
        self, session_id: str
    ) -> List[AgentMessage]

    async def get_session_statistics(
        self, session_id: str
    ) -> SessionStats
```

---

## Data Models

### Domain Models

**Council Domain Model:**
```python
from pydantic import BaseModel, Field
from typing import List

class PersonaConfig(BaseModel):
    name: str
    system_message: str

class CouncilMember(BaseModel):
    agent_id: str
    name: str
    persona_file: str
    persona_key: str

class Council(BaseModel):
    council_id: str
    name: str
    description: str
    members: List[CouncilMember]
    created_at: datetime
    updated_at: datetime
```

**Session Domain Model:**
```python
class SessionConfig(BaseModel):
    model: str = "x-ai/grok-4-fast:free"
    max_messages: int = Field(default=10, ge=1, le=50)
    temperature: float = Field(default=0.7, ge=0.0, le=2.0)

class Session(BaseModel):
    session_id: str
    council_id: str
    moderator_id: str
    config: SessionConfig
    status: Literal["active", "completed", "terminated"]
    created_at: datetime
    completed_at: Optional[datetime]
    user_question: str
```

**Message Domain Model:**
```python
class AgentMessage(BaseModel):
    message_id: str
    source: str  # Agent name
    content: str
    timestamp: datetime
    tokens_used: Optional[int]
    model: str
```

---

## API Design

### REST API Endpoints

**Base URL:** `http://localhost:8000/api/v1`

#### Council Endpoints

**GET /councils**
- Description: List all available councils
- Response:
```json
{
  "councils": [
    {
      "council_id": "jedi_council",
      "name": "Council of Jedi",
      "description": "Wise council of Jedi Masters from Star Wars",
      "member_count": 3,
      "members": [
        {"agent_id": "mace_windu", "name": "Mace Windu"},
        {"agent_id": "yoda", "name": "Yoda"},
        {"agent_id": "obi_wan_kenobi", "name": "Obi-Wan Kenobi"}
      ]
    }
  ]
}
```

**GET /councils/{council_id}**
- Description: Get detailed council information
- Response: Full council configuration

#### Moderator Endpoints

**GET /moderators**
- Description: List all available moderators
- Response:
```json
{
  "moderators": [
    {
      "moderator_id": "markus_lanz",
      "name": "Markus Lanz",
      "description": "German TV host known for serious talk shows",
      "language": "de"
    }
  ]
}
```

#### Session Endpoints

**POST /sessions**
- Description: Create a new conversation session
- Request Body:
```json
{
  "council_id": "jedi_council",
  "moderator_id": "markus_lanz",
  "user_question": "Should I change my career?",
  "config": {
    "model": "x-ai/grok-4-fast:free",
    "max_messages": 10,
    "temperature": 0.7
  }
}
```
- Response:
```json
{
  "session_id": "uuid",
  "status": "active",
  "created_at": "2026-01-02T18:00:00Z"
}
```

**GET /sessions/{session_id}**
- Description: Get session details and status

**DELETE /sessions/{session_id}**
- Description: Terminate an active session

#### Conversation Endpoints

**GET /sessions/{session_id}/stream**
- Description: Server-Sent Events stream for real-time conversation
- Response: SSE stream
```
event: message
data: {"source": "Moderator_MarkusLanz", "content": "...", "timestamp": "..."}

event: message
data: {"source": "MaceWindu", "content": "...", "timestamp": "..."}

event: complete
data: {"status": "completed", "total_messages": 8}
```

**GET /sessions/{session_id}/messages**
- Description: Get full conversation history
- Response:
```json
{
  "session_id": "uuid",
  "messages": [
    {
      "message_id": "uuid",
      "source": "Moderator_MarkusLanz",
      "content": "Guten Abend...",
      "timestamp": "2026-01-02T18:00:01Z"
    }
  ],
  "total_messages": 8,
  "total_tokens": 1500
}
```

**GET /sessions/{session_id}/export**
- Description: Export conversation in various formats
- Query Parameters: `format=json|markdown|pdf`

---

## Technology Stack

### Backend

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **API Framework** | FastAPI 0.110+ | High-performance async framework, automatic OpenAPI docs, excellent Python typing support |
| **Agent Framework** | AutoGen AgentChat 0.7.5+ | Production-ready multi-agent orchestration, selector-based conversation control |
| **LLM Client** | OpenRouter API | Access to multiple LLM providers, flexible model selection, cost optimization |
| **Database** | MongoDB 7.0+ | Flexible schema for conversation data, excellent JSON support, horizontal scalability |
| **ODM** | Motor + Pydantic | Async MongoDB driver with type-safe models |
| **Configuration** | Pydantic Settings | Type-safe configuration management with environment variable support |
| **Logging** | Structlog | Structured logging for better observability |
| **Testing** | pytest + pytest-asyncio | Comprehensive async testing support |

### Frontend

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **Framework** | React 18+ with TypeScript | Component-based architecture, strong typing, extensive ecosystem |
| **Build Tool** | Vite | Fast development server, optimized production builds |
| **UI Library** | shadcn/ui | Modern, accessible components built on Radix UI |
| **State Management** | Zustand | Lightweight, simple API, TypeScript-first |
| **HTTP Client** | Axios | Interceptors, automatic transforms, better error handling |
| **Real-time** | Server-Sent Events | Simple unidirectional streaming, built-in browser support |
| **Styling** | Tailwind CSS | Utility-first, highly customizable, excellent developer experience |

### Infrastructure

| Component | Technology | Justification |
|-----------|-----------|---------------|
| **Containerization** | Docker + Docker Compose | Consistent environments, easy local development, production deployment |
| **Reverse Proxy** | Nginx | HTTP server, load balancing, static file serving |
| **Process Manager** | Uvicorn with Gunicorn | Production-grade ASGI server with worker management |

---

## Deployment Architecture

### Docker Composition

```yaml
version: '3.8'

services:
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    depends_on:
      - backend

  backend:
    build: ./backend
    ports:
      - "8000:8000"
    environment:
      - MONGODB_URL=mongodb://mongodb:27017
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - LOG_LEVEL=INFO
    depends_on:
      - mongodb
    volumes:
      - ./personas:/app/personas

  mongodb:
    image: mongo:7.0
    ports:
      - "27017:27017"
    volumes:
      - mongodb_data:/data/db
    environment:
      - MONGO_INITDB_DATABASE=agent_council

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
    depends_on:
      - frontend
      - backend

volumes:
  mongodb_data:
```

### Container Architecture

```
┌─────────────────────────────────────────────────────────┐
│                     Nginx Container                     │
│              (Reverse Proxy & Load Balancer)            │
│                    Port 80 → External                   │
└──────────────┬────────────────────┬─────────────────────┘
               │                    │
       ┌───────▼────────┐   ┌───────▼────────┐
       │   Frontend     │   │    Backend     │
       │   Container    │   │   Container    │
       │  (React/Vite)  │   │   (FastAPI)    │
       │  Port 3000     │   │   Port 8000    │
       └────────────────┘   └────────┬───────┘
                                     │
                          ┌──────────▼──────────┐
                          │     MongoDB         │
                          │     Container       │
                          │   Port 27017        │
                          └─────────────────────┘
```

---

## Security Considerations

### 1. API Security

**Authentication (Future):**
- For POC: No authentication required
- For Production: JWT-based authentication with refresh tokens

**Rate Limiting:**
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/sessions")
@limiter.limit("10/minute")
async def create_session():
    pass
```

**Input Validation:**
- All inputs validated using Pydantic models
- Max message length: 4000 characters
- Max messages per session: 50
- Sanitize user inputs to prevent injection attacks

### 2. API Key Management

**OpenRouter API Key:**
- Store in environment variables (never in code)
- Use Docker secrets in production
- Rotate keys regularly

```python
# config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openrouter_api_key: str
    mongodb_url: str = "mongodb://localhost:27017"

    class Config:
        env_file = ".env"
```

### 3. Data Privacy

**Conversation Storage:**
- No PII collection in POC
- Conversations stored with session IDs only
- Optional: Add data retention policies (auto-delete after 30 days)

### 4. CORS Configuration

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

## Scalability & Performance

### 1. Backend Scalability

**Horizontal Scaling:**
- Stateless API design enables easy horizontal scaling
- Multiple backend containers behind load balancer
- Session state stored in MongoDB (shared across instances)

**Connection Pooling:**
```python
from motor.motor_asyncio import AsyncIOMotorClient

class Database:
    client: AsyncIOMotorClient = None

    @classmethod
    async def connect(cls):
        cls.client = AsyncIOMotorClient(
            settings.mongodb_url,
            maxPoolSize=50,
            minPoolSize=10
        )
```

### 2. Caching Strategy

**Persona Configuration Caching:**
```python
from functools import lru_cache

@lru_cache(maxsize=100)
def load_persona_config(persona_file: str, persona_key: str) -> PersonaConfig:
    """Cache persona configurations to avoid repeated file I/O"""
    with open(persona_file, 'r') as f:
        data = yaml.safe_load(f)
    return PersonaConfig(**data[persona_key])
```

**Council/Moderator List Caching:**
- Cache council and moderator lists in memory
- Invalidate on configuration changes
- Redis cache for multi-instance deployments (future)

### 3. Database Optimization

**Indexes:**
```javascript
// MongoDB indexes
db.sessions.createIndex({ "session_id": 1 }, { unique: true })
db.sessions.createIndex({ "created_at": -1 })
db.conversations.createIndex({ "session_id": 1 })
db.conversations.createIndex({ "created_at": -1 })
```

**Query Optimization:**
- Use projection to fetch only required fields
- Implement pagination for conversation history
- Use aggregation pipelines for statistics

### 4. Performance Targets

| Metric | Target | Notes |
|--------|--------|-------|
| API Response Time | < 200ms | Excluding LLM calls |
| LLM Response Streaming | < 2s to first token | Depends on OpenRouter |
| Concurrent Sessions | 50+ | Per backend instance |
| Database Query Time | < 50ms | With proper indexing |
| Frontend Load Time | < 3s | Initial page load |

---

## Monitoring & Observability

### 1. Logging Strategy

**Structured Logging:**
```python
import structlog

logger = structlog.get_logger()

# Usage
logger.info(
    "conversation_started",
    session_id=session_id,
    council_id=council_id,
    moderator_id=moderator_id
)
```

**Log Levels:**
- **DEBUG**: Detailed agent messages, internal state
- **INFO**: Session lifecycle, API requests
- **WARNING**: Rate limiting, configuration issues
- **ERROR**: LLM API failures, database errors
- **CRITICAL**: System failures

### 2. Metrics Collection

**Key Metrics to Track:**
- Total sessions created
- Average session duration
- Average messages per session
- Token usage per session
- LLM API response times
- Database query times
- Error rates by endpoint

**Implementation:**
```python
from prometheus_client import Counter, Histogram

sessions_created = Counter(
    'sessions_created_total',
    'Total number of sessions created'
)

llm_response_time = Histogram(
    'llm_response_seconds',
    'LLM API response time'
)
```

### 3. Conversation Tracking

**Comprehensive Message Logging:**
```python
async def log_agent_message(
    session_id: str,
    message: AgentMessage
):
    """Log every agent message with metadata"""
    await conversation_repo.save_message(session_id, message)

    logger.info(
        "agent_message",
        session_id=session_id,
        agent=message.source,
        tokens=message.tokens_used,
        timestamp=message.timestamp
    )
```

### 4. Error Tracking

**Exception Monitoring:**
```python
from fastapi import Request
from fastapi.responses import JSONResponse

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(
        "unhandled_exception",
        path=request.url.path,
        method=request.method,
        error=str(exc),
        exc_info=True
    )
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )
```

### 5. Health Checks

**Endpoint Implementation:**
```python
@app.get("/health")
async def health_check():
    """System health check"""
    return {
        "status": "healthy",
        "mongodb": await check_mongodb_connection(),
        "openrouter": await check_openrouter_api(),
        "timestamp": datetime.now()
    }
```

---

## Future Enhancements

### Phase 2 Enhancements (Post-POC)

1. **User Authentication & Authorization**
   - User registration and login
   - Session ownership and privacy
   - Role-based access control (admin, user)

2. **Advanced Council Features**
   - Custom council creation by users
   - Mix-and-match council members
   - Upload custom persona configurations

3. **Enhanced Conversation Features**
   - Conversation branching (follow-up questions)
   - Multi-turn conversations
   - Save and resume sessions
   - Share conversation links

4. **Analytics Dashboard**
   - Usage statistics
   - Popular councils and moderators
   - Token usage visualization
   - Cost tracking

5. **Model Management**
   - Dynamic model selection per agent
   - Cost optimization (cheaper models for some agents)
   - Fallback models on API failures

6. **Export & Integration**
   - Export to PDF/Word
   - Email conversation summaries
   - API webhooks for integrations

### Phase 3 Enhancements (Production)

1. **Pricing & Billing**
   - Subscription tiers
   - Pay-per-use model
   - Credit system

2. **Advanced AI Features**
   - Agent memory across sessions
   - Personalized recommendations
   - Agent personality evolution

3. **Scalability Improvements**
   - Redis caching layer
   - Queue-based conversation processing
   - CDN for static assets

4. **Multi-tenancy**
   - Organization accounts
   - Team collaboration features
   - Shared council libraries

---

## Appendix

### A. Persona Configuration Format

**Standard YAML Format:**
```yaml
agent_id:
  name: "Agent Display Name"
  system_message: |
    You are [Character Name], [Role/Title].

    Role:
    - Primary responsibility
    - Secondary responsibility

    Characteristics:
    - Personality trait 1
    - Personality trait 2

    Language specifics:
    - Speech pattern guidance
    - Tone and style
```

### B. Environment Variables

**Required Environment Variables:**
```bash
# Backend
OPENROUTER_API_KEY=your_api_key_here
MONGODB_URL=mongodb://mongodb:27017
LOG_LEVEL=INFO
ENVIRONMENT=development|production

# Frontend
VITE_API_URL=http://localhost:8000
```

### C. Development Setup

**Local Development:**
```bash
# Clone repository
git clone <repo-url>
cd agent_council

# Backend setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload

# Frontend setup (new terminal)
cd frontend
npm install
npm run dev

# MongoDB (new terminal)
docker run -d -p 27017:27017 mongo:7.0
```

---

## Document Metadata

- **Version**: 1.0
- **Last Updated**: 2026-01-02
- **Author**: Architecture Design
- **Status**: Draft for Review
- **Next Review**: After POC Implementation

---

## Glossary

- **POC**: Proof of Concept
- **LLM**: Large Language Model
- **SSE**: Server-Sent Events
- **ODM**: Object-Document Mapper
- **CORS**: Cross-Origin Resource Sharing
- **JWT**: JSON Web Token
- **PII**: Personally Identifiable Information
- **CDN**: Content Delivery Network
