import pandas as pd
import os


def load_medquad_data(file_path):
    # FIX: Added existence check — original gave confusing error if path was wrong
    if not os.path.exists(file_path):
        raise FileNotFoundError(
            f"Dataset not found at: {file_path}\n"
            f"Make sure medquad.csv is placed in data/raw/"
        )

    df = pd.read_csv(file_path)

    # FIX: Validate required columns exist
    required_cols = {"question", "answer"}
    missing = required_cols - set(df.columns)
    if missing:
        raise ValueError(f"CSV is missing required columns: {missing}")

    # Drop rows where question or answer is empty
    df = df.dropna(subset=["question", "answer"])
    df = df[df["question"].str.strip() != ""]
    df = df[df["answer"].str.strip() != ""]

    print(f"Loaded {len(df)} valid Q&A rows from dataset.")
    return df
