from openai import OpenAI
from dotenv import load_dotenv
import os
from typing import List

load_dotenv()

_nvidia_key = os.getenv("NVIDIA_API_KEY")
_openai_key = os.getenv("OPENAI_API_KEY")

if _nvidia_key:
    client = OpenAI(
        api_key=_nvidia_key,
        base_url="https://integrate.api.nvidia.com/v1"
    )
    EMBEDDING_MODEL = "nvidia/nv-embedqa-e5-v5"
else:
    client = OpenAI(api_key=_openai_key)
    EMBEDDING_MODEL = "text-embedding-3-small"


def embed_chunks(chunks: List[str]) -> List[List[float]]:

    embeddings = []

    for chunk in chunks:

        if _nvidia_key:
            response = client.embeddings.create(
                input=chunk,
                model=EMBEDDING_MODEL,
                extra_body={"input_type": "passage", "truncate": "END"}
            )
        else:
            response = client.embeddings.create(
                input=chunk,
                model=EMBEDDING_MODEL
            )

        embeddings.append(
            response.data[0].embedding
        )

    return embeddings