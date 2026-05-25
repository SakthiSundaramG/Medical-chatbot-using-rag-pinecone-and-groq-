from langchain_groq import ChatGroq
from app.config import GROQ_API_KEY


def load_llm():
    # FIX: "llama-3.1-70b-versatile" was deprecated/removed on Groq API
    # Use the current supported model name
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        api_key=GROQ_API_KEY,
        temperature=0.3
    )
    return llm
