from jd_resume_rag.services.chunker import chunk_text
from jd_resume_rag.storage.vector_store import InMemoryVectorStore


def test_vector_store_returns_relevant_chunk():
    text = "FastAPI builds APIs. RAG retrieves evidence from documents. SQL stores analysis history."
    chunks = chunk_text(text, chunk_size=45, overlap=5)

    store = InMemoryVectorStore()
    store.add(document_id=1, source_label="notes.txt", chunks=chunks)
    hits = store.search("How does RAG retrieve evidence?", limit=1)

    assert len(hits) == 1
    assert "RAG retrieves evidence" in hits[0].text
    assert hits[0].source_label == "notes.txt"
