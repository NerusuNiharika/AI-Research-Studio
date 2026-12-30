from typing_extensions import TypedDict


class ResearchState(TypedDict):

    # User Input
    topic: str

    # Identifies whose uploaded documents may be retrieved
    owner_id: str

    # Planner Output
    research_plan: list[str]

    # Research Results
    # No reducer: each research pass replaces the previous one
    research_results: list[str]

    # Reviewer
    reviewer_feedback: str

    approved: bool

    retry_count: int

    # Final Report
    report: str

    summary: str

    references: str

    # Parsed Report Sections
    sections: list
    hero: dict

    # Images
    images: dict

    # Generated Files
    report_path: str

    ppt_path: str
