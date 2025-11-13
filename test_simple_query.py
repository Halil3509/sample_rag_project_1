#!/usr/bin/env python3
"""Simple test script to demonstrate the RAG system."""
import requests
import json
import sys

def test_chat(question):
    """Test a chat query."""
    print(f"\n{'='*60}")
    print(f"💬 Question: {question}")
    print('='*60)
    
    try:
        response = requests.post(
            "http://localhost:8000/v1/chat/completions",
            json={
                "model": "gemma2-2b-rag",
                "messages": [
                    {"role": "user", "content": question}
                ]
            },
            timeout=30
        )
        response.raise_for_status()
        
        result = response.json()
        answer = result["choices"][0]["message"]["content"]
        citations = result.get("citations", [])
        
        print(f"\n🤖 Answer:\n{answer}\n")
        
        if citations:
            print("📚 Sources Used:")
            for i, cite in enumerate(citations, 1):
                source = cite.get('source', 'Unknown')
                score = cite.get('score', 0)
                text = cite.get('text', '')[:100]
                print(f"  [{i}] {source} (relevance: {score:.2f})")
                print(f"      {text}...")
        else:
            print("ℹ️  No indexed documents - responding from model knowledge")
        
        return result
        
    except requests.exceptions.RequestException as e:
        print(f"❌ Error: {e}")
        return None
    except Exception as e:
        print(f"❌ Unexpected error: {e}")
        return None

def main():
    print("\n" + "="*60)
    print("🎯 Agentic RAG System - Demo Test")
    print("="*60)
    
    # Test 1: Simple greeting
    test_chat("Hello! Can you introduce yourself?")
    
    # Test 2: Knowledge question
    test_chat("What is machine learning?")
    
    # Test 3: Technical question
    test_chat("Explain neural networks")
    
    print("\n" + "="*60)
    print("✅ Demo Complete!")
    print("="*60)
    print("\n💡 Tips:")
    print("  • Index your documents to get answers from your own data")
    print("  • View traces at http://localhost:6006")
    print("  • Check metrics at http://localhost:8000/metrics")
    print()

if __name__ == "__main__":
    main()

