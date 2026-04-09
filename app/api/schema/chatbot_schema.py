from typing import List, Optional

from pydantic import BaseModel, Field


class ChatStreamRequest(BaseModel):
    message: str = Field(..., min_length=1, max_length=8000)
    conv_id: Optional[str] = Field(default=None, max_length=120)


class ConversationSummaryRequest(BaseModel):
    conv_id: str = Field(..., min_length=1, max_length=120)


class ConversationTitleUpdateRequest(BaseModel):
    conv_id: str = Field(..., min_length=1, max_length=120)
    title: str = Field(..., min_length=1, max_length=200)


class ConversationDeleteRequest(BaseModel):
    conv_id: str = Field(default=None, max_length=100)


class ConversationItem(BaseModel):
    conv_id: str
    user_id: str
    title: Optional[str] = None
    summary: Optional[str] = None
    created_at: str
    updated_at: str


class ConversationListResponse(BaseModel):
    total_items: int
    total_pages: int
    page: int
    limit: int
    items: List[ConversationItem] = Field(default_factory=list)


class ConversationCreateResponse(BaseModel):
    conv_id: str
    title: str
    status: str
    created_at: str

class MessageItem(BaseModel):
    message_id: str
    conv_id: str
    role: str
    content: str
    timestamp: str


class MessageListResponse(BaseModel):
    total_items: int
    total_pages: int
    page: int
    limit: int
    items: List[MessageItem] = Field(default_factory=list)
