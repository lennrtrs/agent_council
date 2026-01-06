# Testing Guide

Quick reference for running the Agent Council test suite.

## Quick Start

### 1. Install Test Dependencies

```bash
cd backend
pip install uv
uv pip install -e ".[dev]"
```

### 2. Start Services

```bash
# From project root
docker-compose up -d mongodb redis
```

### 3. Run Tests

```bash
# Fast tests only (recommended for development)
./backend/run_tests.sh fast

# All tests (including LLM calls - requires API key)
./backend/run_tests.sh

# With coverage report
./backend/run_tests.sh coverage
```

## Test Categories

### 🏃 Fast Tests (~15 seconds)
Run these during development:
```bash
pytest -m "not slow"
```

**Includes:**
- Database connectivity tests
- API endpoint tests
- Session management tests
- Message persistence tests
- Persona loading tests
- Error handling tests

### 🤖 LLM Integration Tests (~60 seconds)
Run these before committing:
```bash
# Requires OPENROUTER_API_KEY
export OPENROUTER_API_KEY=your_key
pytest -m "integration and slow"
```

**Includes:**
- Real OpenRouter API calls
- End-to-end conversation flow
- Full system integration test

## The 10 Test Cases

| # | Test Name | Type | Speed | Description |
|---|-----------|------|-------|-------------|
| 1 | Database Connectivity | Integration | Fast | MongoDB & Redis connection |
| 2 | Health Endpoint | API | Fast | Health check functionality |
| 3 | List Councils | API | Fast | Council listing endpoint |
| 4 | Create Session | API | Fast | Session creation & validation |
| 5 | Session State | Integration | Fast | Redis state persistence |
| 6 | Message Storage | Integration | Fast | MongoDB message persistence |
| 7 | Persona Loading | Integration | Fast | YAML persona loading |
| 8 | LLM Connectivity | Integration | Medium | OpenRouter API connection |
| 9 | E2E Conversation | Integration | Slow | Complete conversation flow |
| 10 | Error Handling | Integration | Fast | Error cases & validation |

## Common Commands

```bash
# Run all tests
pytest

# Run specific test file
pytest tests/test_integration.py

# Run specific test
pytest tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection

# Run with verbose output
pytest -vv

# Run and stop on first failure
pytest -x

# Run last failed tests only
pytest --lf

# Show test duration
pytest --durations=10
```

## CI/CD Integration

### Fast Tests (Pull Requests)
```bash
pytest -m "not slow" --maxfail=1
```

### Full Tests (Main Branch)
```bash
pytest
```

## Coverage

Generate coverage report:
```bash
pytest --cov=app --cov-report=html
```

View report:
```bash
# Open htmlcov/index.html in browser
```

## Troubleshooting

**Services not running:**
```bash
docker-compose up -d mongodb redis
docker-compose ps
```

**API key not set:**
```bash
export OPENROUTER_API_KEY=your_key_here
```

**Import errors:**
```bash
cd backend
uv pip install -e ".[dev]"
```

## More Information

See [tests/README.md](tests/README.md) for detailed documentation.
