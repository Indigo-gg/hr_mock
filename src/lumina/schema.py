"""Shared data models for Lumina-Scholar."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import Any


class SourceType(str, Enum):
    """Source of knowledge fragment."""
    NEWS = "news"
    SOCRATES = "socrates"
    MANUAL = "manual"


class Severity(str, Enum):
    """Severity level for weaknesses."""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class RouteDecision(str, Enum):
    """Routing decisions for Cartographer."""
    DUPLICATE = "duplicate"      # Similarity >= 0.95
    EXTEND = "extend"            # 0.75 <= similarity < 0.95
    LINK = "link"                # 0.40 <= similarity < 0.75
    NEW = "new"                  # similarity < 0.40


@dataclass
class RawArticle:
    """Raw article from data sources."""
    title: str
    content: str
    url: str
    timestamp: datetime
    source_name: str
    authors: list[str] = field(default_factory=list)
    abstract: str = ""
    published_date: datetime | None = None
    tags: list[str] = field(default_factory=list)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class FilteredArticle:
    """Article after interest filtering."""
    article: RawArticle
    relevance_score: float  # 0-10
    match_reason: str
    tags: list[str] = field(default_factory=list)


@dataclass
class DebateResult:
    """Result of debate-style reading."""
    article_url: str
    advocate_argument: str
    critic_argument: str
    synthesis: str
    confidence_score: float  # 0-1
    key_claims: list[dict[str, Any]] = field(default_factory=list)
    rounds: int = 2


@dataclass
class DailyBrief:
    """Daily knowledge briefing."""
    date: str  # YYYY-MM-DD
    items: list[dict[str, Any]] = field(default_factory=list)
    total_items: int = 0
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class KnowledgeFragment:
    """Normalized knowledge fragment for Cartographer."""
    id: str
    content: str
    source: SourceType
    source_ref: str
    tags: list[str] = field(default_factory=list)
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass
class WeaknessEntry:
    """Single weakness record from Socrates."""
    topic_id: str
    topic_title: str
    gap: str
    layer: int  # Which layer exposed this weakness
    severity: Severity
    score: float  # Observer score (0-10)
    related_notes: list[str] = field(default_factory=list)
    session_id: str = ""
    hint_count: int = 0


@dataclass
class EvaluationResult:
    """Result of Socrates evaluation."""
    topic_id: str
    topic_title: str
    overall_score: float  # 1-5
    layer_scores: list[dict[str, Any]] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    weaknesses: list[str] = field(default_factory=list)
    confusions: list[str] = field(default_factory=list)
    insights: list[str] = field(default_factory=list)
    recommended_review_date: datetime | None = None
    weakness_entries: list[WeaknessEntry] = field(default_factory=list)


@dataclass
class TopicInfo:
    """Topic information for selection."""
    id: str
    title: str
    last_reviewed: datetime | None = None
    next_review: datetime | None = None
    review_count: int = 0
    easiness_factor: float = 2.5
    interval_days: int = 0
    mastery_score: float = 0.0
    severity: Severity = Severity.MEDIUM
    source: str = ""
