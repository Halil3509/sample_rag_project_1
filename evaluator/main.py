"""RAGAs evaluator for assessing RAG system performance."""
import argparse
import json
import sys
from pathlib import Path
from typing import List, Dict, Any
from datetime import datetime

import httpx
from datasets import Dataset
from ragas import evaluate
from ragas.metrics import (
    faithfulness,
    answer_relevancy,
    context_precision,
    context_recall,
)
from tqdm import tqdm

import config


class RAGEvaluator:
    """Evaluates RAG system using RAGAs metrics."""
    
    def __init__(self, backend_url: str):
        """
        Initialize the evaluator.
        
        Args:
            backend_url: URL of the backend API
        """
        self.backend_url = backend_url
        self.client = httpx.Client(timeout=120.0)
    
    def load_test_queries(self, file_path: str) -> List[Dict[str, Any]]:
        """
        Load test queries from JSON file.
        
        Args:
            file_path: Path to test queries JSON file
            
        Returns:
            List of test query dictionaries
        """
        with open(file_path, 'r') as f:
            return json.load(f)
    
    def query_backend(self, query: str) -> Dict[str, Any]:
        """
        Query the backend API.
        
        Args:
            query: User query
            
        Returns:
            Response dictionary with answer and citations
        """
        try:
            response = self.client.post(
                f"{self.backend_url}/v1/chat/completions",
                json={
                    "model": "gemma2-2b-rag",
                    "messages": [
                        {"role": "user", "content": query}
                    ]
                }
            )
            response.raise_for_status()
            data = response.json()
            
            # Extract answer and contexts
            answer = data["choices"][0]["message"]["content"]
            citations = data.get("citations", [])
            contexts = [c["text"] for c in citations]
            
            return {
                "answer": answer,
                "contexts": contexts,
                "citations": citations
            }
        except Exception as e:
            print(f"Error querying backend: {str(e)}")
            return {
                "answer": "Error",
                "contexts": [],
                "citations": []
            }
    
    def prepare_evaluation_dataset(
        self, 
        test_queries: List[Dict[str, Any]]
    ) -> Dataset:
        """
        Prepare dataset for RAGAs evaluation.
        
        Args:
            test_queries: List of test queries with ground truth
            
        Returns:
            HuggingFace Dataset for evaluation
        """
        questions = []
        answers = []
        contexts = []
        ground_truths = []
        
        print("\nQuerying backend for all test cases...")
        for test_case in tqdm(test_queries):
            query = test_case["query"]
            ground_truth = test_case["ground_truth"]
            
            # Query the backend
            result = self.query_backend(query)
            
            questions.append(query)
            answers.append(result["answer"])
            contexts.append(result["contexts"])
            ground_truths.append(ground_truth)
        
        # Create dataset
        dataset_dict = {
            "question": questions,
            "answer": answers,
            "contexts": contexts,
            "ground_truth": ground_truths,
        }
        
        return Dataset.from_dict(dataset_dict)
    
    def evaluate_system(
        self, 
        test_queries_file: str
    ) -> Dict[str, Any]:
        """
        Run full evaluation on the RAG system.
        
        Args:
            test_queries_file: Path to test queries JSON file
            
        Returns:
            Evaluation results dictionary
        """
        print("=" * 60)
        print("RAG SYSTEM EVALUATION")
        print("=" * 60)
        
        # Load test queries
        print(f"\nLoading test queries from: {test_queries_file}")
        test_queries = self.load_test_queries(test_queries_file)
        print(f"Loaded {len(test_queries)} test queries")
        
        # Prepare dataset
        dataset = self.prepare_evaluation_dataset(test_queries)
        
        # Run evaluation
        print("\nRunning RAGAs evaluation...")
        print("Metrics: Faithfulness, Answer Relevancy, Context Precision, Context Recall")
        
        try:
            results = evaluate(
                dataset,
                metrics=[
                    faithfulness,
                    answer_relevancy,
                    context_precision,
                    context_recall,
                ]
            )
            
            return {
                "success": True,
                "metrics": results,
                "num_queries": len(test_queries),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"\n✗ Evaluation failed: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "num_queries": len(test_queries),
                "timestamp": datetime.now().isoformat()
            }
    
    def generate_report(
        self, 
        results: Dict[str, Any],
        output_file: str
    ):
        """
        Generate a human-readable evaluation report.
        
        Args:
            results: Evaluation results
            output_file: Path to output report file
        """
        report_lines = []
        report_lines.append("=" * 60)
        report_lines.append("RAG SYSTEM EVALUATION REPORT")
        report_lines.append("=" * 60)
        report_lines.append(f"\nTimestamp: {results['timestamp']}")
        report_lines.append(f"Test Queries: {results['num_queries']}")
        report_lines.append("")
        
        if results["success"]:
            metrics = results["metrics"]
            report_lines.append("METRICS:")
            report_lines.append("-" * 60)
            
            for metric_name, score in metrics.items():
                if isinstance(score, (int, float)):
                    percentage = score * 100
                    status = "✓" if score >= 0.7 else "⚠"
                    report_lines.append(f"{status} {metric_name:.<40} {score:.3f} ({percentage:.1f}%)")
            
            report_lines.append("")
            report_lines.append("INTERPRETATION:")
            report_lines.append("-" * 60)
            report_lines.append("• Faithfulness: How grounded answers are in retrieved context")
            report_lines.append("• Answer Relevancy: How relevant answers are to questions")
            report_lines.append("• Context Precision: How precise retrieved contexts are")
            report_lines.append("• Context Recall: How well contexts cover needed information")
            report_lines.append("")
            report_lines.append("Target Score: ≥ 0.70 (70%)")
            report_lines.append("")
            
            # Overall assessment
            avg_score = sum(
                v for v in metrics.values() if isinstance(v, (int, float))
            ) / len([v for v in metrics.values() if isinstance(v, (int, float))])
            
            report_lines.append("OVERALL ASSESSMENT:")
            report_lines.append("-" * 60)
            if avg_score >= 0.8:
                report_lines.append(f"✓ EXCELLENT (Average: {avg_score:.3f})")
            elif avg_score >= 0.7:
                report_lines.append(f"✓ GOOD (Average: {avg_score:.3f})")
            elif avg_score >= 0.6:
                report_lines.append(f"⚠ ACCEPTABLE (Average: {avg_score:.3f})")
            else:
                report_lines.append(f"✗ NEEDS IMPROVEMENT (Average: {avg_score:.3f})")
        else:
            report_lines.append(f"✗ EVALUATION FAILED")
            report_lines.append(f"Error: {results['error']}")
        
        report_lines.append("=" * 60)
        
        # Print to console
        report_text = "\n".join(report_lines)
        print("\n" + report_text)
        
        # Save to file
        with open(output_file, 'w') as f:
            f.write(report_text)
        
        print(f"\nReport saved to: {output_file}")


