
import logging
from config.ai_clients import AIClients
import json
from datetime import datetime

logger = logging.getLogger(__name__)

class RAGService:
    def __init__(self):
        self.pinecone = AIClients.get_pinecone()
        self.openai = AIClients.get_openai()
    
    def retrieve_documents(self, query, top_k=5, namespace="default"):
        """Retrieve top-k documents from Pinecone"""
        try:
            # Generate query embedding
            embedding = self.openai.embeddings.create(
                input=query,
                model="text-embedding-3-small"
            ).data[0].embedding
            
            # Query Pinecone
            results = self.pinecone.query(
                vector=embedding,
                top_k=top_k,
                include_metadata=True,
                namespace=namespace
            )
            
            documents = []
            for match in results['matches']:
                documents.append({
                    'id': match['id'],
                    'score': match['score'],
                    'text': match['metadata'].get('text', ''),
                    'metadata': match['metadata']
                })
            
            logger.info(f"Retrieved {len(documents)} documents for query: {query[:50]}")
            return documents
        except Exception as e:
            logger.error(f"Error retrieving documents: {e}")
            raise
    
    def generate_response(self, query, context, model="gpt-3.5-turbo"):
        """Generate LLM response from context"""
        try:
            prompt = f"""Answer the question based ONLY on the context provided.
            
Question: {query}

Context:
{context}

If the context doesn't contain the answer, say "I don't have information about this."
"""
            
            response = self.openai.chat.completions.create(
                model=model,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant for students."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.7,
                max_tokens=500
            )
            
            return response.choices[0].message.content
        except Exception as e:
            logger.error(f"Error generating response: {e}")
            raise
    
    def rag_query(self, query, namespace="default", top_k=5):
        """Full RAG pipeline"""
        try:
            # Retrieve documents
            documents = self.retrieve_documents(query, top_k, namespace)
            
            # Format context
            context = "\n\n".join([f"[Source {i+1}]\n{doc['text']}" 
                                  for i, doc in enumerate(documents)])
            
            # Generate response
            response = self.generate_response(query, context)
            
            return {
                'query': query,
                'response': response,
                'documents': documents,
                'timestamp': datetime.utcnow().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in RAG query: {e}")
            raise
