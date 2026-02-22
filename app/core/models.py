"""Domain models for the AI Collab Server.

These models define the core business objects representing semantic
commits, their metadata, and storage topology.
"""

from typing import Dict, List, Optional
from datetime import datetime
import uuid

from pydantic import BaseModel, ConfigDict, Field


class CommitBase(BaseModel):
    """Base model representing the fundamental properties of a Commit."""

    message: str = Field(description="The natural language intent description.")
    snapshot: Dict[str, str] = Field(
        description="A dictionary mapping relative file paths to their SHA-256 hashes."
    )
    parent_ids: List[str] = Field(
        default_factory=list, description="IDs of preceding topological commits."
    )
    intent: Optional[str] = Field(
        default=None, description="Detailed user intent behind the semantic chunk."
    )
    prompt: Optional[str] = Field(
        default=None, description="The specific prompt used for generation."
    )
    model: str = Field(
        default="unknown", description="The underlying AI model invoked."
    )

    model_config = ConfigDict(extra="ignore")


class Commit(CommitBase):
    """A fully instantiated Commit with server-managed identifiers."""

    id: str = Field(
        default_factory=lambda: str(uuid.uuid4())[:8],
        description="Unique 8-character identifier."
    )
    timestamp: str = Field(
        default_factory=lambda: datetime.now().isoformat(),
        description="ISO-8601 timestamp of creation."
    )


class Repository(BaseModel):
    """A logical grouping of topological commits representing a single repository."""

    name: str = Field(description="Global identifier name for the repository.")
    description: Optional[str] = Field(
        default=None, description="Optional repository README string."
    )
    created_at: datetime = Field(
        default_factory=datetime.now, description="When the repository was initialized."
    )
