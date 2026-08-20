from __future__ import annotations
from stock_analyzer.schemas import QuestionResult


def classify(score: int, t: dict) -> str:
    if score >= t["strong_bullish"]:
        return "强偏多"
    if score >= t["bullish"]:
        return "偏多"
    if score >= t["weak_bullish"]:
        return "弱偏多"
    if score >= t["neutral_low"]:
        return "中性"
    if score >= t["bearish"]:
        return "偏空"
    return "强偏空"


def aggregate(
    questions: list[QuestionResult], thresholds: dict
) -> tuple[int, str, str | None]:
    score = sum(q.score for q in questions)
    q2 = next((q for q in questions if q.id == "Q2"), None)
    risk_override = (
        "核心支撑收盘确认破位：风险控制优先" if q2 and q2.answer_code == "D" else None
    )
    state = "风险优先" if risk_override else classify(score, thresholds)
    return score, state, risk_override
