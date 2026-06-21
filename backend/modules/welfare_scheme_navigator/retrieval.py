"""
RAG Retrieval Module
Handles querying the Pinecone vector database and generating responses
"""

from typing import List, Dict, Tuple
from openai import OpenAI
from pinecone import Pinecone
from dotenv import load_dotenv
import os

load_dotenv()

# Initialize clients
_nvidia_key = os.getenv("NVIDIA_API_KEY")
_openai_key = os.getenv("OPENAI_API_KEY")

if _nvidia_key:
    embedding_client = OpenAI(
        api_key=_nvidia_key,
        base_url="https://integrate.api.nvidia.com/v1"
    )
    EMBEDDING_MODEL = "nvidia/nv-embedqa-e5-v5"
else:
    embedding_client = OpenAI(api_key=_openai_key)
    EMBEDDING_MODEL = "text-embedding-3-small"

# Initialize Pinecone
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))
index = pc.Index(os.getenv("PINECONE_INDEX_NAME"))

# LLM client (for response generation)
llm_client = OpenAI(api_key=_openai_key)


def embed_query(query: str) -> List[float]:
    """Generate embedding for a query"""
    response = embedding_client.embeddings.create(
        input=query,
        model=EMBEDDING_MODEL
    )
    return response.data[0].embedding


def retrieve_context(
    query: str,
    top_k: int = 5,
    namespace: str = ""
) -> Tuple[List[Dict], List[float]]:
    """
    Retrieve relevant documents from Pinecone
    
    Args:
        query: User query string
        top_k: Number of results to return
        namespace: Pinecone namespace (default: "")
    
    Returns:
        Tuple of (retrieved_documents, similarity_scores)
    """
    
    print(f"\n[RETRIEVAL] Query: {query}")
    
    # Generate query embedding
    query_embedding = embed_query(query)
    print(f"[RETRIEVAL] Query embedding dimension: {len(query_embedding)}")
    
    # Search in Pinecone
    print(f"[RETRIEVAL] Searching Pinecone index: {os.getenv('PINECONE_INDEX_NAME')}")
    print(f"[RETRIEVAL] Namespace: '{namespace}'")
    
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        namespace=namespace
    )
    
    print(f"[RETRIEVAL] Retrieved {len(results['matches'])} documents")
    
    retrieved_docs = []
    similarity_scores = []
    
    for i, match in enumerate(results['matches']):
        doc = {
            "id": match['id'],
            "text": match['metadata'].get('text', ''),
            "score": match['score'],
            "chunk_index": match['metadata'].get('chunk_index')
        }
        retrieved_docs.append(doc)
        similarity_scores.append(match['score'])
        print(f"  [{i+1}] ID: {match['id']}, Score: {match['score']:.4f}")
    
    return retrieved_docs, similarity_scores


def generate_response(
    query: str,
    context: List[Dict],
    model: str = "gpt-3.5-turbo"
) -> str:
    """
    Generate LLM response using retrieved context
    
    Args:
        query: User query
        context: Retrieved context documents
        model: LLM model to use
    
    Returns:
        Generated response
    """
    
    # Build context string
    context_text = "\n\n".join([
        f"[Document {i+1}]\n{doc['text']}"
        for i, doc in enumerate(context)
    ])
    
    # Build prompt
    system_prompt = """You are a helpful assistant for answering questions about Indian welfare schemes and government programs.
Use the provided context to answer the user's question. If the context doesn't contain relevant information, say so clearly."""
    
    user_prompt = f"""Context:
{context_text}

Question: {query}

Please provide a helpful answer based on the context above."""
    
    print(f"\n[LLM] Generating response with model: {model}")
    print(f"[LLM] Context length: {len(context_text)} characters")
    
    response = llm_client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt}
        ],
        temperature=0.7,
        max_tokens=500
    )
    
    return response.choices[0].message.content


def query_rag(
    query: str,
    top_k: int = 5,
    namespace: str = "",
    generate_response_flag: bool = True
) -> Dict:
    """
    Full RAG query pipeline
    
    Args:
        query: User question
        top_k: Number of documents to retrieve
        namespace: Pinecone namespace
        generate_response_flag: Whether to generate LLM response
    
    Returns:
        Dictionary with query, retrieved documents, and response
    """
    
    print("\n" + "="*80)
    print(f"RAG QUERY: {query}")
    print("="*80)
    
    # Step 1: Retrieve context
    retrieved_docs, scores = retrieve_context(query, top_k, namespace)
    
    # Step 2: Generate response if flag is true
    response = None
    if generate_response_flag and retrieved_docs:
        response = generate_response(query, retrieved_docs)
    
    result = {
        "query": query,
        "retrieved_documents": retrieved_docs,
        "similarity_scores": scores,
        "num_results": len(retrieved_docs),
        "response": response
    }
    
    print(f"\n[RESULT] Retrieved {len(retrieved_docs)} documents")
    if response:
        print(f"[RESULT] Generated response ({len(response)} chars)")
    
    return result


if __name__ == "__main__":
    # Test the RAG system with a sample query
    test_queries = [
        "What are the eligibility criteria for Ayushman Bharat scheme?",
        "How can I apply for a scholarship?",
        "What welfare schemes are available for farmers?"
    ]
    
    for query in test_queries:
        try:
            result = query_rag(query)
            print(f"\n✓ Query successful: {query}")
            print(f"  Retrieved: {result['num_results']} documents")
        except Exception as e:
            print(f"\n✗ Query failed: {query}")
            print(f"  Error: {e}")
