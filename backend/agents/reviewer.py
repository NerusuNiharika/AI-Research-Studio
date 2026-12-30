from langchain_core.messages import HumanMessage

from memory.state import ResearchState

from llm import llm


def reviewer_agent(state: ResearchState) -> dict:

    print("\n========== REVIEWER AGENT ==========")

    # Give every summary its own budget so none is cut off entirely
    research_text = "\n\n".join(
        f"Objective: {objective}\nSummary: {summary[:1500]}"
        for objective, summary in zip(
            state["research_plan"], state["research_results"]
        )
    )

    prompt = f"""
You are an expert research reviewer.

Review the following research summaries.

Research:
{research_text}

Instructions:
- If the research is satisfactory, start your response with:
APPROVED

- Otherwise provide at most 3 short bullet points explaining what is missing.

Keep the response under 100 words.
"""

    response = llm.invoke([HumanMessage(content=prompt)])

    feedback = response.content.strip()

    # Tolerate Markdown such as **APPROVED**
    approved = feedback.lstrip("*#_ ").upper().startswith("APPROVED")

    retry_count = state["retry_count"]

    if not approved:
        retry_count += 1
        print(f"Retry Count: {retry_count}")

    return {
        "reviewer_feedback": feedback,
        "approved": approved,
        "retry_count": retry_count,
    }
