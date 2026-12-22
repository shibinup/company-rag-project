from fastapi import APIRouter,Depends, HTTPException
from app.schemas.retrievalSchema import RetrievalRequest
import asyncio
import logging
from app.services.query_rewriter import QueryRewriter
from app.core.dependencies import (
    get_query_rewriter,
    get_embedding_service,
    get_retrieval_service
)
from app.services.embedding_services import EmbeddingService
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/retrieve")
async def retrieve( request: RetrievalRequest,
    query_rewriter: QueryRewriter = Depends(get_query_rewriter),
    embedding_service: EmbeddingService = Depends(get_embedding_service),
    retrieval_service: RetrievalService = Depends(get_retrieval_service)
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
    try:
        results = await asyncio.to_thread(
        retrieval_service.retrieve,
        query_vector=query_vector,
        top_k=request.top_k
)

        print(results[0:3])

    except Exception:
        logger.exception("Qdrant retrieval failed")
        raise HTTPException(
            status_code=500,
            detail="Document retrieval failed"
        )
