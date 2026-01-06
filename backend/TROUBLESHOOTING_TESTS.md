# Test Installation Troubleshooting

## Common Issues and Solutions

### Issue 1: `uv pip install -e ".[dev]"` fails

**Error messages you might see:**
- `ValueError: Unable to determine which files to ship`
- `OSError: Readme file does not exist`
- `No module named 'hatchling'`

**Solution:**

```bash
cd backend

# Use the --system flag
uv pip install --system -e ".[dev]"

# OR install directly with pip
pip install -e .
pip install pytest pytest-asyncio pytest-cov pytest-timeout httpx
```

---

### Issue 2: `ModuleNotFoundError: No module named 'app'`

**When:** Running tests shows this error

**Solution:**

```bash
# Make sure you're in the backend directory
cd backend

# Reinstall the package
pip install -e .

# Verify app directory exists
ls app/  # Should show main.py, api/, core/, etc.
```

---

### Issue 3: Tests can't connect to MongoDB or Redis

**Error:** `Connection refused` or `connection error`

**Solution:**

```bash
# Start the services
cd ..  # Go to project root
docker-compose up -d mongodb redis

# Wait a few seconds, then verify
docker-compose ps

# Both should show "healthy"
```

---

### Issue 4: `pytest: command not found`

**Solution:**

```bash
# Use python -m pytest instead
python -m pytest -m "not slow" -v

# OR install pytest
pip install pytest pytest-asyncio
```

---

### Issue 5: Python/pip permission errors on Windows

**Solution:**

Try one of these:

```bash
# Option 1: Use python -m pip
python -m pip install uv
python -m pip install pytest pytest-asyncio httpx

# Option 2: Use py launcher
py -m pip install pytest pytest-asyncio httpx

# Option 3: Install in user directory
pip install --user pytest pytest-asyncio httpx
```

---

### Issue 6: Slow installation or download issues

**Solution:**

Install dependencies one by one:

```bash
cd backend

# Core test dependencies
pip install pytest
pip install pytest-asyncio
pip install httpx

# Additional test tools
pip install pytest-cov pytest-timeout

# Production dependencies (from pyproject.toml)
pip install fastapi uvicorn pydantic pydantic-settings
pip install motor redis aiofiles pyyaml
pip install autogen-agentchat autogen-ext[openai]
pip install pybreaker tenacity structlog
```

---

### Issue 7: Tests run but all skip/fail

**Symptoms:**
- All tests show "SKIPPED"
- Tests fail with import errors

**Solution:**

```bash
# Check services are running
docker-compose ps

# Restart services
docker-compose restart mongodb redis

# Check you're in the right directory
pwd  # Should end with /backend

# Run a single test to verify
pytest tests/test_integration.py::TestDatabaseConnectivity::test_mongodb_connection -v
```

---

### Issue 8: LLM tests skip even with API key set

**This is normal!** LLM tests skip if:
- `OPENROUTER_API_KEY` is not set
- API key is set to placeholder value `"your_api_key_here"`

**Solution:**

```bash
# Set real API key
export OPENROUTER_API_KEY=sk-or-v1-actual-key-here

# Run LLM tests specifically
pytest -m "integration and slow" -v
```

---

## Verify Installation Worked

### Quick Check

```bash
cd backend

# Check pytest installed
pytest --version
# Should show: pytest 8.x.x

# Check httpx installed
python -c "import httpx; print('httpx OK')"
# Should show: httpx OK

# Check app package found
python -c "from app.main import app; print('app OK')"
# Should show: app OK
```

### Run Single Test

```bash
# Ensure services running
docker-compose up -d mongodb redis

# Run one simple test
pytest tests/test_integration.py::TestDatabaseConnectivity::test_redis_connection -v

# Should output:
# tests/test_integration.py::TestDatabaseConnectivity::test_redis_connection PASSED
```

If this works, everything is set up correctly! ✅

---

## Alternative: Run Tests in Docker

**If local installation is problematic, just use Docker:**

```bash
# No local Python/pip needed!

# Build image (installs all dependencies)
docker-compose build backend

# Run tests in container
docker-compose run --rm backend pytest -m "not slow" -v

# This always works regardless of local Python setup!
```

---

## Still Having Issues?

1. **Check Python version:**
   ```bash
   python --version
   # Should be 3.12 or higher
   ```

2. **Check you're in backend directory:**
   ```bash
   pwd
   ls pyproject.toml  # Should exist
   ls app/  # Should show app directory
   ```

3. **Try the Docker approach** - it's foolproof:
   ```bash
   docker-compose run --rm backend pytest -v
   ```

4. **Check the logs:**
   ```bash
   # See detailed error messages
   pytest -vv  # Very verbose
   ```
