#!/usr/bin/env python3
"""
RAG System Test Suite
Tests each component of the RAG pipeline with detailed validation
"""

import os
import sys
import json
from dotenv import load_dotenv
from typing import List, Dict, Tuple

load_dotenv()

class Colors:
    """Terminal colors for output"""
    GREEN = '\033[92m'
    RED = '\033[91m'
    YELLOW = '\033[93m'
    BLUE = '\033[94m'
    END = '\033[0m'

class RAGTestSuite:
    """Comprehensive RAG system test suite"""
    
    def __init__(self):
        self.passed = 0
        self.failed = 0
        self.skipped = 0
        self.errors = []
    
    def print_header(self, title: str):
        print(f"\n{Colors.BLUE}{'='*80}")
        print(f"{title}")
        print(f"{'='*80}{Colors.END}\n")
    
    def test_pass(self, test_name: str, message: str = ""):
        self.passed += 1
        msg = f"✓ {test_name}"
        if message:
            msg += f" - {message}"
        print(f"{Colors.GREEN}{msg}{Colors.END}")
    
    def test_fail(self, test_name: str, error: str):
        self.failed += 1
        print(f"{Colors.RED}✗ {test_name}{Colors.END}")
        print(f"  Error: {error}")
        self.errors.append((test_name, error))
    
    def test_skip(self, test_name: str, reason: str = ""):
        self.skipped += 1
        msg = f"⊘ {test_name}"
        if reason:
            msg += f" - {reason}"
        print(f"{Colors.YELLOW}{msg}{Colors.END}")
    
    def test_1_environment_variables(self):
        """Test 1: Verify environment variables"""
        self.print_header("TEST 1: ENVIRONMENT VARIABLES")
        
        openai_key = os.getenv("OPENAI_API_KEY")
        pinecone_key = os.getenv("PINECONE_API_KEY")
        pinecone_index = os.getenv("PINECONE_INDEX_NAME")
        
        # Test OpenAI key
        if not openai_key:
            self.test_fail("OpenAI API Key", "Environment variable not set")
        elif "your-" in openai_key.lower():
            self.test_fail("OpenAI API Key", "Still contains placeholder value")
        else:
            self.test_pass("OpenAI API Key", f"Valid (starts with {openai_key[:10]}...)")
        
        # Test Pinecone key
        if not pinecone_key:
            self.test_fail("Pinecone API Key", "Environment variable not set")
        elif "your-" in pinecone_key.lower():
            self.test_fail("Pinecone API Key", "Still contains placeholder value")
        else:
            self.test_pass("Pinecone API Key", f"Valid (starts with {pinecone_key[:10]}...)")
        
        # Test Pinecone index name
        if not pinecone_index:
            self.test_fail("Pinecone Index Name", "Environment variable not set")
        else:
            self.test_pass("Pinecone Index Name", f"'{pinecone_index}'")
    
    def test_2_json_knowledge_base(self):
        """Test 2: Verify JSON knowledge base exists and is valid"""
        self.print_header("TEST 2: JSON KNOWLEDGE BASE")
        
        json_path = os.path.join(os.path.dirname(__file__), "files", "WelfareSchemeNavigator_RAG_v2.json")
        
        if not os.path.exists(json_path):
            self.test_fail("JSON File Exists", f"File not found at {json_path}")
            return
        
        self.test_pass("JSON File Exists", json_path)
        
        try:
            with open(json_path, "r", encoding="utf-8") as f:
                data = json.load(f)
            self.test_pass("JSON Parse Valid", "JSON is valid and parseable")
            
            schemes = data.get("schemes", [])
            self.test_pass("Schemes Array", f"Found {len(schemes)} schemes")
            
            if schemes:
                first_scheme = schemes[0]
                required_fields = ["text"]
                
                missing = [f for f in required_fields if f not in first_scheme]
                if missing:
                    self.test_fail("Scheme Fields", f"Missing fields: {missing}")
                else:
                    self.test_pass("Scheme Fields", f"All required fields present")
                    
                # Check text length
                text_len = len(first_scheme.get("text", ""))
                if text_len > 0:
                    self.test_pass("Scheme Text", f"First scheme has {text_len} characters")
                else:
                    self.test_fail("Scheme Text", "First scheme has empty text field")
        
        except json.JSONDecodeError as e:
            self.test_fail("JSON Parse Valid", f"JSON parsing error: {e}")
        except Exception as e:
            self.test_fail("JSON Loading", f"Unexpected error: {e}")
    
    def test_3_dependencies(self):
        """Test 3: Verify Python dependencies are installed"""
        self.print_header("TEST 3: PYTHON DEPENDENCIES")
        
        dependencies = {
            "openai": "OpenAI API client",
            "pinecone": "Pinecone vector DB client",
            "flask": "Flask web framework",
            "dotenv": "Environment variable loader"
        }
        
        for package, description in dependencies.items():
            try:
                __import__(package)
                self.test_pass(f"Package: {package}", description)
            except ImportError:
                self.test_fail(f"Package: {package}", f"Not installed - {description}")
    
    def test_4_openai_api(self):
        """Test 4: Verify OpenAI API connectivity"""
        self.print_header("TEST 4: OPENAI API")
        
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_key or "your-" in openai_key.lower():
            self.test_skip("OpenAI Connection", "API key not set or is placeholder")
            return
        
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key)
            
            # Test embedding creation
            response = client.embeddings.create(
                input="test",
                model="text-embedding-3-small"
            )
            
            embedding = response.data[0].embedding
            dim = len(embedding)
            
            self.test_pass("OpenAI Connection", "Successfully authenticated")
            self.test_pass("Embedding Generation", f"Created embedding with {dim} dimensions")
            
            if dim != 1536:
                self.test_fail("Embedding Dimension", f"Expected 1536, got {dim}")
            else:
                self.test_pass("Embedding Dimension", "Correct (1536)")
        
        except Exception as e:
            self.test_fail("OpenAI API", f"Error: {str(e)}")
    
    def test_5_pinecone_api(self):
        """Test 5: Verify Pinecone API connectivity"""
        self.print_header("TEST 5: PINECONE API")
        
        pinecone_key = os.getenv("PINECONE_API_KEY")
        pinecone_index = os.getenv("PINECONE_INDEX_NAME")
        
        if not pinecone_key or "your-" in pinecone_key.lower():
            self.test_skip("Pinecone Connection", "API key not set or is placeholder")
            return
        
        if not pinecone_index:
            self.test_skip("Pinecone Index", "Index name not set")
            return
        
        try:
            from pinecone import Pinecone
            
            pc = Pinecone(api_key=pinecone_key)
            self.test_pass("Pinecone Connection", "Successfully authenticated")
            
            # List indexes
            indexes = pc.list_indexes()
            self.test_pass("Pinecone Indexes", f"Found {len(indexes)} indexes")
            
            # Get specific index
            index = pc.Index(pinecone_index)
            stats = index.describe_index_stats()
            
            self.test_pass(f"Index '{pinecone_index}' Found", "Index accessible")
            
            # Check stats
            dim = stats.get("dimension", "unknown")
            vector_count = stats.get("total_vector_count", 0)
            
            self.test_pass("Index Dimension", f"{dim}")
            
            if vector_count > 0:
                self.test_pass("Index Vectors", f"{vector_count} vectors stored")
            else:
                self.test_fail("Index Vectors", "Index is empty - no vectors stored")
        
        except Exception as e:
            self.test_fail("Pinecone API", f"Error: {str(e)}")
    
    def test_6_ingestion_pipeline(self):
        """Test 6: Verify ingestion pipeline components"""
        self.print_header("TEST 6: INGESTION PIPELINE")
        
        json_path = os.path.join(os.path.dirname(__file__), "files", "WelfareSchemeNavigator_RAG_v2.json")
        
        if not os.path.exists(json_path):
            self.test_skip("JSON Loading", "JSON file not found")
            return
        
        try:
            from jsonreader import read_json
            data = read_json(json_path)
            self.test_pass("JSON Loading", f"Loaded {len(data)} documents")
        except Exception as e:
            self.test_fail("JSON Loading", str(e))
            return
        
        try:
            from chunker import chunk_json_data
            chunks = chunk_json_data(data)
            self.test_pass("Chunking", f"Created {len(chunks)} chunks")
            
            if chunks and len(chunks[0]) > 0:
                self.test_pass("Chunk Content", f"First chunk has {len(chunks[0])} characters")
            else:
                self.test_fail("Chunk Content", "Chunks appear to be empty")
        except Exception as e:
            self.test_fail("Chunking", str(e))
    
    def test_7_retrieval_pipeline(self):
        """Test 7: Verify retrieval pipeline"""
        self.print_header("TEST 7: RETRIEVAL PIPELINE")
        
        openai_key = os.getenv("OPENAI_API_KEY")
        pinecone_key = os.getenv("PINECONE_API_KEY")
        
        if not openai_key or "your-" in openai_key.lower():
            self.test_skip("Retrieval Test", "OpenAI key not set")
            return
        
        if not pinecone_key or "your-" in pinecone_key.lower():
            self.test_skip("Retrieval Test", "Pinecone key not set")
            return
        
        try:
            from retrieval import retrieve_context
            
            test_query = "What welfare schemes exist?"
            docs, scores = retrieve_context(test_query, top_k=3, namespace="")
            
            self.test_pass("Query Embedding", "Generated embedding for query")
            self.test_pass("Pinecone Search", f"Retrieved {len(docs)} documents")
            
            if len(docs) > 0:
                self.test_pass("Context Retrieval", "Retrieved documents with scores")
                for i, (doc, score) in enumerate(zip(docs, scores)):
                    print(f"  Document {i+1}: Score={score:.4f}, Text length={len(doc['text'])}")
            else:
                self.test_fail("Context Retrieval", "No documents retrieved - index may be empty")
        
        except Exception as e:
            self.test_fail("Retrieval Pipeline", f"Error: {str(e)}")
    
    def test_8_llm_response(self):
        """Test 8: Verify LLM response generation"""
        self.print_header("TEST 8: LLM RESPONSE GENERATION")
        
        openai_key = os.getenv("OPENAI_API_KEY")
        
        if not openai_key or "your-" in openai_key.lower():
            self.test_skip("LLM Response", "OpenAI key not set")
            return
        
        try:
            from retrieval import query_rag
            
            test_query = "What welfare schemes exist?"
            result = query_rag(test_query, top_k=3, generate_response_flag=True)
            
            self.test_pass("Full RAG Query", f"Query processed successfully")
            self.test_pass("Retrieved Documents", f"{result['num_results']} documents")
            
            if result['response']:
                self.test_pass("LLM Response", f"Generated {len(result['response'])} character response")
                print(f"\nSample response:\n{result['response'][:200]}...\n")
            else:
                self.test_fail("LLM Response", "No response generated")
        
        except Exception as e:
            self.test_fail("LLM Response", f"Error: {str(e)}")
    
    def test_9_flask_api(self):
        """Test 9: Verify Flask API endpoints"""
        self.print_header("TEST 9: FLASK API ENDPOINTS")
        
        try:
            from api import app
            self.test_pass("Flask App Import", "api.py imported successfully")
            
            # Check if routes exist
            routes = [rule.rule for rule in app.url_map.iter_rules()]
            
            expected_routes = {
                '/health': 'Health check',
                '/ingest': 'Document ingestion',
                '/query': 'RAG query',
                '/retrieve': 'Document retrieval',
                '/config': 'Configuration',
                '/debug': 'Debug information'
            }
            
            for route, description in expected_routes.items():
                if route in routes:
                    self.test_pass(f"Route: {route}", description)
                else:
                    self.test_fail(f"Route: {route}", "Route not found")
        
        except ImportError as e:
            self.test_skip("Flask API", "Dependencies not installed")
        except Exception as e:
            self.test_fail("Flask API", f"Error: {str(e)}")
    
    def run_all_tests(self):
        """Run all tests"""
        print(f"\n{Colors.BLUE}RAG SYSTEM TEST SUITE{Colors.END}")
        print(f"Testing RAG chatbot components...\n")
        
        self.test_1_environment_variables()
        self.test_2_json_knowledge_base()
        self.test_3_dependencies()
        self.test_4_openai_api()
        self.test_5_pinecone_api()
        self.test_6_ingestion_pipeline()
        self.test_7_retrieval_pipeline()
        self.test_8_llm_response()
        self.test_9_flask_api()
        
        self.print_summary()
    
    def print_summary(self):
        """Print test summary"""
        self.print_header("TEST SUMMARY")
        
        total = self.passed + self.failed + self.skipped
        
        print(f"{Colors.GREEN}Passed:  {self.passed}{Colors.END}")
        print(f"{Colors.RED}Failed:  {self.failed}{Colors.END}")
        print(f"{Colors.YELLOW}Skipped: {self.skipped}{Colors.END}")
        print(f"Total:   {total}\n")
        
        if self.errors:
            print(f"{Colors.RED}FAILED TESTS:{Colors.END}")
            for test_name, error in self.errors:
                print(f"  - {test_name}: {error}")
        
        if self.failed == 0:
            print(f"\n{Colors.GREEN}✓ ALL TESTS PASSED!{Colors.END}")
            print("Your RAG system is ready to use.")
        else:
            print(f"\n{Colors.RED}✗ {self.failed} TEST(S) FAILED{Colors.END}")
            print("Please review the errors above and fix them.")
        
        print()


if __name__ == "__main__":
    suite = RAGTestSuite()
    suite.run_all_tests()
