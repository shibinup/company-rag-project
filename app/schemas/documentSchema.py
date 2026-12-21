from sqlalchemy import Column, Integer, String, JSON
from sqlalchemy.orm import declarative_base

Base = declarative_base()

class DocumentRecord(Base):
    __tablename__ = "rag_documents"

    id = Column(Integer, primary_key=True, index=True)
    document_name = Column(String, nullable=False)
    file_key = Column(String, nullable=False)
    status = Column(String, default="PENDING")

    allowed_departments = Column(
        JSON,
        nullable=False,
        default=list
    )