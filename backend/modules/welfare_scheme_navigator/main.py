import os
from jsonreader import read_json
from chunker import chunk_json_data
from embedding import embed_chunks
from vector import store_in_pinecone

# Path to the JSON knowledge base (relative to this file's location)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
json_path = os.path.join(BASE_DIR, "files", "WelfareSchemeNavigator_RAG_v2.json")


def run():

    data = read_json(json_path)

    print(f"Loaded {len(data)} records")

    chunks = chunk_json_data(data)

    print(f"Created {len(chunks)} chunks")

    embeddings = embed_chunks(chunks)

    print("Embeddings generated")

    store_in_pinecone(
        chunks=chunks,
        embeddings=embeddings,
        namespace=""
    )

    print("Stored in Pinecone")


if __name__ == "__main__":
    run()
