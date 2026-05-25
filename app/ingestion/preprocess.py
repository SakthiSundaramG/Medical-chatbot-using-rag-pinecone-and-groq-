from langchain_core.documents import Document


def preprocess_data(df):
    documents = []

    for _, row in df.iterrows():
        question = str(row["question"]).strip()
        answer = str(row["answer"]).strip()

        text = f"Question: {question}\nAnswer: {answer}"

        doc = Document(
            page_content=text,
            metadata={
                "source": "MedQuAD",
                # FIX: original didn't store question in metadata,
                # but streamlit_app.py reads doc.metadata["question"] → KeyError
                "question": question
            }
        )
        documents.append(doc)

    return documents
