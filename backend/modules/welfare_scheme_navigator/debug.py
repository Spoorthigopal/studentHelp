#!/usr/bin/env python3
"""
Comprehensive RAG Debug Script
Tests each component: Environment, APIs, Embeddings, Vector DB, Retrieval
"""

import os
import sys
import json
from typing import List, Dict
from dotenv import load_dotenv

print("=" * 80)
print("PHASE 1: ENVIRONMENT VARIABLES")
print("=" * 80)

load_dotenv()

openai_key = os.getenv("OPENAI_API_KEY", "NOT SET")
nvidia_key = os.getenv("NVIDIA_API_KEY", "NOT SET")
pinecone_key = os.getenv("PINECONE_API_KEY", "NOT SET")
pinecone_index = os.getenv("PINECONE_INDEX_NAME", "NOT SET")
groq_key = os.getenv("GROQ_API_KEY", "NOT SET")

print(f"✓ OPENAI_API_KEY: {openai_key[:20]}..." if openai_key != "NOT SET" else f"✗ OPENAI_API_KEY: NOT SET")
print(f"✓ NVIDIA_API_KEY: {nvidia_key[:20]}..." if nvidia_key != "NOT SET" else f"- NVIDIA_API_KEY: NOT SET (optional)")
print(f"✓ PINECONE_API_KEY: {pinecone_key[:20]}..." if pinecone_key != "NOT SET" else f"✗ PINECONE_API_KEY: NOT SET")
print(f"✓ PINECONE_INDEX_NAME: {pinecone_index}" if pinecone_index != "NOT SET" else f"✗ PINECONE_INDEX_NAME: NOT SET")
print(f"✓ GROQ_API_KEY: {groq_key[:20]}..." if groq_key != "NOT SET" else f"- GROQ_API_KEY: NOT SET (optional)")

# Check for dummy values
if "your-" in openai_key.lower() or "your-" in pinecone_key.lower():
    print("\n⚠️  WARNING: API keys appear to be placeholder values!")

print("\n" + "=" * 80)
print("PHASE 2: CHECK JSON KNOWLEDGE BASE")
print("=" * 80)

json_path = os.path.join(os.path.dirname(__file__), "files", "WelfareSchemeNavigator_RAG_v2.json")
print(f"Expected JSON path: {json_path}")

if os.path.exists(json_path):
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        schemes = data.get("schemes", [])
        print(f"✓ JSON file found and loaded successfully")
        print(f"✓ Number of schemes: {len(schemes)}")
        if schemes:
            print(f"✓ First scheme keys: {list(schemes[0].keys())}")
    except Exception as e:
        print(f"✗ Error loading JSON: {e}")
else:
    print(f"✗ JSON file NOT FOUND at {json_path}")
    print("  ✗ This is likely the ROOT CAUSE of retrieval failure!")

print("\n" + "=" * 80)
print("PHASE 3: CHECK PYTHON DEPENDENCIES")
print("=" * 80)

required_packages = {
    "openai": "OpenAI API client",
    "pinecone": "Pinecone vector DB client",
    "langchain": "LangChain framework",
    "flask": "Flask web framework",
    "dotenv": "Environment variable loader"
}

missing_packages = []
for package_name, description in required_packages.items():
    try:
        __import__(package_name)
        print(f"✓ {package_name}: {description}")
    except ImportError:
        print(f"✗ {package_name}: NOT INSTALLED - {description}")
        missing_packages.append(package_name)

if missing_packages:
    print(f"\n⚠️  Missing packages: {', '.join(missing_packages)}")
    print(f"   Run: pip install {' '.join(missing_packages)}")

print("\n" + "=" * 80)
print("PHASE 4: TEST OPENAI API CONNECTION")
print("=" * 80)

if openai_key != "NOT SET" and "your-" not in openai_key.lower():
    try:
        from openai import OpenAI
        client = OpenAI(api_key=openai_key)
        
        # Test with a minimal embedding
        response = client.embeddings.create(
            input="test",
            model="text-embedding-3-small"
        )
        embedding_dim = len(response.data[0].embedding)
        print(f"✓ OpenAI API connection successful")
        print(f"✓ Embedding model: text-embedding-3-small")
        print(f"✓ Embedding dimension: {embedding_dim}")
    except Exception as e:
        print(f"✗ OpenAI API error: {e}")
else:
    print(f"- OpenAI API key not set or is placeholder. Skipping test.")

print("\n" + "=" * 80)
print("PHASE 5: TEST PINECONE CONNECTION")
print("=" * 80)

if pinecone_key != "NOT SET" and "your-" not in pinecone_key.lower():
    try:
        from pinecone import Pinecone
        pc = Pinecone(api_key=pinecone_key)
        
        # List indexes
        indexes = pc.list_indexes()
        print(f"✓ Pinecone API connection successful")
        print(f"✓ Available indexes: {indexes}")
        
        # Try to get the specific index
        if pinecone_index != "NOT SET":
            try:
                index = pc.Index(pinecone_index)
                stats = index.describe_index_stats()
                print(f"✓ Index '{pinecone_index}' found")
                print(f"✓ Dimension: {stats.get('dimension', 'unknown')}")
                print(f"✓ Vector count: {stats.get('total_vector_count', 'unknown')}")
            except Exception as e:
                print(f"✗ Index '{pinecone_index}' error: {e}")
    except Exception as e:
        print(f"✗ Pinecone API error: {e}")
else:
    print(f"- Pinecone API key not set or is placeholder. Skipping test.")

print("\n" + "=" * 80)
print("PHASE 6: TEST INGESTION PIPELINE (if JSON exists)")
print("=" * 80)

if os.path.exists(json_path):
    try:
        from jsonreader import read_json
        from chunker import chunk_json_data
        
        # Load JSON
        data = read_json(json_path)
        print(f"✓ Loaded {len(data)} documents from JSON")
        
        # Create chunks
        chunks = chunk_json_data(data)
        print(f"✓ Created {len(chunks)} chunks")
        
        if chunks:
            print(f"✓ Sample chunk length: {len(chunks[0])} characters")
            print(f"✓ First 100 chars of first chunk: {chunks[0][:100]}...")
    except Exception as e:
        print(f"✗ Ingestion pipeline error: {e}")
else:
    print("- JSON file not found. Skipping ingestion test.")

print("\n" + "=" * 80)
print("PHASE 7: SUMMARY & RECOMMENDATIONS")
print("=" * 80)

issues = []

if not os.path.exists(json_path):
    issues.append("❌ JSON knowledge base file is MISSING")

if "your-" in openai_key.lower() or openai_key == "NOT SET":
    issues.append("❌ OpenAI API key is not set or is a placeholder")

if "your-" in pinecone_key.lower() or pinecone_key == "NOT SET":
    issues.append("❌ Pinecone API key is not set or is a placeholder")

if missing_packages:
    issues.append(f"❌ Missing Python packages: {', '.join(missing_packages)}")

if issues:
    print("DETECTED ISSUES:")
    for issue in issues:
        print(f"  {issue}")
else:
    print("✓ No issues detected. RAG pipeline should be operational.")

print("\n" + "=" * 80)
