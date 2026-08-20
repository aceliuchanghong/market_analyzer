from __future__ import annotations
from dataclasses import dataclass, asdict, field
from typing import Any


@dataclass
class QuestionResult:
    id: str
    title: str
    answer_code: str
    answer_label: str
    score: int
    mode: str
    metrics: dict[str, Any] = field(default_factory=dict)
    note: str = ""


@dataclass
class Scenario:
    name: str
    condition: str
    action: str
    target: str


@dataclass
class AnalysisResult:
    metadata: dict[str, Any]
    snapshot: dict[str, Any]
    questions: list[QuestionResult]
    score: int
    state: str
    risk_override: str | None
    scenarios: list[Scenario]
    data_quality: dict[str, Any]

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)
