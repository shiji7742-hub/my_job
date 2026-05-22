from jd_resume_rag.repositories.analysis import AnalysisRepository
from jd_resume_rag.repositories.chat import ChatRepository
from jd_resume_rag.repositories.documents import DocumentRepository
from jd_resume_rag.services.chunker import chunk_text
from jd_resume_rag.services.llm import LLMClient
from jd_resume_rag.storage.vector_store import InMemoryVectorStore


class ChatService:
    def __init__(
        self,
        documents: DocumentRepository,
        analyses: AnalysisRepository,
        chats: ChatRepository,
        store: InMemoryVectorStore,
        llm: LLMClient,
    ) -> None:
        self.documents = documents
        self.analyses = analyses
        self.chats = chats
        self.store = store
        self.llm = llm

    def answer(self, *, analysis_id: int, question: str) -> dict:
        analysis = self.analyses.get(analysis_id)

        for document_id in analysis.reference_document_ids:
            document = self.documents.get(document_id)
            self.store.add(
                document_id=document.id,
                source_label=document.filename,
                chunks=chunk_text(document.clean_text, chunk_size=160, overlap=20),
            )

        hits = self.store.search(question, limit=2)
        if not hits:
            answer = "Current evidence is insufficient to answer confidently."
            citations: list[dict] = []
            mode = "fallback"
        else:
            citations = [{"source": hit.source_label, "snippet": hit.text[:160]} for hit in hits]
            prompt = (
                "Answer the user's question using only the evidence below. "
                "If the evidence is insufficient, say so. Return strict JSON only.\n\n"
                f"Question: {question}\n\n"
                f"Evidence: {citations}"
            )
            payload, mode = self.llm.complete_json(task_name="followup_answer", prompt=prompt)
            answer = payload["answer"]

        self.chats.create(analysis_id=analysis_id, question=question, answer=answer, citations=citations)
        return {"answer": answer, "citations": citations, "mode": mode}
