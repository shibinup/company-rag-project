
from langchain_huggingface import HuggingFaceEmbeddings
from app.core.config import settings

class EmbeddingService:

    def __init__(self):
        self.model = HuggingFaceEmbeddings(
            model_name=settings.EMBEDDING_MODEL,
            model_kwargs={
                "device": "cpu",
                "trust_remote_code": True
            },
            encode_kwargs={
                "normalize_embeddings": True,
                "batch_size": 16
            },
            query_encode_kwargs={
                "prompt": ""
            }
        )

    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        print("embedding started")
        return self.model.embed_documents(texts)

    def embed_query(self, text: str) -> list[float]:
        return self.model.embed_query(text)


# One model instance per worker process
embedding_service = EmbeddingService()
