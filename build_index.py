import sys
import os

# FIX: Ensure project root is in path when running as a script
ROOT_DIR = os.path.abspath(os.path.dirname(__file__))
if ROOT_DIR not in sys.path:
    sys.path.insert(0, ROOT_DIR)

from app.ingestion.load_data import load_medquad_data
from app.ingestion.preprocess import preprocess_data
from app.ingestion.chunking import chunk_documents
from app.ingestion.pinecone_index import create_pinecone_index

# FIX: Path is relative to project root (where you run the script from)
DATA_PATH = "data/raw/medquad.csv"
REBUILD_INDEX = False


def main():
    print("STEP 1: Loading dataset...")
    data = load_medquad_data(DATA_PATH)

    print("STEP 2: Preprocessing...")
    documents = preprocess_data(data)
    print(f"Total documents: {len(documents)}")

    print("STEP 3: Chunking...")
    chunks = chunk_documents(documents)
    print(f"Total chunks: {len(chunks)}")

    if len(chunks) == 0:
        print("No data to index. Exiting.")
        return

    if REBUILD_INDEX:
        print("STEP 4: Uploading to Pinecone...")
        create_pinecone_index(chunks)
        print("✅ Indexing completed!")
    else:
        print("Indexing skipped (REBUILD_INDEX=False)")

    print("DONE ✅")


if __name__ == "__main__":
    main()
