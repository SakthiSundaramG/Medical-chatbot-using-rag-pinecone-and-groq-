from pinecone import Pinecone, ServerlessSpec
from langchain_pinecone import PineconeVectorStore
import time

from app.config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME,
    PINECONE_ENVIRONMENT
)
from app.embeddings.embedder import load_embedding_model


def create_pinecone_index(chunks):
    pc = Pinecone(api_key=PINECONE_API_KEY)

    embeddings = load_embedding_model()

    # Dynamically get dimension from the actual model
    dimension = len(embeddings.embed_query("test"))
    print(f"Embedding dimension: {dimension}")

    existing_indexes = [index.name for index in pc.list_indexes()]

    if PINECONE_INDEX_NAME not in existing_indexes:
        print(f"Creating new Pinecone index: {PINECONE_INDEX_NAME}")
        pc.create_index(
            name=PINECONE_INDEX_NAME,
            dimension=dimension,
            metric="cosine",
            spec=ServerlessSpec(
                cloud="aws",
                region=PINECONE_ENVIRONMENT  # e.g. "us-east-1"
            )
        )
        # FIX: Wait for index to be ready before upserting — original had no wait,
        # causing "index not ready" errors on first run
        print("Waiting for index to be ready...")
        time.sleep(10)
    else:
        print(f"Index '{PINECONE_INDEX_NAME}' already exists, upserting data.")

    # FIX: Upload in batches to avoid timeout on large datasets like MedQuAD
    batch_size = 100
    for i in range(0, len(chunks), batch_size):
        batch = chunks[i: i + batch_size]
        PineconeVectorStore.from_documents(
            documents=batch,
            embedding=embeddings,
            index_name=PINECONE_INDEX_NAME
        )
        print(f"Uploaded batch {i // batch_size + 1} / {len(chunks) // batch_size + 1}")

    print("Pinecone indexing completed.")