def main():
    """Main entry point for the evaluator."""
    parser = argparse.ArgumentParser(
        description="Evaluate RAG system using RAGAs metrics",
        formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--backend-url",
        type=str,
        default=config.BACKEND_API_URL,
        help=f"Backend API URL (default: {config.BACKEND_API_URL})"
    )
    parser.add_argument(
        "--test-queries",
        type=str,
        default=config.TEST_QUERIES_FILE,
        help=f"Test queries JSON file (default: {config.TEST_QUERIES_FILE})"
    )
    parser.add_argument(
        "--output",
        type=str,
        default=config.EVALUATION_OUTPUT_FILE,
        help=f"Output JSON file (default: {config.EVALUATION_OUTPUT_FILE})"
    )
    parser.add_argument(
        "--report",
        type=str,
        default=config.EVALUATION_REPORT_FILE,
        help=f"Output report file (default: {config.EVALUATION_REPORT_FILE})"
    )
    
    args = parser.parse_args()
    
    # Validate test queries file
    if not Path(args.test_queries).exists():
        print(f"Error: Test queries file not found: {args.test_queries}")
        sys.exit(1)
    
    # Initialize evaluator
    evaluator = RAGEvaluator(args.backend_url)
    
    # Check backend health
    print(f"Checking backend health at {args.backend_url}...")
    try:
        response = evaluator.client.get(f"{args.backend_url}/health")
        response.raise_for_status()
        print("✓ Backend is healthy\n")
    except Exception as e:
        print(f"✗ Backend is not responding: {str(e)}")
        print("Please ensure the backend is running before evaluation.")
        sys.exit(1)
    
    # Run evaluation
    results = evaluator.evaluate_system(args.test_queries)
    
    # Save results
    with open(args.output, 'w') as f:
        json.dump(results, f, indent=2)
    print(f"\nResults saved to: {args.output}")
    
    # Generate report
    evaluator.generate_report(results, args.report)
    
    # Exit with appropriate code
    if results["success"]:
        print("\n✓ Evaluation completed successfully!")
        sys.exit(0)
    else:
        print("\n✗ Evaluation failed!")
        sys.exit(1)


if __name__ == "__main__":
    main()

