from qdrant_client import QdrantClient, models

from app.core.config import settings

COLLECTION_NAME = "company_documents"

qdrant_client = QdrantClient(
    url=settings.QDRANT_URL
)


def initialize_collection():

    if qdrant_client.collection_exists(COLLECTION_NAME):
        return

    qdrant_client.create_collection(
        collection_name=COLLECTION_NAME,

        vectors_config=models.VectorParams(
            size=1024,
            distance=models.Distance.COSINE
        )
    )