from langchain_core.messages import HumanMessage

from memory.state import ResearchState

from llm import llm
from tools.web_search import web_search_tool
from tools.rag_tool import rag_tool


def research_agent(state: ResearchState) -> dict:

    print("\n========== RESEARCH AGENT ==========")

    # Present only when the reviewer rejected the previous pass
    feedback = ""
    previous = []

    if state["retry_count"] > 0:
        feedback = state["reviewer_feedback"]
        previous = state["research_results"]

    results = []

    for i, objective in enumerate(state["research_plan"]):

        print(f"\n========== OBJECTIVE {i + 1} ==========")
        print(objective)

        # Steer the search toward the missing points (queries must stay short)
        query = objective

        if feedback:
            query = f"{objective} {feedback}"[:380]

        web_results = web_search_tool.invoke({"query": query})

        rag_context = rag_tool.invoke(
            {
                "query": query,
                "owner_id": state["owner_id"],
            }
        )

        revision = ""

        if feedback and i < len(previous):
            revision = f"""
Previous Summary:
{previous[i]}

Reviewer Feedback (on the research as a whole):
{feedback}

Improve the previous summary. Address the feedback points that relate to
this objective, using only the sources below and the previous summary.
"""

        prompt = f"""
You are an expert research assistant.

Research Objective:
{objective}
{revision}
Web Search Results:
{web_results}

RAG Context:
{rag_context}

Instructions:
- If RAG Context contains relevant information, use it as the PRIMARY source.
- Use Web Search Results only to supplement missing or recent information.
- Merge both sources into a single coherent summary.
- Do not repeat duplicate information.
- Do not contradict the uploaded PDF unless the web source clearly provides newer facts.
- Write a concise research summary of approximately 120-150 words.
- Focus only on the most important facts.
- End with one short concluding sentence.
"""

        response = llm.invoke([HumanMessage(content=prompt)])

        results.append(response.content)

    print("\n========== RESEARCH COMPLETED ==========")

    return {"research_results": results}
