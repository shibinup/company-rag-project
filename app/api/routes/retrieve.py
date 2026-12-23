from fastapi import APIRouter,Depends, HTTPException
from app.schemas.retrievalSchema import RetrievalRequest
import asyncio
import logging
from app.services.query_rewriter import QueryRewriter
from app.core.dependencies import (
    get_query_rewriter,
    get_embedding_service,
    get_retrieval_service,
    get_reranker,
    get_generation_service
     
)
from app.services.embedding_services import EmbeddingService
from starlette.concurrency import run_in_threadpool
from app.core.dependencies import get_reranker
from app.services.reranker import DocumentReranker
from app.services.generation_service import GenerationService
from app.services.context_builder import build_context
logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/retrieve")
async def retrieve( request: RetrievalRequest,
    query_rewriter: QueryRewriter = Depends(get_query_rewriter),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    retrieval_service: RetrievalService = Depends(get_retrieval_service),
    reranker: DocumentReranker = Depends( get_reranker),
    generation_service: GenerationService = Depends(get_generation_service)
    ):  
    try:
        print("api started to receive original query")
        original_query = request.question
        rewritten_query = await asyncio.wait_for(
            query_rewriter.rewrite(
                question=original_query,
                chat_history=request.chat_history
        ),
            timeout=25
        )
    except Exception:
        logger.exception("Query rewriting failed")
        rewritten_query = original_query
        
        # embedding 
    try:

        print("embeddding query started ")
        query_vector = await run_in_threadpool(
            embedding_service.embed_query,
            rewritten_query
        )


        print("rewrited query is ",rewritten_query)

    except Exception:
        logger.exception("Query embedding failed")
        raise HTTPException(
            status_code=500,
            detail="Failed to generate query embedding"
        )
    print("retrival chunks started ")
    department = request.department
    try:
        results = await asyncio.to_thread(
        retrieval_service.retrieve,
        query_vector=query_vector,
        top_k=request.top_k,
        department=department
    )
        print(results[0:3])

    except Exception:
        logger.exception("Qdrant retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Document retrieval failed"
        )
    logger.info("Reranking started")
    print("\n\nreranking started\n\n")
    try:
        ranked_results = await run_in_threadpool(
        reranker.rerank,
        rewritten_query,
        results,
        top_n=3
        )

        logger.info(
            "Reranking completed. Selected %d documents",
            len(ranked_results)
        )
        print("reranking finished")
        print("reranked result is",ranked_results)
    except Exception:

        logger.exception("Document reranking failed")

        raise HTTPException(
            status_code=500,
            detail="Document reranking failed"
        )
    try:
        print("context bulder startes")
        context = build_context(ranked_results)
    except Exception:

        logger.exception("context builder failde")

        raise HTTPException(
            status_code=500,
            detail="context builder failed"
        )
    try:
        print("generation started")
        answer = await generation_service.generate(
        question=rewritten_query,
        context=context

        )
        print("answer is ",answer)


    except Exception:

        logger.exception("generation failed")

        raise HTTPException(
            status_code=500,
            detail="generation failed"
        )