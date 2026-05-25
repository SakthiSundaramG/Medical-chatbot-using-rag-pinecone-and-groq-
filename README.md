# MediChat — AI Medical Assistant

A conversational RAG-based medical chatbot built with Streamlit, LangChain, Groq and Pinecone.
Dr. Medi talks like a warm, caring doctor — asking follow-up questions before giving detailed
answers pulled from the MedQuAD medical database.

---

## Demo

> "i have fever"
> → Dr. Medi asks a follow-up question
> → Collects symptoms conversationally
> → Retrieves from MedQuAD database
> → Gives a warm, structured answer

---

## Features

- Conversational symptom collection — asks follow-up questions like a real doctor
- RAG powered answers — retrieves from MedQuAD (47,000+ medical Q&A pairs)
- Smart stage detection — knows when to ask questions vs when to answer
- Direct medical questions — "what is diabetes?" gets an immediate detailed answer
- Deeper explanations — "explain more" goes deeper into the same topic
- Chat history — all conversations saved to SQLite database
- Feedback system — thumbs up / thumbs down on every response
- Clean UI — warm medical themed Streamlit interface

---

## Tech Stack

| Layer | Technology |
|---|---|
| Frontend | Streamlit |
| LLM | Groq (llama-3.3-70b-versatile) |
| RAG Framework | LangChain |
| Vector Database | Pinecone (Serverless) |
| Embeddings | BAAI/bge-small-en-v1.5 (HuggingFace) |
| Dataset | MedQuAD (Medical Q&A Dataset) |
| Chat Storage | SQLite |

---

## Project Structure

```
MediChat/
│
├── app/
│   ├── ingestion/
│   │   ├── load_data.py          # Load MedQuAD CSV
│   │   ├── preprocess.py         # Convert to LangChain Documents
│   │   ├── chunking.py           # Split documents into chunks
│   │   └── pinecone_index.py     # Upload chunks to Pinecone
│   │
│   ├── embeddings/
│   │   └── embedder.py           # HuggingFace embedding model
│   │
│   └── rag/
│       ├── chain.py              # Main RAG chain with stage detection
│       ├── retriever.py          # Pinecone retriever
│       ├── llm.py                # Groq LLM setup
│       └── prompt.py             # Dr. Medi system prompt
│
├── data/
│   └── raw/
│       └── medquad.csv           # MedQuAD dataset
│
├── .streamlit/
│   └── config.toml               # Streamlit theme config
│
├── streamlit_app.py              # Main Streamlit UI
├── build_index.py                # One-time Pinecone indexing script
├── .env                          # API keys (never commit this)
├── .gitignore
├── requirements.txt
└── README.md
```

---

## How It Works

```
User message
     ↓
Stage Detector (chain.py)
     ↓
CONV          ANSWER         DIRECT          DEEPER
  ↓              ↓              ↓               ↓
Empathy +    Rewrite query  Rewrite query   Rewrite query
follow-up    → Pinecone     → Pinecone      → Pinecone
question     → LLM answer   → LLM answer    → LLM deeper
                                              answer
```

### Stage Detection

| Stage | Trigger | Example |
|---|---|---|
| CONV | First symptom mention | "i have fever" |
| ANSWER | 2nd exchange with enough detail | "2 days with body pain" |
| DIRECT | Direct medical question | "what is diabetes?" |
| DEEPER | Asking for more detail | "explain more" |

---

## Setup

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/medichat.git
cd medichat
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate        # Mac/Linux
venv\Scripts\activate           # Windows
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Set up environment variables

Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key
PINECONE_API_KEY=your_pinecone_api_key
PINECONE_INDEX_NAME=medichat
PINECONE_ENVIRONMENT=us-east-1
```

Get your API keys from:
- Groq — https://console.groq.com
- Pinecone — https://app.pinecone.io

### 5. Add the dataset

Place `medquad.csv` inside `data/raw/`:
```
data/raw/medquad.csv
```

### 6. Build the Pinecone index

Open `build_index.py` and set:
```python
REBUILD_INDEX = True
```
Then run:
```bash
python build_index.py
```
This only needs to be done once. Set `REBUILD_INDEX = False` after first run.

### 7. Run the app
```bash
streamlit run streamlit_app.py
```

---

## Environment Variables

| Variable | Description |
|---|---|
| GROQ_API_KEY | Your Groq API key |
| PINECONE_API_KEY | Your Pinecone API key |
| PINECONE_INDEX_NAME | Name of your Pinecone index |
| PINECONE_ENVIRONMENT | Pinecone region e.g. us-east-1 |

---

## Requirements

Create a `requirements.txt` with:
```
streamlit
langchain
langchain-core
langchain-community
langchain-groq
langchain-pinecone
langchain-huggingface
langchain-text-splitters
pinecone-client
sentence-transformers
pandas
python-dotenv
```

---

## Disclaimer

MediChat provides general medical information only — not professional medical advice.
Always consult a qualified healthcare provider for diagnosis and treatment.
