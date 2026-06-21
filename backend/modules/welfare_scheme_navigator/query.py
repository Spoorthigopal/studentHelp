from openai import OpenAI
from pinecone import Pinecone
from google import genai
from dotenv import load_dotenv
import os

# Load environment variables
load_dotenv()

# -----------------------------
# API Keys
# -----------------------------
NVIDIA_API_KEY = os.getenv("NVIDIA_API_KEY")
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
PINECONE_INDEX_NAME = os.getenv("PINECONE_INDEX_NAME")
GEMINI_API_KEY = os.getenv("GEMINI")

# Check API keys
if not NVIDIA_API_KEY:
    raise ValueError("NVIDIA_API_KEY not found in .env")

if not PINECONE_API_KEY:
    raise ValueError("PINECONE_API_KEY not found in .env")

if not GEMINI_API_KEY:
    raise ValueError("GEMINI API key not found in .env")

# -----------------------------
# Clients
# -----------------------------
embed_client = OpenAI(
    api_key=NVIDIA_API_KEY,
    base_url="https://integrate.api.nvidia.com/v1"
)

pinecone_client = Pinecone(api_key=PINECONE_API_KEY)
index = pinecone_client.Index(PINECONE_INDEX_NAME)

g_client = genai.Client(api_key=GEMINI_API_KEY)

# -----------------------------
# Configuration
# -----------------------------
EMBED_MODEL = "nvidia/nv-embedqa-e5-v5"
CHAT_MODEL = "gemini-2.5-flash"
TOP_K = 5


# -----------------------------
# Generate Embeddings
# -----------------------------
def embed_query(text: str):
    response = embed_client.embeddings.create(
        input=text,
        model=EMBED_MODEL,
        extra_body={
            "input_type": "query",
            "truncate": "END"
        }
    )

    return response.data[0].embedding


# -----------------------------
# Search Pinecone
# -----------------------------
def search_pinecone(query_embedding, top_k=TOP_K):

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True,
        namespace=""
    )

    contexts = []

    for match in results["matches"]:
        if "metadata" in match and "text" in match["metadata"]:
            contexts.append(match["metadata"]["text"])

    return contexts


# -----------------------------
# Ask RAG
# -----------------------------
def ask(question: str):

    query_embedding = embed_query(question)

    contexts = search_pinecone(query_embedding)

    context_block = "\n\n-----------------\n\n".join(contexts)

    prompt = f"""
You are a helpful assistant that answers questions about student welfare schemes in India.

Rules:
- Use ONLY the context below.
- If the answer is not present in the context, reply:
"I don't have information about that."
- Do not make up information.
- Be concise and accurate.

Context:
{context_block}

Question:
{question}
"""

    response = g_client.models.generate_content(
        model=CHAT_MODEL,
        contents=prompt
    )

    return response.text


# -----------------------------
# CLI Chat
# -----------------------------
if __name__ == "__main__":

    print("====================================")
    print(" RAG Query Test")
    print("Type 'exit' to quit")
    print("====================================\n")

    while True:

        question = input("You: ")

        if question.lower() in ["exit", "quit"]:
            break

        try:
            answer = ask(question)
            print("\nBot:", answer, "\n")

        except Exception as e:
            print("\nError:", e, "\n")