#!/bin/bash

# Configuration Validation Script
# Validates environment variables and service connectivity

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

# Project root
PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"

echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Configuration Validation${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

# Check for .env file
echo -e "${BLUE}Checking environment configuration...${NC}"

if [ -f "$PROJECT_ROOT/.env" ]; then
    echo -e "${GREEN}✓ .env file found${NC}"
    source "$PROJECT_ROOT/.env"
else
    echo -e "${YELLOW}⚠ .env file not found${NC}"
    if [ -f "$PROJECT_ROOT/env.template" ]; then
        echo -e "${YELLOW}  Creating .env from env.template...${NC}"
        cp "$PROJECT_ROOT/env.template" "$PROJECT_ROOT/.env"
        echo -e "${GREEN}✓ Created .env file${NC}"
        source "$PROJECT_ROOT/.env"
    else
        echo -e "${RED}✗ Neither .env nor env.template found${NC}"
        exit 1
    fi
fi

# Validate required variables
echo ""
echo -e "${BLUE}Validating required environment variables...${NC}"

required_vars=(
    "POSTGRES_USER"
    "POSTGRES_PASSWORD"
    "POSTGRES_DB"
    "DATABASE_URL"
    "OLLAMA_HOST"
    "LLM_MODEL"
    "EMBEDDING_MODEL"
)

missing_vars=()

for var in "${required_vars[@]}"; do
    if [ -z "${!var}" ]; then
        missing_vars+=("$var")
        echo -e "${RED}✗ $var is not set${NC}"
    else
        echo -e "${GREEN}✓ $var is set${NC}"
    fi
done

if [ ${#missing_vars[@]} -ne 0 ]; then
    echo ""
    echo -e "${RED}Error: Missing required environment variables${NC}"
    echo "Please set the following variables in .env:"
    printf '%s\n' "${missing_vars[@]}"
    exit 1
fi

# Check password security
echo ""
echo -e "${BLUE}Checking security configuration...${NC}"

if [ "$POSTGRES_PASSWORD" == "ragpassword" ]; then
    echo -e "${YELLOW}⚠ WARNING: Using default PostgreSQL password${NC}"
    echo "  Consider changing it in production"
else
    echo -e "${GREEN}✓ Custom PostgreSQL password configured${NC}"
fi

# Validate Docker Compose file
echo ""
echo -e "${BLUE}Validating Docker Compose configuration...${NC}"

if docker compose config > /dev/null 2>&1; then
    echo -e "${GREEN}✓ docker-compose.yml is valid${NC}"
else
    echo -e "${RED}✗ docker-compose.yml validation failed${NC}"
    exit 1
fi

# Check Docker is running
echo ""
echo -e "${BLUE}Checking Docker daemon...${NC}"

if docker info > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Docker is running${NC}"
else
    echo -e "${RED}✗ Docker is not running${NC}"
    echo "  Please start Docker and try again"
    exit 1
fi

# Check service connectivity (if services are running)
echo ""
echo -e "${BLUE}Checking service connectivity...${NC}"

# PostgreSQL
if nc -z localhost ${POSTGRES_PORT:-5432} 2>/dev/null || timeout 1 bash -c "cat < /dev/null > /dev/tcp/localhost/${POSTGRES_PORT:-5432}" 2>/dev/null; then
    echo -e "${GREEN}✓ PostgreSQL port is accessible${NC}"
else
    echo -e "${YELLOW}⚠ PostgreSQL port not accessible (service may not be running)${NC}"
fi

# Ollama
if curl -s http://localhost:11434/api/version > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Ollama is accessible${NC}"
else
    echo -e "${YELLOW}⚠ Ollama not accessible (service may not be running)${NC}"
fi

# Backend
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Backend API is accessible${NC}"
else
    echo -e "${YELLOW}⚠ Backend API not accessible (service may not be running)${NC}"
fi

# Phoenix
if curl -s http://localhost:6006 > /dev/null 2>&1; then
    echo -e "${GREEN}✓ Phoenix is accessible${NC}"
else
    echo -e "${YELLOW}⚠ Phoenix not accessible (service may not be running)${NC}"
fi

# Check disk space
echo ""
echo -e "${BLUE}Checking system resources...${NC}"

available_space=$(df -h . | awk 'NR==2 {print $4}')
echo -e "${GREEN}✓ Available disk space: $available_space${NC}"

if command -v free &> /dev/null; then
    available_mem=$(free -h | awk 'NR==2 {print $7}')
    echo -e "${GREEN}✓ Available memory: $available_mem${NC}"
fi

# Summary
echo ""
echo -e "${BLUE}============================================${NC}"
echo -e "${BLUE}   Validation Summary${NC}"
echo -e "${BLUE}============================================${NC}"
echo ""

if [ ${#missing_vars[@]} -eq 0 ]; then
    echo -e "${GREEN}✓ All configuration checks passed${NC}"
    echo ""
    echo "System is ready for deployment!"
    echo ""
    echo "Next steps:"
    echo "1. Start services: docker-compose up -d"
    echo "2. Pull LLM model: ./scripts/pull_models.sh"
    echo "3. Index documents: cd indexer && python main.py ../sample_docs"
    echo "4. Run demo: ./scripts/demo.sh"
    exit 0
else
    echo -e "${RED}✗ Configuration validation failed${NC}"
    echo ""
    echo "Please fix the issues above and try again"
    exit 1
fi

