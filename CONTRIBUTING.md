# Contributing to Agentic RAG System

Thank you for your interest in contributing to the Agentic RAG System! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [How to Contribute](#how-to-contribute)
- [Code Style Guidelines](#code-style-guidelines)
- [Testing Requirements](#testing-requirements)
- [Pull Request Process](#pull-request-process)
- [Issue Guidelines](#issue-guidelines)

## Code of Conduct

This project adheres to a Code of Conduct that all contributors are expected to follow. Please read [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before contributing.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/sample_rag_project_1.git
   cd sample_rag_project_1
   ```
3. **Add upstream remote**:
   ```bash
   git remote add upstream https://github.com/ORIGINAL_OWNER/sample_rag_project_1.git
   ```

## Development Setup

### Prerequisites

- Docker & Docker Compose
- Python 3.11 or higher
- 8GB RAM minimum
- 10GB disk space

### Local Development Environment

1. **Copy environment template**:
   ```bash
   cp env.template .env
   # Edit .env with your configuration
   ```

2. **Start services**:
   ```bash
   docker-compose up -d
   ```

3. **Set up Python virtual environment**:
   ```bash
   python3 -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install development dependencies**:
   ```bash
   pip install -r requirements-dev.txt
   pip install -r backend/requirements.txt
   pip install -r indexer/requirements.txt
   pip install -r evaluator/requirements.txt
   ```

5. **Install pre-commit hooks** (optional but recommended):
   ```bash
   pre-commit install
   ```

6. **Pull LLM model**:
   ```bash
   docker exec -it rag_ollama ollama pull gemma2:2b
   ```

## How to Contribute

### Reporting Bugs

1. **Check existing issues** to avoid duplicates
2. **Use the bug report template** when creating an issue
3. **Include**:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Environment details (OS, Docker version, etc.)
   - Relevant logs or error messages

### Suggesting Enhancements

1. **Use the feature request template**
2. **Clearly describe**:
   - The problem you're trying to solve
   - Your proposed solution
   - Alternative solutions considered
   - How it benefits other users

### Contributing Code

1. **Find or create an issue** describing what you'll work on
2. **Create a branch** from `main`:
   ```bash
   git checkout -b feature/your-feature-name
   # or
   git checkout -b fix/bug-description
   ```
3. **Make your changes** following our code style guidelines
4. **Write tests** for new functionality
5. **Update documentation** as needed
6. **Commit your changes** with clear messages:
   ```bash
   git commit -m "feat: add new retrieval strategy"
   # or
   git commit -m "fix: resolve memory leak in conversation storage"
   ```
7. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
8. **Create a Pull Request** to the `main` branch

## Code Style Guidelines

### Python Code Style

We follow **PEP 8** with some modifications:

- **Line length**: 100 characters maximum
- **Imports**: Organized in three groups (standard library, third-party, local)
- **Type hints**: Use type hints for all function arguments and return values
- **Docstrings**: Use Google-style docstrings

#### Example

```python
"""Module description."""
from typing import List, Dict, Any

from fastapi import FastAPI
from pydantic import BaseModel

from backend.rag.retriever import RAGRetriever


def process_query(
    query: str,
    top_k: int = 5,
    threshold: float = 0.7
) -> Dict[str, Any]:
    """
    Process a user query and return relevant results.
    
    Args:
        query: The user's search query
        top_k: Number of results to return
        threshold: Minimum similarity threshold
        
    Returns:
        Dictionary containing results and metadata
        
    Raises:
        ValueError: If query is empty
    """
    if not query:
        raise ValueError("Query cannot be empty")
    
    # Implementation here
    return {"results": [], "count": 0}
```

### Code Formatting

We use **Black** for automatic code formatting:

```bash
# Format all Python files
black .

# Check formatting without changes
black --check .
```

### Linting

We use **flake8** for linting:

```bash
# Run linter
flake8 backend/ indexer/ evaluator/ tests/

# Configuration in .flake8 or setup.cfg
```

### Import Sorting

We use **isort** for import organization:

```bash
# Sort imports
isort .

# Check import sorting
isort --check-only .
```

## Testing Requirements

### Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend --cov=indexer --cov=evaluator

# Run specific test file
pytest tests/test_retriever.py

# Run specific test
pytest tests/test_retriever.py::test_retrieve_documents
```

### Writing Tests

- **Unit tests**: Test individual functions/methods in isolation
- **Integration tests**: Test component interactions
- **End-to-end tests**: Test complete workflows

#### Test Structure

```python
"""Tests for the retriever module."""
import pytest
from backend.rag.retriever import RAGRetriever


def test_retrieve_documents(mock_vector_store):
    """Test document retrieval with valid query."""
    retriever = RAGRetriever()
    results = retriever.retrieve("test query", top_k=5)
    
    assert len(results) <= 5
    assert all(hasattr(r, 'score') for r in results)
    assert all(hasattr(r, 'text') for r in results)


def test_retrieve_with_empty_query():
    """Test retrieval with empty query raises error."""
    retriever = RAGRetriever()
    
    with pytest.raises(ValueError, match="Query cannot be empty"):
        retriever.retrieve("", top_k=5)
```

### Test Coverage

- **Minimum coverage**: 70% overall
- **New features**: 80% coverage for new code
- **Critical components**: 90% coverage (retrieval, re-ranking, memory)

## Pull Request Process

### Before Submitting

1. **Update documentation** for any user-facing changes
2. **Run tests** and ensure they pass:
   ```bash
   pytest
   ```
3. **Run linters**:
   ```bash
   black --check .
   flake8 .
   isort --check-only .
   ```
4. **Update CHANGELOG.md** if applicable
5. **Rebase on latest main**:
   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

### PR Description Template

```markdown
## Description
Brief description of what this PR does

## Type of Change
- [ ] Bug fix (non-breaking change which fixes an issue)
- [ ] New feature (non-breaking change which adds functionality)
- [ ] Breaking change (fix or feature that would cause existing functionality to not work as expected)
- [ ] Documentation update

## How Has This Been Tested?
Describe the tests you ran to verify your changes

## Checklist
- [ ] My code follows the style guidelines
- [ ] I have performed a self-review
- [ ] I have commented my code, particularly in hard-to-understand areas
- [ ] I have made corresponding changes to the documentation
- [ ] My changes generate no new warnings
- [ ] I have added tests that prove my fix is effective or that my feature works
- [ ] New and existing unit tests pass locally
- [ ] Any dependent changes have been merged and published
```

### Review Process

1. **Automated checks** must pass (CI/CD)
2. **At least one maintainer** must approve
3. **Address review feedback** promptly
4. **Squash commits** if requested
5. **Maintainer will merge** once approved

## Issue Guidelines

### Bug Reports

Use the bug report template and include:
- Clear, descriptive title
- Steps to reproduce
- Expected behavior
- Actual behavior
- Environment details
- Screenshots/logs if applicable

### Feature Requests

Use the feature request template and include:
- Clear, descriptive title
- Problem description
- Proposed solution
- Alternative solutions
- Additional context

### Good First Issues

Look for issues labeled `good first issue` if you're new to the project. These are typically:
- Well-defined and scoped
- Have clear acceptance criteria
- Don't require deep system knowledge

## Documentation

### Updating Documentation

- **README.md**: Update for user-facing features
- **Architecture docs**: Update for system design changes
- **API docs**: Auto-generated from FastAPI, update docstrings
- **Code comments**: Use for complex logic explanation

### Documentation Style

- Use clear, concise language
- Include code examples where helpful
- Keep formatting consistent
- Test all commands and examples

## Development Workflow

### Branch Naming

- `feature/description` - New features
- `fix/description` - Bug fixes
- `docs/description` - Documentation updates
- `refactor/description` - Code refactoring
- `test/description` - Test additions/updates

### Commit Messages

Follow the **Conventional Commits** specification:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

**Examples:**
```
feat(retriever): add hybrid search capability

fix(memory): resolve conversation history leak

docs(readme): update installation instructions

test(reranker): add cross-encoder tests
```

## Getting Help

- **Documentation**: Check README.md and docs/
- **Issues**: Search existing issues
- **Discussions**: Use GitHub Discussions for questions
- **Discord/Slack**: Join our community (if available)

## Recognition

Contributors will be recognized in:
- CONTRIBUTORS.md file
- Release notes for significant contributions
- GitHub contributors page

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for contributing to the Agentic RAG System! 🎉

