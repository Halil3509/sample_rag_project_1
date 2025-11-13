"""Configuration for the RAGAs evaluator."""
import os
from dotenv import load_dotenv

load_dotenv()

# Backend API Configuration
BACKEND_API_URL = os.getenv("BACKEND_API_URL", "http://localhost:8000")

# Evaluation Configuration
TEST_QUERIES_FILE = "test_queries.json"
EVALUATION_OUTPUT_FILE = "evaluation_results.json"
EVALUATION_REPORT_FILE = "evaluation_report.txt"

