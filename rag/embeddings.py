from pathlib import Path
import json
import numpy as np
import faiss

from sentence_transformers import SentenceTransformer

# Project paths
PROJECT_ROOT = Path(__file__).resolve().parent.parent

MODEL_DIR = PROJECT_ROOT / "models"

INDEX_PATH = MODEL_DIR / "agriculture.index"
METADATA_PATH = MODEL_DIR / "agriculture_metadata.json"

# Multilingual embedding model supporting Telugu and English cross-lingual retrieval
MODEL_NAME = "intfloat/multilingual-e5-small"


def format_passage_for_embedding(text, model_name=MODEL_NAME):
    """Apply required E5 passage prefix when using an E5 embedding model."""
    if "e5" in model_name.lower():
        return f"passage: {text}"
    return text


def create_embeddings(chunks):
    """Convert text chunks into numerical embeddings."""

    if not chunks:
        print("No chunks available.")
        return None

    print(f"Loading embedding model ({MODEL_NAME})...")

    model = SentenceTransformer(MODEL_NAME)

    texts = [format_passage_for_embedding(chunk["text"]) for chunk in chunks]

    print(f"Generating embeddings for {len(texts)} chunks...")

    embeddings = model.encode(
        texts,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True,
        normalize_embeddings=True,
    )

    embeddings = np.asarray(embeddings, dtype=np.float32)

    print("Embedding generation completed.")

    return embeddings


def save_vector_store(chunks, embeddings):
    """Save embeddings in FAISS and metadata in JSON."""

    MODEL_DIR.mkdir(parents=True, exist_ok=True)

    dimension = embeddings.shape[1]

    # Inner product on normalized vectors gives cosine similarity
    index = faiss.IndexFlatIP(dimension)

    index.add(embeddings)

    faiss.write_index(index, str(INDEX_PATH))

    with open(METADATA_PATH, "w", encoding="utf-8") as file:
        json.dump(
            chunks,
            file,
            ensure_ascii=False,
            indent=2,
        )

    print("\nVector store saved successfully!")
    print("FAISS index:", INDEX_PATH)
    print("Metadata:", METADATA_PATH)
    print("Total vectors:", index.ntotal)


def build_vector_store(chunks):
    """Generate and save the complete vector store."""

    embeddings = create_embeddings(chunks)

    if embeddings is None:
        return

    save_vector_store(chunks, embeddings)


if __name__ == "__main__":
    try:
        from .document_loader import load_pdf_documents
        from .chunking import chunk_documents
    except ImportError:
        from document_loader import load_pdf_documents
        from chunking import chunk_documents

    print("Loading agricultural documents...")

    documents = load_pdf_documents()

    print("\nCreating text chunks...")

    chunks = chunk_documents(documents)

    print("\nGenerating vector database...")

    build_vector_store(chunks)

    print("\nAI Agronomist embedding process completed!")
