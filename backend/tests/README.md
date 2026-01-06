# Agent Council Test Suite

Comprehensive test suite for the Agent Council backend with 10 critical test cases covering functionality and integration.

## Test Categories

### 🔌 Integration Tests (Tests 1-2, 8-9)
Tests that verify connectivity and integration with real external services:
- MongoDB database operations
- Redis session state management
- OpenRouter LLM API connectivity
- End-to-end conversation flows

### 🎯 API Tests (Tests 3-5)
Tests that verify API endpoint functionality:
- Health check endpoint
- Council listing
- Moderator listing
- Session creation and validation

### 💾 Data Persistence Tests (Test 6)
Tests that verify data storage and retrieval:
- Message persistence in MongoDB
- Message history retrieval

### 🎭 Persona Tests (Test 7)
Tests that verify persona loading and management:
- Council loading from YAML
- Moderator loading from YAML
- Persona configuration retrieval

### 🛡️ Error Handling Tests (Test 10)
Tests that verify proper error handling:
- Invalid session IDs
- Malformed requests
- Concurrent access control

## Test List

### Test 1: Database Connectivity
**File:** `test_integration.py::TestDatabaseConnectivity`
- ✅ MongoDB connection and ping
- ✅ Redis connection and operations
- **Type:** Integration
- **Speed:** Fast (~1-2 seconds)

### Test 2 & 3: API Endpoints
**File:** `test_integration.py::TestAPIEndpoints`
- ✅ Health endpoint returns correct status
- ✅ Councils endpoint lists available councils
- ✅ Moderators endpoint lists available moderators
- **Type:** Integration (requires running app)
- **Speed:** Fast (~1-2 seconds)

### Test 4 & 5: Session Management
**File:** `test_integration.py::TestSessionManagement`
- ✅ Session creation with valid request
- ✅ Session creation fails with invalid council
- ✅ Session state persistence in Redis
- **Type:** Integration
- **Speed:** Fast (~1-2 seconds)

### Test 6: Message Persistence
**File:** `test_integration.py::TestMessagePersistence`
- ✅ Messages stored and retrieved correctly
- **Type:** Integration (MongoDB)
- **Speed:** Fast (~1 second)

### Test 7: Persona Service
**File:** `test_integration.py::TestPersonaLoading`
- ✅ Persona service initialization
- ✅ Council and moderator loading
- **Type:** Unit/Integration
- **Speed:** Fast (~1 second)

### Test 8: LLM API Integration
**File:** `test_integration.py::TestLLMIntegration`
- ✅ OpenRouter API connectivity
- ✅ Real LLM API call (simple test)
- **Type:** Integration (Real API)
- **Speed:** Medium (~3-5 seconds)
- **Requires:** Valid OPENROUTER_API_KEY

### Test 9: End-to-End Conversation
**File:** `test_integration.py::TestEndToEndConversation`
- ✅ Complete conversation flow with real LLM
- ✅ Session creation → Streaming → Message history
- **Type:** Integration (Full E2E)
- **Speed:** Slow (~30-60 seconds)
- **Requires:** Valid OPENROUTER_API_KEY

### Test 10: Error Handling
**File:** `test_integration.py::TestErrorHandling`
- ✅ Invalid session ID handling
- ✅ Malformed request validation
- ✅ Concurrent session access (locking)
- **Type:** Integration
- **Speed:** Fast (~1-2 seconds)

## Prerequisites

### 1. Install Test Dependencies

```bash
cd backend
pip install uv
uv pip install -e ".[dev]"
```

### 2. Start Test Infrastructure

```bash
# Start MongoDB and Redis
docker-compose up -d mongodb redis

# Or start all services
docker-compose up -d
```

### 3. Configure Environment

```bash
# Required for LLM integration tests (Tests 8 & 9)
export OPENROUTER_API_KEY=your_actual_key_here

# Or create .env file
echo "OPENROUTER_API_KEY=your_key_here" > .env
```

## Running Tests

### Run All Tests

```bash
cd backend
pytest
```

### Run Specific Test Categories

```bash
# Run only fast tests (exclude slow LLM tests)
pytest -m "not slow"

# Run only integration tests
pytest -m integration

# Run only LLM integration test
pytest -m "integration and slow"

# Run specific test file
pytest tests/test_integration.py

# Run specific test class
pytest tests/test_integration.py::TestDatabaseConnectivity

# Run specific test
pytest tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection
```

### Run with Different Verbosity

```bash
# Verbose output
pytest -v

# Very verbose output
pytest -vv

# Show print statements
pytest -s

# Show test duration
pytest --durations=10
```

### Run with Coverage

```bash
# Generate coverage report
pytest --cov=app --cov-report=html

# View coverage report
open htmlcov/index.html  # macOS/Linux
start htmlcov/index.html # Windows
```

