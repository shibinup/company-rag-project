import asyncio
import logging
from pathlib import Path
from sqlalchemy.orm import Session

from app.schemas.documentSchema import DocumentRecord
from app.services.parser import LayoutParser
from app.core.config import settings
from app.services.embedding_services import embedding_service
from app.vector_store.qdrant_collection import initialize_collection
from app.vector_store.qdrant_repo import store_embeddings

logger = logging.getLogger(__name__)

# Initialize once at module level so Docling models stay loaded in memory
parser = LayoutParser()


async def process_document(payload: dict, db: Session):
    doc_record = None
    try:
        doc_id = payload["document_id"]
        file_key = payload["file_key"]
        file_path = Path(file_key)

        if not file_path.exists():
            raise FileNotFoundError(f"File not found on disk: {file_path}")

        doc_record = db.query(DocumentRecord).filter(DocumentRecord.id == doc_id).first()
        if not doc_record:
            logger.warning(f"Document ID {doc_id} not found in database. Skipping.")
            return

        # 1. Mark as PROCESSING
        doc_record.status = "PROCESSING"
        db.commit()

        # 2. Offload blocking Docling parsing to a background thread
        nodes = await asyncio.to_thread(parser.parse_and_chunk, str(file_path))

        texts =[]
        # 3. Attach department permissions & metadata
        for node in nodes:
            node.metadata["document_id"] = str(doc_record.id)
            node.metadata["allowed_departments"] = doc_record.allowed_departments
            texts.append(node.get_content())
        for i in range(2):
            print(nodes[i])
            print("\n \n \n")
        embeddings = await asyncio.to_thread(
            embedding_service.embed_documents,
            texts
        )
        
    

        await asyncio.to_thread(initialize_collection)

    # Store vectors
        await asyncio.to_thread(
        store_embeddings,
        nodes,
        embeddings,
        str(doc_record.id)
        )
    

        # 5. Mark as COMPLETED
        doc_record.status = "COMPLETED"
        db.commit()
        logger.info(f"Successfully processed document {doc_id} ({len(nodes)} nodes).")

    except Exception as e:
        logger.error(f"Error processing document: {e}", exc_info=True)
        if doc_record:
            doc_record.status = "FAILED"
            db.commit()
        raise  # Re-raise if your RabbitMQ consumer needs to nack/requeue the message
