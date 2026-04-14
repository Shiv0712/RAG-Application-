import os
import re
import sys

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config.settings import RAW_DATA_PATH, CHUNKS_PATH


def clean_text(text):

    text = re.sub(r"\n+", "\n", text)
    text = re.sub(r"\s+", " ", text)

    return text.strip()


class RecursiveCharacterTextSplitter:
    def __init__(self, chunk_size=400, chunk_overlap=50):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def split_text(self, text):
        chunks = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunk = text[start:end]
            chunks.append(chunk)
            start = end - self.chunk_overlap
            if start >= len(text):
                break
        return chunks


def prepare_data():

    print("🧹 Cleaning & chunking data...")

    with open(RAW_DATA_PATH, encoding="utf-8") as f:
        raw_text = f.read()

    cleaned_text = clean_text(raw_text)

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=400,
        chunk_overlap=50
    )

    chunks = splitter.split_text(cleaned_text)

    os.makedirs(os.path.dirname(CHUNKS_PATH), exist_ok=True)

    with open(CHUNKS_PATH, "w", encoding="utf-8") as f:
        for chunk in chunks:
            f.write(chunk + "\n---\n")

    print(f"✅ Created {len(chunks)} chunks")


if __name__ == "__main__":
    prepare_data()
