from functools import lru_cache

from app.services.query_rewriter import QueryRewriter
from app.services.embedding_services import EmbeddingService
from app.services.retrieval_service import RetrievalService
from app.core.llm import llm
from app.vector_store.qdrant_collection import qdrant_client
from app.services.reranker import DocumentReranker
from app.services.generation_service import GenerationService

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
_reranker = None


def get_reranker():

    global _reranker

    if _reranker is None:
        _reranker = DocumentReranker()

    return _reranker


_generation_service = GenerationService()


def get_generation_service():
    return _generation_service