from pinecone import Pinecone
from langchain_pinecone import PineconeVectorStore

from app.config import (
    PINECONE_API_KEY,
    PINECONE_INDEX_NAME
)
from app.embeddings.embedder import load_embedding_model


def load_retriever():
    pc = Pinecone(api_key=PINECONE_API_KEY)
    index = pc.Index(PINECONE_INDEX_NAME)

    embeddings = load_embedding_model()

    vectorstore = PineconeVectorStore(
        index=index,
        embedding=embeddings,
        text_key="text"
    )

    retriever = vectorstore.as_retriever(
    search_type="similarity",
    search_kwargs={"k": 5}
)
    return retriever
