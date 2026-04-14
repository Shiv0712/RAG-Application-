import streamlit as st
import faiss
import pickle
import numpy as np
import sys
import os

# Add project root to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sentence_transformers import SentenceTransformer
from transformers import pipeline

from config.settings import (
    FAISS_INDEX,
    CHUNKS_PKL,
    EMBEDDING_MODEL,
    LLM_MODEL
)


@st.cache_resource
def load_resources():

    index = faiss.read_index(FAISS_INDEX)

    with open(CHUNKS_PKL, "rb") as f:
        chunks = pickle.load(f)

    embedder = SentenceTransformer(EMBEDDING_MODEL)

    llm = pipeline(
        "text2text-generation",
        model=LLM_MODEL,
        max_new_tokens=300
    )

    return index, chunks, embedder, llm


index, chunks, embedder, llm = load_resources()


def retrieve(query, k=4):

    q_emb = embedder.encode([query])

    D, I = index.search(q_emb, k)

    results = [chunks[i] for i in I[0]]

    return results, float(D[0][0])


def generate_answer(query):

    docs, score = retrieve(query)

    # Confidence check
    if score > 1.2:
        return "This information is not available on official website."

    context = "\n".join(docs)

    prompt = f"""
You are a BVCOE admission assistant.

Rules:
- Answer only from context
- Do not guess
- If answer not found, say:
  "This information is not available on official website."

Context:
{context}

Question:
{query}

Answer:
"""

    result = llm(prompt)[0]["generated_text"]

    return result


# ---------------- UI ----------------

st.set_page_config(page_title="BVCOE Assistant", layout="centered")

st.title("🎓 BVCOE Admission Assistant")

st.write("Ask questions only about college admissions.")

query = st.text_input("Enter your question:")

if query:

    with st.spinner("Thinking..."):
        answer = generate_answer(query)

    st.markdown("### ✅ Answer")
    st.write(answer)
