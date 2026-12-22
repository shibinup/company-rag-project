
from qdrant_client import QdrantClient


class RetrievalService:

    def __init__(
        self,
        qdrant_client: QdrantClient,
        collection_name: str
    ):
        self.client = qdrant_client
        self.collection_name = collection_name

    def retrieve(
        self,
        query_vector: list[float],
        top_k: int = 5,
        query_filter=None
    ):

        response = self.client.query_points(
            collection_name=self.collection_name,
            query=query_vector,
            limit=top_k,
            query_filter=query_filter,
            with_payload=True
        )

        results = []

        for point in response.points:

            results.append({
                "id": str(point.id),
                "score": point.score,
                "text": point.payload.get("text", ""),
                "metadata": point.payload
            })

        return results
