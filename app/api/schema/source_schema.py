from pydantic import BaseModel, Field
from typing import List

class SourceCreateRequest(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    organization_id: str = Field(min_length=1)
    url: str = Field(min_length=3, max_length=1000)
    language_input: str = Field(default="ar", min_length=2, max_length=12)
    language_output: str = Field(default="ar", min_length=2, max_length=12)
    black_words: list[str] = Field(default_factory=list)
    topic_list: list[str] = Field(default_factory=list)
    is_default: bool = False


class SourceUpdateRequest(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    organization_id: str | None = Field(default=None, min_length=1)
    url: str | None = Field(default=None, min_length=3, max_length=1000)
    language_input: str | None = Field(default=None, min_length=2, max_length=12)
    language_output: str | None = Field(default=None, min_length=2, max_length=12)
    black_words: list[str] | None = None
    topic_list: list[str] | None = None
    is_default: bool | None = None


class SourceResponse(BaseModel):
    id: str
    name: str
    url: str
    status: str
    language_input: str
    language_output: str
    es_index: str
    organization_id: str


class SourcesListResponse(BaseModel):
    total_items: int
    total_pages: int
    page: int
    limit: int
    items: List[SourceResponse]


class workerResponse(BaseModel):
    status:str
    task_id:str |None=None

class SourceWithWorkerResponse(BaseModel):
    source:SourceResponse
    worker:workerResponse

class DeleteSourceResponse(BaseModel):
    deleted:bool
    worker:workerResponse
    source_id:str
