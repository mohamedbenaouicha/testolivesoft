from datetime import datetime
from typing import Any, Dict, List, Literal

from pydantic import AliasChoices, BaseModel, ConfigDict, Field

class TopicShare(BaseModel):
    topic: str
    count: int=Field(ge=0, description="Number of shares for the topic")
    percentage: float=Field(ge=0.0, le=100.0, description="Percentage of shares for the topic")
    sources_id: str | None =Field(default=None, description="Comma-separated list of source IDs that contributed to this topic")
    source_names: str | None=Field(default=None, description="Comma-separated list of source names that contributed to this topic")


class TopicDistribution(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    period: str
    start_date: str
    end_date: str
    total_documents: int=Field(ge=0, description="Total number of documents analyzed in this period")
    total_topic_mentions: int = Field(
        default=0,
        ge=0,
        validation_alias=AliasChoices("total_topic_mentions", "total_topics_mentions"),
        description="Total number of topic mentions across all documents in this period",
    )
    topics: List[TopicShare] = Field(description="List of topics and their share in this period")


class WeeklyTrendDay(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    date: str
    total_topic_mentions: int = Field(
        default=0,
        ge=0,
        validation_alias=AliasChoices("total_topic_mentions", "topic_mentions"),
        description="Number of topic mentions on this day",
    )
    total_documents: int=Field(ge=0, description="Total number of documents analyzed on this day")
    topics:List[TopicShare] = Field(default_factory=list,description="List of topics and their share on this day")
    sources_id: str | None =Field(default=None, description="Comma-separated list of source IDs that contributed to this day's data")
    source_names: str | None=Field(default=None, description="Comma-separated list of source names that contributed to this day's data")


class WeeklyTrend(BaseModel):
    period :str="week"
    start_date: str
    end_date: str
    days:list[WeeklyTrendDay] = Field(default_factory=list,description="List of daily trends within the week")

class DistributionBundle(BaseModel):
    day:TopicDistribution
    week:TopicDistribution


class TrendleBundle(BaseModel):
    weekly:WeeklyTrend

class AnalyticsResponse(BaseModel):
    model_config = ConfigDict(populate_by_name=True)
    generated_at: datetime
    distrubution:DistributionBundle = Field(validation_alias=AliasChoices("distrubution", "distribution"))
    trendle:TrendleBundle = Field(validation_alias=AliasChoices("trendle", "trend"))
    meta:Dict[str, Any] = Field(default_factory=dict, description="Additional metadata about the analytics response")


class DivergenceRow(BaseModel):
    topic: str
    first_pct: float = Field(ge=0.0, le=100.0)
    second_pct: float = Field(ge=0.0, le=100.0)
    gap: float
    edge: str = Field(description="Dominant source name, or 'even' when tied")


class DriftDayGap(BaseModel):
    date: str
    gap: float


class WeeklyDriftRow(BaseModel):
    topic: str
    gap_by_day: List[DriftDayGap]
    drift: float


class OverlapIndexDay(BaseModel):
    date: str
    score: float = Field(ge=0.0, le=1.0)


class ComparisonMeta(BaseModel):
    first_id: str
    second_id: str
    first_name: str | None = None
    second_name: str | None = None
    period: Literal["day", "week"]
    generated_at: datetime


class ComparisonResponse(BaseModel):
    divergence_score: List[DivergenceRow]
    weekly_drift: List[WeeklyDriftRow]
    overlap_index: List[OverlapIndexDay]
    meta: ComparisonMeta
