from datetime import datetime

from pydantic import BaseModel, Field, model_validator


class SummaryBaseRequest(BaseModel):
    start: datetime | None = Field(default=None)
    end: datetime | None = Field(default=None)
    source_id: str = Field(min_length=1, max_length=120)
    language: str | None = Field(default=None)

    @model_validator(mode="after")
    def validate_fields(self):
        if self.start and self.end and self.start > self.end:
            raise ValueError("Start date must be before or equal to end date")
        return self


class SummaryReportRequest(SummaryBaseRequest):
    pass
    
class SummaryTextResponse(BaseModel):
    source_name:str
    start:str
    end:str
    summary:str

class SummaryTopicRequest(SummaryBaseRequest):
    topic: str | None = Field(default=None, min_length=1, max_length=120)
    

class SummaryanalyticsRequest(SummaryBaseRequest):
    pass
    
