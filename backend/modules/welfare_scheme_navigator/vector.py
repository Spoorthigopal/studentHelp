from pinecone import Pinecone
from dotenv import load_dotenv
import os
import time
from typing import List

load_dotenv()


def store_in_pinecone(
    chunks: List[str],
    embeddings: List[List[float]],
    namespace: str = ""
):

    pinecone_client = Pinecone(
        api_key=os.getenv("PINECONE_API_KEY")
    )

    index = pinecone_client.Index(
        os.getenv("PINECONE_INDEX_NAME")
    )

    vectors_to_upsert = []

    for i, (chunk, embedding) in enumerate(
        zip(chunks, embeddings)
    ):
        vector = {
            "id": f"chunk-{i}",
            "values": embedding,
            "metadata": {
                "text": chunk,
                "chunk_index": i
            }
        }
        vectors_to_upsert.append(vector)

    batch_size = 10  # smaller batches to avoid timeout

    for i in range(0, len(vectors_to_upsert), batch_size):

        batch = vectors_to_upsert[i:i + batch_size]
        batch_num = (i // batch_size) + 1
        total_batches = (len(vectors_to_upsert) + batch_size - 1) // batch_size

        for attempt in range(3):  # retry up to 3 times
            try:
                index.upsert(
                    vectors=batch,
                    namespace=namespace
                )
                print(f"  Batch {batch_num}/{total_batches} uploaded ({len(batch)} vectors)")
                time.sleep(0.5)  # small delay between batches
                break
            except Exception as e:
                if attempt < 2:
                    print(f"  Batch {batch_num} failed (attempt {attempt+1}), retrying in 3s...")
                    time.sleep(3)
                else:
                    raise e

    print(f"Upserted {len(vectors_to_upsert)} vectors to Pinecone index '{os.getenv('PINECONE_INDEX_NAME')}'")