#!/bin/bash
# Test runner script for Agent Council backend

set -e

echo "🧪 Agent Council Test Suite"
echo "============================="
echo ""

# Check if services are running
echo "📡 Checking service connectivity..."

# Check MongoDB
if docker-compose exec -T mongodb mongosh --quiet --eval "db.adminCommand('ping')" > /dev/null 2>&1; then
    echo "✅ MongoDB: Connected"
else
    echo "❌ MongoDB: Not running"
    echo "   Start with: docker-compose up -d mongodb"
    exit 1
fi

# Check Redis
if docker-compose exec -T redis redis-cli ping > /dev/null 2>&1; then
    echo "✅ Redis: Connected"
else
    echo "❌ Redis: Not running"
    echo "   Start with: docker-compose up -d redis"
    exit 1
fi

echo ""
echo "🏃 Running tests..."
echo ""

# Activate virtual environment if it exists
if [ -d ".venv" ]; then
    source .venv/bin/activate
fi

# Parse command line arguments
if [ "$1" == "fast" ]; then
    echo "⚡ Running fast tests only (excluding LLM calls)"
    pytest -m "not slow" -v
elif [ "$1" == "coverage" ]; then
    echo "📊 Running tests with coverage report"
    pytest --cov=app --cov-report=html --cov-report=term-missing
    echo ""
    echo "📈 Coverage report generated: htmlcov/index.html"
elif [ "$1" == "integration" ]; then
    echo "🔌 Running integration tests only"
    pytest -m integration -v
elif [ "$1" == "llm" ]; then
    echo "🤖 Running LLM integration tests (requires API key)"
    if [ -z "$OPENROUTER_API_KEY" ]; then
        echo "❌ OPENROUTER_API_KEY not set"
        exit 1
    fi
    pytest -m "integration and slow" -v
else
    echo "🔍 Running all tests"
    pytest -v
fi

echo ""
echo "✨ Tests complete!"
