import os
import shutil
import uuid
from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.session import get_db
from app.schemas.documentSchema import DocumentRecord
from app.services.queue import send_to_queue

router = APIRouter()


@router.post("/ingest")
async def upload_document(
    file: UploadFile = File(...),
    allowed_departments: list[str] = Form(...),  # Added Form parameter
    db: Session = Depends(get_db),
):
    # 1. Generate a unique filename to prevent overwriting
    file_ext = os.path.splitext(file.filename)[1]
    unique_filename = f"{uuid.uuid4()}{file_ext}"
    file_path = os.path.join(settings.DOCUMENT_UPLOAD_DIR, unique_filename)

    valid_departments = {"HR", "FINANCE", "IT", "SALES"}
    cleaned_departments = list(
        set(dept.strip().upper() for dept in allowed_departments)
    )

  
   
    # 2. Save file safely to the data/ folder
    try:
        with open(file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    print("\n\n\n shibuuuuuuu\n\n\n next to save metadata")

    # 3. Save metadata in PostgreSQL
    new_doc = DocumentRecord(
        document_name=file.filename,
        file_key=file_path,
        status="PENDING",  # Fixed: Added missing comma
        allowed_departments=cleaned_departments,
    )
    db.add(new_doc)
    db.commit()
    db.refresh(new_doc)

    # 4. Push task to RabbitMQ
    print("\n\n\n shibuuuuuuu\n\n\n next to add to queue")
    try:
        await send_to_queue({
            "document_id": new_doc.id,
            "file_key": new_doc.file_key,
            "document_name": new_doc.document_name,  # 
            "allowed_departments": cleaned_departments,  # 
        })
    except Exception as e:
        # Mark as failed in DB if RabbitMQ is down
        new_doc.status = "QUEUE_FAILED"
        db.commit()
        raise HTTPException(
            status_code=500,
            detail=f"Saved file, but RabbitMQ failed. Error message: {str(e)}",
        )

    return {
        "message": "Document uploaded and queued for RAG processing",
        "doc_id": new_doc.id,
        "status": new_doc.status,
        "allowed_departments": cleaned_departments,
    }
