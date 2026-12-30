import os

from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter

from config.settings import (
    COLLECTION_NAME,
    CHUNK_SIZE,
    CHUNK_OVERLAP,
)

from rag.embeddings import get_embeddings
from rag.retriever import get_vector_store


def upload_pdf_to_qdrant(pdf_path: str, owner_id: str, original_name: str):

    # -----------------------------
    # Load PDF
    # -----------------------------

    loader = PyPDFLoader(pdf_path)

    documents = loader.load()

    # -----------------------------
    # Split into Chunks
    # -----------------------------

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
    )

    chunks = splitter.split_documents(documents)

    # -----------------------------
    # Tag every chunk with its owner
    # -----------------------------

    for chunk in chunks:
        chunk.metadata["owner_id"] = owner_id
        chunk.metadata["source"] = original_name

    # -----------------------------
    # Add Uploaded PDF Chunks
    # -----------------------------

    get_vector_store().add_documents(chunks)

    print(f"Successfully added {len(chunks)} chunks to '{COLLECTION_NAME}'")
