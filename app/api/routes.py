"""API endpoints handling incoming logical requests to the AI Collab Server.

Defines HTTP handlers for managing commits, histories, and related artifacts
while managing their interaction lifecycle through core schemas.
"""

from typing import List, Dict, Any

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.core.models import Commit
from app.infrastructure.database import get_db, CommitRecord
from app.services.storage import StorageService

router = APIRouter()


@router.post("/v1/commits", response_model=Commit, status_code=status.HTTP_201_CREATED)
def push_commit(commit: Commit, db: Session = Depends(get_db)) -> Commit:
    """Ingests a semantic commit and inserts it into the persistent graph.

    Args:
        commit: The populated semantics payload representing an lgit change.
        db: Automatically resolved database Session instance dependency.

    Returns:
        The exact Commit schema confirming immutable node creation.

    Raises:
        HTTPException: Conflict if a commit with the identical hash ID exists.
    """
    existing_commit: CommitRecord | None = db.query(CommitRecord).filter(
        CommitRecord.id == commit.id
    ).first()

    if existing_commit:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Commit with this topological ID already exists within the system."
        )

    db_commit = CommitRecord(
        id=commit.id,
        message=commit.message,
        timestamp=commit.timestamp,
        intent=commit.intent,
        prompt=commit.prompt,
        model=commit.model,
        snapshot=commit.snapshot,
        parent_ids=commit.parent_ids
    )

    db.add(db_commit)
    db.commit()

    return commit


@router.get("/v1/commits", response_model=List[Commit])
def get_history(db: Session = Depends(get_db)) -> List[Commit]:
    """Retrieves all global semantic commits mapped in the server topology.

    Args:
        db: Automatically resolved database Session dependency.

    Returns:
        The list mapping historical nodes reconstructing the causal path.
    """
    records: List[CommitRecord] = db.query(CommitRecord).all()

    commits: List[Commit] = [
        Commit(
            id=record.id,
            message=record.message,
            timestamp=record.timestamp,
            intent=record.intent,
            prompt=record.prompt,
            model=record.model,
            snapshot=record.snapshot or {},
            parent_ids=record.parent_ids or []
        )
        for record in records
    ]
    return commits


@router.post("/v1/objects/upload", status_code=status.HTTP_201_CREATED)
async def upload_blob(file: UploadFile = File(...)) -> Dict[str, Any]:
    """Receives and stores raw, immutable files natively into the CAS module.

    Args:
        file: Multipart payload representing bytes bound to a specific node hash.

    Returns:
        Status summary identifying generated unique SHA-256 for later mapping.
    """
    content: bytes = await file.read()
    sha256_hash: str = StorageService.save_blob(content)

    return {
        "status": "success",
        "hash": sha256_hash,
        "size": len(content)
    }


@router.get("/v1/objects/{sha256_hash}")
def download_blob(sha256_hash: str) -> Response:
    """Provides public read access to a specific artifact if its hash is known.

    Args:
        sha256_hash: A valid 64-character byte index resolving a tree node.

    Returns:
        A generic octet-stream FastAPI Response containing raw blob data.

    Raises:
        HTTPException: 404 Exception mapping resolving failures if not mapped.
    """
    content: Optional[bytes] = StorageService.get_blob(sha256_hash)
    if content is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Blob corresponding to this cryptographic boundary is absent."
        )
    return Response(content=content, media_type="application/octet-stream")
