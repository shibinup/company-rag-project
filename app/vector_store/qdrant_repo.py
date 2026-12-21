from uuid import uuid5, NAMESPACE_URL

from qdrant_client import models

from app.vector_store.qdrant_collection import (
    qdrant_client,
    COLLECTION_NAME
)


def store_embeddings(
    nodes: list,
    embeddings: list,
    document_id: str
):
    print("store qdrant store started ")
    if len(nodes) != len(embeddings):
        raise ValueError(
            "Number of nodes and embeddings must match"
        )

    points = []

    for index, (node, embedding) in enumerate(
        zip(nodes, embeddings)
    ):

        # Generate a stable UUID for each document chunk
        point_id = str(
            uuid5(
                NAMESPACE_URL,
                f"{document_id}:{index}"
            )
        )

        payload = {
            "text": node.get_content(),

            "document_id": document_id,

            "chunk_index": index,

            "allowed_departments": (
                node.metadata.get("allowed_departments") or []
            )
        }

        point = models.PointStruct(
            id=point_id,

            vector=embedding,

            payload=payload
        )

        points.append(point)

    if not points:
        return

    qdrant_client.upsert(
        collection_name=COLLECTION_NAME,

        points=points,

        wait=True
    )