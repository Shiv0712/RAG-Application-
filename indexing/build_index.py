import faiss
import pickle
import numpy as np
import os
import sys

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentence_transformers import SentenceTransformer

from config.settings import (
    CHUNKS_PATH,
    CHUNKS_PKL,
    FAISS_INDEX,
    EMBEDDING_MODEL
)


def load_chunks():

    chunks = []
    temp = ""

    with open(CHUNKS_PATH, encoding="utf-8") as f:

        for line in f:

            if line.strip() == "---":
                chunks.append(temp.strip())
                temp = ""
            else:
                temp += line

    return chunks


def build_index():

    print("📐 Building FAISS index...")

    chunks = load_chunks()

    model = SentenceTransformer(EMBEDDING_MODEL)

    embeddings = model.encode(chunks, show_progress_bar=True)

    dim = embeddings.shape[1]

    index = faiss.IndexFlatL2(dim)
    index.add(np.array(embeddings))

    os.makedirs(os.path.dirname(FAISS_INDEX), exist_ok=True)
    os.makedirs(os.path.dirname(CHUNKS_PKL), exist_ok=True)

    faiss.write_index(index, FAISS_INDEX)

    with open(CHUNKS_PKL, "wb") as f:
        pickle.dump(chunks, f)

    print("✅ Index created successfully")
 

if __name__ == "__main__":
    build_index()
