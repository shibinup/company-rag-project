from FlagEmbedding import FlagReranker
from app.core.config import settings

class DocumentReranker:

    def __init__(self):
        self.reranker = FlagReranker(
            settings.RERANKING_MODEL,
            use_fp16=True
        )

    def rerank(
        self,
        query: str,
        documents: list,
        top_n: int = 3
    ):
        if not documents:
            return []
        pairs = [
            [query, doc["text"]]
            for doc in documents
        ]

        scores = self.reranker.compute_score(
            pairs,
            normalize=True
        )

        if isinstance(scores, float):
            scores = [scores]

        ranked_documents = []

        for doc, score in zip(documents, scores):

            ranked_documents.append({
                **doc,
                "rerank_score": float(score)
            })

        ranked_documents.sort(
            key=lambda x: x["rerank_score"],
            reverse=True
        )

        return ranked_documents[:top_n]