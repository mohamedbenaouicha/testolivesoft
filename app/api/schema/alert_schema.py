from enum import Enum

from pydantic import BaseModel, Field


class AlertType(str, Enum):
    APP = "APP"
    APP_EMAIL = "APP+EMAIL"
    EMAIL = "EMAIL"


class AlertCreateRequest(BaseModel):
    source_id: str = Field(min_length=1, max_length=120)
    keywords: list[str] = Field(min_length=1, max_length=120)
    enabled: bool = True
    cooldown_seconds: int = Field(default=0, ge=0)
    type: AlertType = AlertType.APP


class AlertUpdateRequest(BaseModel):
    keywords: list[str] | None = Field(default=None, min_length=1, max_length=100)
    enabled: bool | None = None
    cooldown_seconds: int | None = Field(default=None, ge=0)
    type: AlertType | None = None



class SourceSummary(BaseModel):
    id: str
    name: str
    language: str


class AlertResponse(BaseModel):
    id: str
    user_id: str
    source: SourceSummary
    keywords: list[str]
    enabled: bool
    cooldown_seconds: int
    type: AlertType
    last_triggered_at: str | None = None
    created_at: str
    updated_at: str



class AlertListItem(BaseModel):
    id: str
    source: SourceSummary
    keywords: list[str]
    enabled: bool
    cooldown_seconds: int
    type: AlertType
    last_triggered_at: str | None = None
    created_at: str
    updated_at: str


class AlertListResponse(BaseModel):
    total_items: int
    total_pages: int
    page: int
    limit: int
    items: list[AlertListItem]

class AlertHistoryResponse(BaseModel):
    event_id: str
    user_id: str | None = None
    source: SourceSummary
    alert_id: str
    keyword: str
    text_snippet: str | None = None
    detected_at: str
    alert_type: AlertType | None = None

    
class AlertHistoryListResponse(BaseModel):
    total_items: int
    total_pages: int
    page: int
    limit: int
    items: list[AlertHistoryResponse]


class AlertDeleteResponse(BaseModel):
    deleted: bool
    alert_id: str
