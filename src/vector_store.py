"""
Vector store layer: indexes historical resolved breaks in ChromaDB
so new breaks can retrieve similar past cases (the RAG step).
"""

import chromadb
from chromadb.utils import embedding_functions

CHROMA_PATH = "./chroma_db"
COLLECTION_NAME = "resolved_breaks"

_client = None
_collection = None


def get_collection():
    global _client, _collection
    if _collection is None:
        _client = chromadb.PersistentClient(path=CHROMA_PATH)
        embed_fn = embedding_functions.DefaultEmbeddingFunction()
        _collection = _client.get_or_create_collection(
            name=COLLECTION_NAME,
            embedding_function=embed_fn,
        )
    return _collection


def index_dataset(df):
    """Embed and store every historical break's description + metadata."""
    collection = get_collection()

    # Chroma requires string/number/bool metadata values only
    metadatas = df[["break_category", "resolution_taken", "mismatch_field"]].to_dict("records")

    collection.add(
        documents=df["description"].tolist(),
        metadatas=metadatas,
        ids=df["break_id"].tolist(),
    )
    return collection.count()


def retrieve_similar(query_text, k=4):
    """Return the top-k most similar historically resolved breaks."""
    collection = get_collection()
    results = collection.query(query_texts=[query_text], n_results=k)
    return results


def reset_collection():
    """Wipe and recreate the collection (useful when re-indexing)."""
    global _client, _collection
    client = chromadb.PersistentClient(path=CHROMA_PATH)
    try:
        client.delete_collection(COLLECTION_NAME)
    except Exception:
        pass
    _collection = None
    return get_collection()


if __name__ == "__main__":
    import pandas as pd

    df = pd.read_csv("data/breaks_dataset.csv")
    reset_collection()
    count = index_dataset(df)
    print(f"Indexed {count} breaks into ChromaDB at {CHROMA_PATH}")

    # quick smoke test
    test_query = "Trade quantity does not match between two systems, looks like a manual typo."
    results = retrieve_similar(test_query, k=3)
    print("\nTest retrieval for a Data Entry Error-style query:")
    for doc, meta, dist in zip(results["documents"][0], results["metadatas"][0], results["distances"][0]):
        print(f"  [{meta['break_category']}] (dist={dist:.3f}) {doc}")
