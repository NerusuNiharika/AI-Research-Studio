from langchain_community.embeddings.fastembed import FastEmbedEmbeddings

from config.settings import EMBEDDING_MODEL

_embeddings = None


def get_embeddings():
    global _embeddings

    if _embeddings is None:
        _embeddings = FastEmbedEmbeddings(model_name=EMBEDDING_MODEL)

    return _embeddings