## Test Markers

Tests are marked with pytest markers for selective execution:

- `@pytest.mark.integration` - Integration tests requiring external services
- `@pytest.mark.slow` - Slow tests (>10 seconds), usually LLM API calls
- `@pytest.mark.asyncio` - Async tests

### Example: Skip Slow Tests

```bash
pytest -m "not slow"
```

### Example: Run Only Integration Tests

```bash
pytest -m integration
```

## CI/CD Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest

    services:
      mongodb:
        image: mongo:7.0
        ports:
          - 27017:27017

      redis:
        image: redis:7-alpine
        ports:
          - 6379:6379

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.12'

      - name: Install dependencies
        run: |
          cd backend
          pip install uv
          uv pip install -e ".[dev]"

      - name: Run tests (excluding slow)
        env:
          MONGODB_URL: mongodb://localhost:27017
          REDIS_URL: redis://localhost:6379/0
        run: |
          cd backend
          pytest -m "not slow"

      - name: Run LLM integration tests
        if: github.event_name == 'push' && github.ref == 'refs/heads/main'
        env:
          OPENROUTER_API_KEY: ${{ secrets.OPENROUTER_API_KEY }}
        run: |
          cd backend
          pytest -m "integration and slow"
```

## Expected Test Results

### Without OPENROUTER_API_KEY

Tests 1-7, 10 will run (8 test classes):
- ✅ 7 passing
- ⏭️ 2 skipped (Tests 8 & 9 - LLM integration)
- **Total time:** ~10-15 seconds

### With OPENROUTER_API_KEY

All tests will run:
- ✅ 9 passing
- **Total time:** ~40-70 seconds (includes LLM API calls)

## Common Issues & Solutions

### Issue: "Connection refused" to MongoDB/Redis

**Solution:**
```bash
# Ensure services are running
docker-compose up -d mongodb redis

# Check service health
docker-compose ps
```

### Issue: "OpenRouter API key not configured"

**Solution:**
```bash
# Set environment variable
export OPENROUTER_API_KEY=your_key_here

# Or create .env file in backend directory
echo "OPENROUTER_API_KEY=your_key_here" > backend/.env
```

### Issue: Tests timing out

**Solution:**
```bash
# Increase timeout
pytest --timeout=300

# Or run without slow tests
pytest -m "not slow"
```

### Issue: Import errors

**Solution:**
```bash
# Ensure package is installed in editable mode
cd backend
uv pip install -e ".[dev]"

# Check PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
```

## Writing New Tests

### Template for Integration Test

```python
import pytest
from httpx import AsyncClient

class TestNewFeature:
    """Test description"""

    @pytest.mark.asyncio
    async def test_feature_works(self, async_client: AsyncClient):
        """Test specific behavior"""
        response = await async_client.get("/api/v1/endpoint")
        assert response.status_code == 200

        data = response.json()
        assert "expected_field" in data
```

### Template for LLM Integration Test

```python
import pytest

class TestLLMFeature:
    """Test LLM integration"""

    @pytest.mark.asyncio
    @pytest.mark.integration
    @pytest.mark.slow
    async def test_llm_feature(self):
        """Test requiring real LLM API calls"""
        if not settings.openrouter_api_key:
            pytest.skip("OpenRouter API key not configured")

        # Your test code here
```

## Performance Benchmarks

Expected execution times on typical hardware:

| Test Category | Test Count | Time (without LLM) | Time (with LLM) |
|---------------|------------|-------------------|-----------------|
| Database Tests | 2 | ~2s | ~2s |
| API Tests | 3 | ~2s | ~2s |
| Session Tests | 3 | ~2s | ~2s |
| Message Tests | 1 | ~1s | ~1s |
| Persona Tests | 1 | ~1s | ~1s |
| LLM Tests | 1 | skipped | ~5s |
| E2E Tests | 1 | skipped | ~30-60s |
| Error Tests | 3 | ~2s | ~2s |
| **Total** | **15** | **~12-15s** | **~45-70s** |

## Continuous Testing

### Watch Mode (Development)

```bash
# Install pytest-watch
pip install pytest-watch

# Run tests on file changes
ptw -- -m "not slow"
```

### Pre-commit Hook

```bash
# .git/hooks/pre-commit
#!/bin/sh
cd backend
pytest -m "not slow" --exitfirst
```

## Test Coverage Goals

- **Overall Coverage:** >80%
- **Critical Paths:** >95%
  - Session lifecycle
  - Message persistence
  - API endpoints
- **Error Handling:** >90%

Check current coverage:
```bash
pytest --cov=app --cov-report=term-missing
```

## Support

For issues with tests:
1. Check service connectivity first
2. Verify environment variables
3. Review test logs with `-vv`
4. Check [backend/README.md](../README.md) for setup issues
