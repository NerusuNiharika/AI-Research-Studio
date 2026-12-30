import os
from uuid import uuid4

from fastapi import (
    APIRouter,
    UploadFile,
    File,
    Form,
    Depends,
    HTTPException,
)

from sqlalchemy.orm import Session

from models.response import ResearchResponse
from models.research import Research
from models.user import User

from config.settings import UPLOAD_FOLDER

from database.database import SessionLocal

from auth.dependencies import get_current_user


MAX_PDF_BYTES = 10 * 1024 * 1024  # 10 MB

router = APIRouter()


# ----------------------------
# Database Dependency
# ----------------------------

def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()


def save_pdf(file: UploadFile) -> str:
    """Validate the upload and save it under a server-generated name."""

    if not (file.filename or "").lower().endswith(".pdf"):
        raise HTTPException(400, "Only PDF files are allowed.")

    data = file.file.read(MAX_PDF_BYTES + 1)

    if len(data) > MAX_PDF_BYTES:
        raise HTTPException(413, "PDF must be 10 MB or smaller.")

    if not data.startswith(b"%PDF-"):
        raise HTTPException(400, "The file is not a valid PDF.")

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    # The client's filename is never used in the path
    pdf_path = os.path.join(UPLOAD_FOLDER, f"{uuid4().hex}.pdf")

    with open(pdf_path, "wb") as buffer:
        buffer.write(data)

    return pdf_path


# ----------------------------
# Research API
# ----------------------------

# Plain "def": FastAPI runs it in a thread pool, so the long,
# blocking workflow no longer stalls the event loop.
@router.post("/research", response_model=ResearchResponse)
def research(
    topic: str = Form(...),
    file: UploadFile | None = File(None),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    # Lazy import (load only when needed)
    from workflows.graph import graph

    # Stays unique even if the database is reset and IDs are reused
    owner_id = f"{current_user.id}:{current_user.created_at.isoformat()}"

    if file is not None:

        from rag.upload_pdf import upload_pdf_to_qdrant

        pdf_path = save_pdf(file)

        try:
            upload_pdf_to_qdrant(pdf_path, owner_id, file.filename)

        finally:
            # The text now lives in Qdrant; do not keep the raw upload
            os.remove(pdf_path)

    initial_state = {
        "topic": topic,
        "owner_id": owner_id,
        "research_plan": [],
        "research_results": [],
        "reviewer_feedback": "",
        "approved": False,
        "retry_count": 0,
        "report": "",
        "summary": "",
        "references": "",
        "sections": [],
        "images": {},
        "hero": {},
        "report_path": "",
        "ppt_path": "",
    }

    result = graph.invoke(initial_state)

    history = Research(
        username=current_user.username,
        topic=topic,
        report_path=result["report_path"],
        ppt_path=result["ppt_path"],
    )

    db.add(history)
    db.commit()
    db.refresh(history)

    return ResearchResponse(
        research_id=history.id,
        report=result["report"],
        hero=result["images"]["hero"],
        sections=result["sections"],
        report_path=result["report_path"],
        ppt_path=result["ppt_path"],
    )
