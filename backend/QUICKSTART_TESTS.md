# Quick Start: Running Tests

Get the test suite running in 3 minutes!

## Step 1: Install Test Dependencies

### Option A: Using uv (Recommended)

```bash
cd backend

# Install uv if not already installed
pip install uv

# Install all dependencies including dev tools
uv pip install --system -e ".[dev]"
```

### Option B: Using pip directly

```bash
cd backend

# Install production dependencies
pip install -e .

# Install test dependencies
pip install pytest pytest-asyncio pytest-cov pytest-timeout httpx
```

This installs:
- pytest and pytest-asyncio
- httpx for API testing
- pytest-cov for coverage
- All production dependencies

## Step 2: Start Required Services

```bash
# From project root
cd ..
docker-compose up -d mongodb redis
```

Wait ~10 seconds for services to be healthy.

## Step 3: Run Tests

### Fast Tests (Recommended for Development)

```bash
cd backend
pytest -m "not slow" -v
```

**Expected output:**
```
============ test session starts ============
collected 15 items / 2 skipped

tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection PASSED
tests/test_integration.py::TestDatabaseConnectivity::test_redis_connection PASSED
tests/test_integration.py::TestAPIEndpoints::test_health_endpoint PASSED
tests/test_integration.py::TestAPIEndpoints::test_list_councils PASSED
tests/test_integration.py::TestAPIEndpoints::test_list_moderators PASSED
...

========== 13 passed, 2 skipped in 12.34s ==========
```

### All Tests (Including LLM Integration)

```bash
# Set your OpenRouter API key
export OPENROUTER_API_KEY=your_actual_key_here

# Run all tests
pytest -v
```

**Expected output:**
```
========== 15 passed in 45.67s ==========
```

## Verify Tests Are Working

### Quick Verification

```bash
# Run one specific test
pytest tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection -v

# Should output:
# tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection PASSED
```

## Test Modes

### Development Mode (Fast)
```bash
pytest -m "not slow"
```
- Runs in ~15 seconds
- Skips LLM API calls
- Perfect for TDD workflow

### CI/CD Mode (Full)
```bash
pytest
```
- Runs in ~60 seconds
- Includes LLM integration
- Requires API key

### With Coverage
```bash
pytest --cov=app --cov-report=html
```
- Generates coverage report
- Open `htmlcov/index.html` to view

## Troubleshooting

### "Connection refused" error

**Problem:** Services not running

**Solution:**
```bash
docker-compose up -d mongodb redis
docker-compose ps  # Check status
```

### "No module named 'app'" error

**Problem:** Package not installed

**Solution:**
```bash
cd backend
uv pip install -e ".[dev]"
```

### Tests skipped with "API key not configured"

**Normal behavior!** LLM tests skip if `OPENROUTER_API_KEY` is not set.

To run them:
```bash
export OPENROUTER_API_KEY=your_key
pytest -m "integration and slow"
```

## What Gets Tested

✅ **Fast Tests (~15s):**
1. Database connectivity (MongoDB, Redis)
2. API endpoints (health, councils, moderators)
3. Session creation and management
4. Message persistence
5. Persona loading
6. Error handling

✅ **LLM Tests (~60s with API key):**
7. OpenRouter API connection
8. End-to-end conversation flow

## Next Steps

- See [TESTING.md](TESTING.md) for quick reference
- See [tests/README.md](tests/README.md) for detailed docs
- See [TEST_SUITE_SUMMARY.md](../TEST_SUITE_SUMMARY.md) for complete overview

## Quick Command Reference

```bash
# Fast tests
pytest -m "not slow"

# All tests
pytest

# Specific test
pytest tests/test_integration.py::TestName::test_method

# With verbose output
pytest -vv

# Stop on first failure
pytest -x

# Show slowest tests
pytest --durations=10
```

Done! 🎉
