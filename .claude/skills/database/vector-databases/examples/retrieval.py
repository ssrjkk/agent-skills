"""Exact local retrieval with synthetic vectors; no inference or network."""
from qdrant_client import QdrantClient, models


def main() -> None:
    client = QdrantClient(":memory:")
    try:
        client.create_collection("docs", vectors_config=models.VectorParams(
            size=2, distance=models.Distance.COSINE,
        ))
        client.upsert("docs", points=[
            models.PointStruct(id=1, vector=[1.0, 0.0], payload={"scope": "a"}),
            models.PointStruct(id=2, vector=[1.0, 0.01], payload={"scope": "b"}),
            models.PointStruct(id=3, vector=[0.0, 1.0], payload={"scope": "a"}),
        ])
        response = client.query_points("docs", query=[1.0, 0.0], limit=2,
            query_filter=models.Filter(must=[
                models.FieldCondition(key="scope", match=models.MatchValue(value="a")),
            ]),
        )
        ids = [point.id for point in response.points]
        if ids != [1, 3]:
            raise AssertionError(f"wrong filtered ranking: {ids}")
        print(ids)
    finally:
        client.close()


if __name__ == "__main__":
    main()
