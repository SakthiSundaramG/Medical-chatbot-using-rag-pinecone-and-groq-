# FIX: HuggingFaceEmbeddings moved out of langchain_community → use langchain_huggingface
# langchain_community version throws DeprecationWarning and will be removed
from langchain_huggingface import HuggingFaceEmbeddings


def load_embedding_model():
    embeddings = HuggingFaceEmbeddings(
        model_name="BAAI/bge-small-en-v1.5",
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}  # BGE models need this for cosine similarity
    )
    return embeddings
