# Testing Guide

This document describes the testing strategy and procedures for the Agentic RAG System.

## Table of Contents

- [Overview](#overview)
- [Test Structure](#test-structure)
- [Running Tests](#running-tests)
- [Writing Tests](#writing-tests)
- [Test Coverage](#test-coverage)
- [Continuous Integration](#continuous-integration)

## Overview

The project uses **pytest** as the testing framework with the following test categories:

- **Unit Tests**: Test individual components in isolation
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows

### Test Philosophy

- Tests should be **fast**, **isolated**, and **deterministic**
- Mock external dependencies (LLM, database) in unit tests
- Use real services only in integration tests
- Aim for >70% code coverage
- Write tests before fixing bugs (TDD for bug fixes)

## Test Structure

```
tests/
├── __init__.py
├── conftest.py                 # Shared fixtures and configuration
├── test_retriever.py           # Unit tests for retriever
├── test_reranker.py            # Unit tests for re-ranker
├── test_memory.py              # Unit tests for conversation memory
├── test_api.py                 # Unit tests for API endpoints
└── integration/
    ├── __init__.py
    ├── test_end_to_end.py      # End-to-end workflow tests
    └── test_docker_compose.py  # Service connectivity tests
```

## Running Tests

### Prerequisites

```bash
# Install test dependencies
pip install pytest pytest-cov pytest-asyncio

# Install project dependencies
pip install -r backend/requirements.txt
pip install -r indexer/requirements.txt
pip install -r evaluator/requirements.txt
```

### Run All Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run with coverage
pytest --cov=backend --cov=indexer --cov=evaluator

# Generate HTML coverage report
pytest --cov=backend --cov=indexer --cov=evaluator --cov-report=html
open htmlcov/index.html
```

### Run Specific Tests

```bash
# Run unit tests only
pytest -m unit

# Run integration tests only
pytest -m integration

# Run specific test file
pytest tests/test_retriever.py

# Run specific test class
pytest tests/test_retriever.py::TestRAGRetriever

# Run specific test function
pytest tests/test_retriever.py::TestRAGRetriever::test_retrieve_with_valid_query

# Run tests matching pattern
pytest -k "retriever"
```

### Run Tests with Different Markers

```bash
# Skip slow tests
pytest -m "not slow"

# Run only tests that don't require services
pytest -m "not requires_ollama and not requires_postgres"

# Run integration tests only
pytest -m integration
```

### Parallel Test Execution

```bash
# Install pytest-xdist
pip install pytest-xdist

# Run tests in parallel
pytest -n auto
```

## Writing Tests

### Unit Test Example

```python
"""Tests for a new feature."""
import pytest
from unittest.mock import Mock, patch


@pytest.mark.unit
class TestNewFeature:
    """Test cases for new feature."""
    
    def test_feature_with_valid_input(self):
        """Test feature with valid input."""
        # Arrange
        input_data = "test"
        expected_output = "TEST"
        
        # Act
        result = my_function(input_data)
        
        # Assert
        assert result == expected_output
    
    def test_feature_with_invalid_input(self):
        """Test feature handles invalid input."""
        with pytest.raises(ValueError):
            my_function(None)
    
    @patch('module.external_dependency')
    def test_feature_with_mock(self, mock_dependency):
        """Test feature with mocked dependency."""
        mock_dependency.return_value = "mocked"
        
        result = my_function_that_uses_dependency()
        
        assert result is not None
        mock_dependency.assert_called_once()
```

### Integration Test Example

```python
"""Integration tests for feature."""
import pytest


@pytest.mark.integration
@pytest.mark.requires_postgres
class TestFeatureIntegration:
    """Integration tests with real database."""
    
    @pytest.mark.skip(reason="Requires PostgreSQL")
    def test_with_real_database(self):
        """Test with actual database connection."""
        # Setup
        # ... 
        
        # Execute
        result = feature_using_database()
        
        # Verify
        assert result is not None
        
        # Cleanup
        # ...
```

### Using Fixtures

```python
def test_with_fixture(sample_documents):
    """Test using a fixture from conftest.py."""
    assert len(sample_documents) > 0
    assert 'text' in sample_documents[0]
```

### Parametrized Tests

```python
@pytest.mark.parametrize("input,expected", [
    ("hello", "HELLO"),
    ("world", "WORLD"),
    ("", ""),
])
def test_uppercase(input, expected):
    """Test uppercase conversion with multiple inputs."""
    assert input.upper() == expected
```

## Test Coverage

### Coverage Goals

- **Overall**: >70%
- **Critical components**: >90% (retrieval, re-ranking, memory)
- **New features**: >80%
- **Bug fixes**: 100% (test before and after fix)

### Generating Coverage Reports

```bash
# Terminal report
pytest --cov=backend --cov-report=term-missing

# HTML report
pytest --cov=backend --cov-report=html
open htmlcov/index.html

# XML report (for CI/CD)
pytest --cov=backend --cov-report=xml

# Multiple reports
pytest --cov=backend --cov-report=term --cov-report=html --cov-report=xml
```

### Coverage Configuration

Coverage settings are in `pytest.ini`:

```ini
[pytest]
addopts = 
    --cov-report=term-missing
    --cov-report=html
    --cov-report=xml
```

## Test Markers

Available markers (defined in `pytest.ini`):

- `@pytest.mark.unit` - Unit tests
- `@pytest.mark.integration` - Integration tests
- `@pytest.mark.slow` - Slow-running tests
- `@pytest.mark.requires_ollama` - Requires Ollama service
- `@pytest.mark.requires_postgres` - Requires PostgreSQL

### Using Markers

```python
@pytest.mark.unit
def test_fast_unit():
    """Fast unit test."""
    pass

@pytest.mark.integration
@pytest.mark.slow
@pytest.mark.requires_postgres
def test_database_integration():
    """Slow integration test requiring database."""
    pass
```

## Integration Testing with Services

### Running Integration Tests Locally

1. **Start services**:
   ```bash
   docker-compose up -d
   ```

2. **Wait for services to be ready**:
   ```bash
   # Wait ~2 minutes for all services
   docker-compose ps
   ```

3. **Run integration tests**:
   ```bash
   pytest -m integration
   ```

4. **Stop services**:
   ```bash
   docker-compose down
   ```

### Testing Specific Services

```bash
# Test only PostgreSQL-dependent tests
pytest -m requires_postgres

# Test only Ollama-dependent tests
pytest -m requires_ollama
```

## Mocking Best Practices

### What to Mock

✅ **Always mock**:
- External services (LLM APIs, databases in unit tests)
- File system operations
- Network requests
- Time-dependent functions

❌ **Don't mock**:
- Code under test
- Simple data structures
- Pure functions

### Mocking Examples

```python
# Mock a function
@patch('module.function_name')
def test_with_mock(mock_function):
    mock_function.return_value = "mocked"
    # Test code

# Mock a class
@patch('module.ClassName')
def test_with_mock_class(MockClass):
    mock_instance = MockClass.return_value
    mock_instance.method.return_value = "mocked"
    # Test code

# Mock multiple things
@patch('module.function2')
@patch('module.function1')
def test_with_multiple_mocks(mock1, mock2):
    # Note: decorators are applied bottom-up
    # Test code
```

## Continuous Integration

Tests run automatically on GitHub Actions for:
- Every push to `main` or `develop`
- Every pull request

### CI Test Stages

1. **Lint**: Code formatting and style checks
2. **Unit Tests**: Fast, isolated tests
3. **Integration Tests**: Service connectivity tests
4. **Coverage**: Generate and upload coverage reports

### Local CI Simulation

Run the same checks as CI locally:

```bash
# Linting
black --check backend/ indexer/ evaluator/
flake8 backend/ indexer/ evaluator/
isort --check-only backend/ indexer/ evaluator/

# Tests
pytest --cov=backend --cov=indexer --cov=evaluator

# Docker validation
docker compose config
docker build -t test backend/
```

## Debugging Tests

### Run Tests in Debug Mode

```bash
# Stop on first failure
pytest -x

# Drop to debugger on failure
pytest --pdb

# Show print statements
pytest -s

# Very verbose
pytest -vv
```

### Using pytest with VS Code

Add to `.vscode/settings.json`:

```json
{
  "python.testing.pytestEnabled": true,
  "python.testing.pytestArgs": [
    "tests",
    "-v"
  ]
}
```

### Using pytest with PyCharm

1. Go to Settings → Tools → Python Integrated Tools
2. Set Default test runner to "pytest"
3. Right-click test file/function → Run/Debug

## Common Issues

### Import Errors

```bash
# Add project root to PYTHONPATH
export PYTHONPATH="${PYTHONPATH}:$(pwd)"
pytest

# Or install project in editable mode
pip install -e .
```

### Database Connection Errors

```bash
# Check if PostgreSQL is running
docker-compose ps postgres

# Check connection
docker exec -it rag_postgres psql -U raguser -d ragdb -c "SELECT 1"
```

### Ollama Connection Errors

```bash
# Check if Ollama is running
curl http://localhost:11434/api/version

# Restart Ollama
docker-compose restart ollama
```

## Performance Testing

### Benchmarking Tests

```bash
# Install pytest-benchmark
pip install pytest-benchmark

# Run benchmarks
pytest tests/ --benchmark-only
```

### Example Benchmark Test

```python
def test_retrieval_performance(benchmark):
    """Benchmark retrieval performance."""
    result = benchmark(retriever.retrieve, "test query", top_k=20)
    assert len(result) <= 20
```

## Best Practices

1. **Keep tests independent**: Each test should be able to run alone
2. **Use descriptive names**: `test_retrieve_with_empty_query` not `test1`
3. **One assertion per test** (when possible)
4. **Use fixtures** for common setup
5. **Test edge cases**: empty inputs, None, large inputs
6. **Test error handling**: Verify exceptions are raised correctly
7. **Keep tests fast**: Mock expensive operations
8. **Don't test third-party code**: Trust pytest, FastAPI, etc.
9. **Write tests first** for bugs (reproduce, then fix)
10. **Review test coverage** before submitting PRs

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Testing Best Practices](https://testdriven.io/blog/testing-best-practices/)
- [Effective Python Testing](https://realpython.com/pytest-python-testing/)

---

**Questions?** Check CONTRIBUTING.md or open an issue!

