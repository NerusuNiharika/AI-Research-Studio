from langchain_qdrant import QdrantVectorStore
from qdrant_client import models

from config.settings import (
    COLLECTION_NAME,
    QDRANT_URL,
    QDRANT_API_KEY
)

from rag.embeddings import get_embeddings


_vector_store = None


def ensure_payload_indexes(client):
    """Index the fields used for filtering (safe to call repeatedly)."""

    for field in ("metadata.owner_id", "metadata.visibility"):
        client.create_payload_index(
            collection_name=COLLECTION_NAME,
            field_name=field,
            field_schema=models.PayloadSchemaType.KEYWORD,
        )


def get_vector_store():
    global _vector_store

    if _vector_store is None:
        store = QdrantVectorStore.from_existing_collection(
            embedding=get_embeddings(),
            url=QDRANT_URL,
            api_key=QDRANT_API_KEY,
            collection_name=COLLECTION_NAME,
        )

        ensure_payload_indexes(store.client)

        _vector_store = store

    return _vector_store


def access_filter(owner_id: str) -> models.Filter:
    """Match the user's own chunks OR chunks explicitly marked public."""

    if not owner_id:
        raise ValueError("owner_id is required for retrieval.")

    return models.Filter(
        should=[
            models.FieldCondition(
                key="metadata.owner_id",
                match=models.MatchValue(value=owner_id),
            ),
            models.FieldCondition(
                key="metadata.visibility",
                match=models.MatchValue(value="public"),
            ),
        ]
    )


def retrieve_context(query: str, owner_id: str) -> str:

    documents = get_vector_store().similarity_search(
        query,
        k=2,
        filter=access_filter(owner_id),
    )

    return "\n\n".join(document.page_content for document in documents)
