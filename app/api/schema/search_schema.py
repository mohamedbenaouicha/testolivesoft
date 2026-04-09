"""Search schemas."""
from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field, model_validator


class SearchRequest(BaseModel):
    """Search request payload."""
    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
    )
    source_id: Optional[str] = Field(default=None, max_length=100)
    category: Optional[str] = Field(
        default=None,
        max_length=100,
    )
    date_from: Optional[datetime] = Field(default=None)
    date_to: Optional[datetime] = Field(default=None)

    @model_validator(mode="after")
    def _validate_date_range(self):
        if self.date_from and self.date_to and self.date_from > self.date_to:
            raise ValueError("date_from must be earlier than or equal to date_to.")
        return self


class SearchHit(BaseModel):
    """Search hit aligned with streaming sessions."""
    session_id: Optional[str] = Field(default=None)
    texte_complet: Optional[str] = Field(default=None)
    score: Optional[float] = Field(default=None)
    matched_keywords: Optional[List[str]] = Field(default=None)
    timestamp: Optional[str] = Field(default=None)
    source: Optional[str] = Field(default=None)
    source_id: Optional[str] = Field(default=None)
    topic: Optional[str] = Field(default=None)
    language_input: Optional[str] = Field(default=None)


class SearchResponse(BaseModel):
    """Search response payload."""
    total: int = Field(...)
    took_ms: Optional[int] = Field(default=None)
    results: List[SearchHit] = Field(default_factory=list)


class SearchTopicsResponse(BaseModel):
    """Topic list response payload."""
    topics: List[str] = Field(default_factory=list)


class SearchHistoryDoc(BaseModel):
    """History document item."""
    session_id: Optional[str] = Field(default=None)
    texte_complet: Optional[str] = Field(default=None)
    timestamp: Optional[str] = Field(default=None)
    topic: Optional[str] = Field(default=None)


class SearchHistorySourceBucket(BaseModel):
    """Grouped history payload by source."""
    source_id: Optional[str] = Field(default=None)
    source_name: Optional[str] = Field(default=None)
    results: List[SearchHistoryDoc] = Field(default_factory=list)


class SearchHistoryResponse(BaseModel):
    """History response for a single source."""
    source_id: Optional[str] = Field(default=None)
    source_name: Optional[str] = Field(default=None)
    results: List[SearchHistoryDoc] = Field(default_factory=list)
