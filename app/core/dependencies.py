from functools import lru_cache

from app.services.query_rewriter import QueryRewriter
from app.services.embedding_services import EmbeddingService
from app.services.retrieval_service import RetrievalService

# Import your already initialized LLM and Qdrant client
from app.core.llm import llm
from app.vector_store.qdrant_collection import qdrant_client


@lru_cache
def get_query_rewriter():
    return QueryRewriter(llm)


@lru_cache
def get_embedding_service():
    return EmbeddingService()


def get_retrieval_service():
    return RetrievalService(
       qdrant_client=qdrant_client,
       collection_name="company_documents"
    )