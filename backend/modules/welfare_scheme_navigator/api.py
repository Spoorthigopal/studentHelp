"""
Flask API Backend for RAG Chatbot
Provides endpoints for document ingestion and querying
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import traceback
from dotenv import load_dotenv
from typing import Dict, List

# Import RAG modules
from jsonreader import read_json
from chunker import chunk_json_data
from embedding import embed_chunks
from vector import store_in_pinecone
from retrieval import query_rag, retrieve_context

load_dotenv()

app = Flask(__name__)
CORS(app)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
JSON_PATH = os.path.join(BASE_DIR, "files", "WelfareSchemeNavigator_RAG_v2.json")

# Global state
ingestion_status = {
    "status": "not_started",
    "documents_loaded": 0,
    "chunks_created": 0,
    "vectors_stored": 0,
    "error": None
}


@app.route("/health", methods=["GET"])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy",
        "service": "RAG Chatbot API",
        "version": "1.0"
    }), 200


@app.route("/ingest", methods=["POST"])
def ingest_documents():
    """
    Ingest documents from JSON file into vector database
    
    POST /ingest
    """
    global ingestion_status
    
    try:
        ingestion_status["status"] = "running"
        
        # Check if JSON file exists
        if not os.path.exists(JSON_PATH):
            raise FileNotFoundError(f"JSON file not found at {JSON_PATH}")
        
        print(f"\n[INGEST] Loading JSON from {JSON_PATH}")
        
        # Step 1: Load documents
        data = read_json(JSON_PATH)
        ingestion_status["documents_loaded"] = len(data)
        print(f"[INGEST] Loaded {len(data)} documents")
        
        # Step 2: Create chunks
        chunks = chunk_json_data(data)
        ingestion_status["chunks_created"] = len(chunks)
        print(f"[INGEST] Created {len(chunks)} chunks")
        
        # Step 3: Generate embeddings
        print(f"[INGEST] Generating embeddings...")
        embeddings = embed_chunks(chunks)
        print(f"[INGEST] Generated {len(embeddings)} embeddings")
        
        # Step 4: Store in Pinecone
        print(f"[INGEST] Storing vectors in Pinecone...")
        store_in_pinecone(
            chunks=chunks,
            embeddings=embeddings,
            namespace=""
        )
        ingestion_status["vectors_stored"] = len(chunks)
        
        ingestion_status["status"] = "completed"
        ingestion_status["error"] = None
        
        return jsonify({
            "status": "success",
            "documents_loaded": len(data),
            "chunks_created": len(chunks),
            "vectors_stored": len(chunks),
            "message": "Documents ingested successfully"
        }), 200
        
    except Exception as e:
        ingestion_status["status"] = "failed"
        ingestion_status["error"] = str(e)
        
        print(f"[INGEST] Error: {e}")
        traceback.print_exc()
        
        return jsonify({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route("/ingest/status", methods=["GET"])
def ingest_status():
    """Get ingestion status"""
    return jsonify(ingestion_status), 200


@app.route("/query", methods=["POST"])
def query_endpoint():
    """
    Query the RAG system
    
    POST /query
    {
        "query": "What are welfare schemes?",
        "top_k": 5,
        "namespace": "",
        "generate_response": true
    }
    """
    try:
        data = request.get_json()
        query_text = data.get("query")
        top_k = data.get("top_k", 5)
        namespace = data.get("namespace", "")
        generate_response_flag = data.get("generate_response", True)
        
        if not query_text:
            return jsonify({
                "status": "error",
                "error": "Query text is required"
            }), 400
        
        print(f"\n[QUERY] Processing: {query_text}")
        
        # Run RAG query
        result = query_rag(
            query=query_text,
            top_k=top_k,
            namespace=namespace,
            generate_response_flag=generate_response_flag
        )
        
        return jsonify({
            "status": "success",
            "data": {
                "query": result["query"],
                "num_results": result["num_results"],
                "retrieved_documents": [
                    {
                        "id": doc["id"],
                        "text": doc["text"],
                        "score": doc["score"]
                    }
                    for doc in result["retrieved_documents"]
                ],
                "response": result["response"]
            }
        }), 200
        
    except Exception as e:
        print(f"[QUERY] Error: {e}")
        traceback.print_exc()
        
        return jsonify({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route("/retrieve", methods=["POST"])
def retrieve_endpoint():
    """
    Retrieve documents without generating LLM response
    
    POST /retrieve
    {
        "query": "What welfare schemes exist?",
        "top_k": 5
    }
    """
    try:
        data = request.get_json()
        query_text = data.get("query")
        top_k = data.get("top_k", 5)
        namespace = data.get("namespace", "")
        
        if not query_text:
            return jsonify({
                "status": "error",
                "error": "Query text is required"
            }), 400
        
        # Only retrieve, don't generate response
        retrieved_docs, scores = retrieve_context(query_text, top_k, namespace)
        
        return jsonify({
            "status": "success",
            "data": {
                "query": query_text,
                "num_results": len(retrieved_docs),
                "documents": [
                    {
                        "id": doc["id"],
                        "text": doc["text"],
                        "score": doc["score"],
                        "chunk_index": doc["chunk_index"]
                    }
                    for doc in retrieved_docs
                ]
            }
        }), 200
        
    except Exception as e:
        print(f"[RETRIEVE] Error: {e}")
        traceback.print_exc()
        
        return jsonify({
            "status": "error",
            "error": str(e),
            "traceback": traceback.format_exc()
        }), 500


@app.route("/config", methods=["GET"])
def get_config():
    """Get system configuration (without sensitive keys)"""
    return jsonify({
        "embedding_model": "text-embedding-3-small",
        "vector_db": "pinecone",
        "index_name": os.getenv("PINECONE_INDEX_NAME"),
        "json_path": JSON_PATH,
        "json_exists": os.path.exists(JSON_PATH)
    }), 200


@app.route("/debug", methods=["GET"])
def debug_info():
    """Get debug information"""
    from pinecone import Pinecone
    
    try:
        pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
        index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))
        stats = index.describe_index_stats()
        
        debug_data = {
            "pinecone": {
                "connected": True,
                "index": os.getenv("PINECONE_INDEX_NAME"),
                "dimension": stats.get("dimension"),
                "total_vectors": stats.get("total_vector_count"),
                "namespaces": stats.get("namespaces", {})
            },
            "json_file": {
                "exists": os.path.exists(JSON_PATH),
                "path": JSON_PATH
            },
            "ingestion_status": ingestion_status
        }
        
        return jsonify({
            "status": "success",
            "debug": debug_data
        }), 200
    except Exception as e:
        return jsonify({
            "status": "error",
            "error": str(e)
        }), 500


if __name__ == "__main__":
    print("Starting RAG Chatbot API Server...")
    print(f"JSON Path: {JSON_PATH}")
    print(f"Index Name: {os.getenv('PINECONE_INDEX_NAME')}")
    
    app.run(debug=True, host="0.0.0.0", port=5000)
