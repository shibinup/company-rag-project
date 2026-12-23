
from qdrant_client import QdrantClient,models


class RetrievalService:

    def __init__(
        self,
        qdrant_client: QdrantClient,
        collection_name: str
    ):
        self.client = qdrant_client
        self.collection_name = collection_name
    def build_access_filter(self,department: str):
        return models.Filter(
            must=[
                models.FieldCondition(
                    key="allowed_departments",
                    match=models.MatchValue(value=department)
                )
            ]
        )
    def retrieve(
         self,
         query_vector: list[float],
         department: str,
         top_k: int = 5,
    ):
        access_filter = self.build_access_filter(department)

        response = self.client.query_points(
        collection_name=self.collection_name,
        query=query_vector,
        query_filter=access_filter,
        limit=top_k,
        with_payload=True,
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
