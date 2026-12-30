from pathlib import Path
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session

from auth.dependencies import get_current_user, get_db
from models.research import Research
from models.user import User


router = APIRouter(prefix="/download", tags=["Downloads"])


@router.get("/{research_id}/{kind}")
def download(
    research_id: int,
    kind: Literal["report", "ppt"],
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):

    item = (
        db.query(Research)
        .filter(
            Research.id == research_id,
            Research.username == current_user.username,
        )
        .first()
    )

    # Same 404 for "missing" and "not yours", so IDs cannot be probed
    if item is None:
        raise HTTPException(404, "File not found.")

    path = Path(item.report_path if kind == "report" else item.ppt_path)

    if not path.is_file():
        raise HTTPException(404, "File not found.")

    return FileResponse(path, filename=path.name)
