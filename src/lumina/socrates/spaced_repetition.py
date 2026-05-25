"""Spaced repetition calculator using SM-2 algorithm."""

from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any


@dataclass
class ReviewState:
    """State for spaced repetition review."""
    topic_id: str
    easiness_factor: float = 2.5  # EF factor (1.3 - 2.5)
    interval_days: int = 0  # Current interval in days
    repetitions: int = 0  # Number of successful reviews
    last_review: datetime | None = None
    next_review: datetime | None = None


class SpacedRepetitionCalculator:
    """Calculates review intervals using SM-2 algorithm.

    SM-2 Algorithm:
    - Quality: 0-5 (0=complete blackout, 5=perfect response)
    - If quality >= 3: success, increase interval
    - If quality < 3: failure, reset interval
    """

    def __init__(
        self,
        initial_interval: int = 1,
        easy_bonus: float = 1.3,
        min_easiness: float = 1.3,
        max_interval: int = 90,
    ) -> None:
        self._initial_interval = initial_interval
        self._easy_bonus = easy_bonus
        self._min_easiness = min_easiness
        self._max_interval = max_interval

    def calculate_next_review(
        self,
        state: ReviewState,
        quality: int,
    ) -> ReviewState:
        """Calculate next review date based on SM-2 algorithm.

        Args:
            state: Current review state
            quality: Quality of response (0-5)
                0 - Complete blackout
                1 - Incorrect; correct answer remembered when shown
                2 - Incorrect; correct answer seemed easy to recall
                3 - Correct; recalled with serious difficulty
                4 - Correct; recalled with some hesitation
                5 - Perfect response

        Returns:
            Updated ReviewState
        """
        now = datetime.now()

        # Ensure quality is in valid range
        quality = max(0, min(5, quality))

        # Calculate new easiness factor
        new_ef = self._calculate_easiness(state.easiness_factor, quality)

        # Calculate new interval
        if quality < 3:
            # Failed - reset
            new_interval = self._initial_interval
            new_repetitions = 0
        else:
            # Success - increase interval
            new_repetitions = state.repetitions + 1
            new_interval = self._calculate_interval(
                new_repetitions,
                new_interval=state.interval_days,
                easiness=new_ef,
            )

        # Cap interval
        new_interval = min(new_interval, self._max_interval)

        # Calculate next review date
        next_review = now + timedelta(days=new_interval)

        return ReviewState(
            topic_id=state.topic_id,
            easiness_factor=new_ef,
            interval_days=new_interval,
            repetitions=new_repetitions,
            last_review=now,
            next_review=next_review,
        )

    def _calculate_easiness(self, current_ef: float, quality: int) -> float:
        """Calculate new easiness factor.

        Formula: EF' = EF + (0.1 - (5-q) * (0.08 + (5-q) * 0.02))

        Args:
            current_ef: Current easiness factor
            quality: Quality of response (0-5)

        Returns:
            New easiness factor
        """
        new_ef = current_ef + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
        return max(self._min_easiness, new_ef)

    def _calculate_interval(
        self,
        repetition: int,
        new_interval: int,
        easiness: float,
    ) -> int:
        """Calculate new interval based on repetition number.

        Args:
            repetition: Current repetition number
            new_interval: Previous interval
            easiness: Easiness factor

        Returns:
            New interval in days
        """
        if repetition == 1:
            return self._initial_interval
        elif repetition == 2:
            return 6
        else:
            return int(new_interval * easiness)

    def get_priority_score(
        self,
        state: ReviewState,
        severity_weight: float = 1.0,
    ) -> float:
        """Calculate priority score for topic selection.

        Higher score = higher priority for review.

        Args:
            state: Review state
            severity_weight: Weight based on weakness severity

        Returns:
            Priority score (higher = more urgent)
        """
        if state.next_review is None:
            return 0.0

        now = datetime.now()

        # Calculate days until review (negative if overdue)
        days_until = (state.next_review - now).total_seconds() / 86400

        if days_until <= 0:
            # Overdue - high priority
            overdue_days = abs(days_until)
            base_score = 10.0 + overdue_days
        else:
            # Not yet due - lower priority
            base_score = 1.0 / (1.0 + days_until)

        # Apply severity weight
        return base_score * severity_weight

    def is_due_for_review(self, state: ReviewState) -> bool:
        """Check if a topic is due for review.

        Args:
            state: Review state

        Returns:
            True if due for review
        """
        if state.next_review is None:
            return True

        return datetime.now() >= state.next_review

    def create_initial_state(self, topic_id: str) -> ReviewState:
        """Create initial review state for a new topic.

        Args:
            topic_id: Topic identifier

        Returns:
            Initial ReviewState
        """
        return ReviewState(
            topic_id=topic_id,
            easiness_factor=2.5,
            interval_days=0,
            repetitions=0,
            last_review=None,
            next_review=datetime.now(),  # Due immediately
        )
