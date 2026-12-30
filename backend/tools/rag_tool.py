from langchain_core.tools import tool

from rag.retriever import retrieve_context


@tool
def rag_tool(query: str, owner_id: str) -> str:
    """
    Retrieve relevant information from the user's documents in the vector database.
    """

    return retrieve_context(query, owner_id)
