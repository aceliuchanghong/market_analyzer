from __future__ import annotations
from datetime import date
from stock_analyzer.schemas import AnalysisResult
from stock_analyzer.indicators.technical import (
    add_indicators,
    key_levels,
    retracement,
    bottom_proxy,
)
from stock_analyzer.analysis.questions import *
from stock_analyzer.analysis.scoring import aggregate
from stock_analyzer.analysis.scenarios import build_scenarios


class AnalysisEngine:
    def __init__(self, provider, config: dict):
        self.provider = provider
        self.config = config

    def run(
        self,
        index_name: str,
        target_date: date,
        bottom_signal: str = "自动代理",
        wave: str = "看不出来",
        sentiment: str = "未知",
        support_override: float | None = None,
        resistance_override: float | None = None,
    ) -> AnalysisResult:
        idx = self.config["indices"][index_name]
        acfg = self.config["analysis"]
        raw = self.provider.index_daily(idx["daily_symbol"], target_date)
        df = add_indicators(raw, acfg["ma_periods"], acfg["volume_ma"])
        if len(df) < 361:
            raise RuntimeError("至少需要361根日K才能计算MA360")
        row = df.iloc[-1]
        levels = key_levels(df, acfg)
        support = (
            float(support_override) if support_override else float(levels["support"])
        )
        resistance = (
            float(resistance_override)
            if resistance_override
            else float(levels["resistance"])
        )
        strong_support = min(
            float(levels["candidates"].get("low60", support)),
            float(levels["candidates"].get("ma360", support)),
        )
        ret = retracement(df, acfg["swing_lookback"])
        proxy = bottom_proxy(df, support)
        futures = self.provider.cffex_position_summary(
            target_date, self.config["cffex_varieties"]
        )
        etf = self.provider.etf_share_change(target_date, self.config["etf_watchlist"])
        global_ret = self.provider.global_returns(self.config["global_indices"])
        questions = [
            q1_regime(row),
            q2_support(row, support, acfg["breakout_confirm_pct"]),
            q3_location(
                row,
                support,
                resistance,
                acfg["near_level_pct"],
                acfg["breakout_confirm_pct"],
            ),
            q4_retracement(ret),
            q5_volume(row, support, resistance, acfg),
            q6_bottom(proxy, bottom_signal),
            q7_wave(wave),
            q8_futures(futures),
            q9_abnormal(futures),
            q10_etf(etf),
            q11_sentiment(sentiment),
            q12_global(global_ret),
        ]
        score, state, risk = aggregate(questions, self.config["score_thresholds"])
        snapshot = {
            "date": str(row["date"].date()),
            "close": round(float(row["close"]), 2),
            "support": round(support, 2),
            "support_source": levels["support_source"],
            "resistance": round(resistance, 2),
            "resistance_source": levels["resistance_source"],
            "strong_support": round(strong_support, 2),
            "volume_ratio": round(float(row["volume_ratio"]), 3),
            "rsi14": (
                None if row["rsi14"] != row["rsi14"] else round(float(row["rsi14"]), 2)
            ),
            "ma60": round(float(row["ma60"]), 2),
            "ma360": round(float(row["ma360"]), 2),
        }
        unknown = [q.id for q in questions if q.mode == "unknown"]
        proxy_ids = [q.id for q in questions if q.mode == "proxy"]
        return AnalysisResult(
            metadata={
                "index": index_name,
                "requested_date": str(target_date),
                "method": "questionnaire_v1",
            },
            snapshot=snapshot,
            questions=questions,
            score=score,
            state=state,
            risk_override=risk,
            scenarios=build_scenarios(
                support, resistance, strong_support, float(row["close"])
            ),
            data_quality={
                "unknown_questions": unknown,
                "proxy_questions": proxy_ids,
                "warning": "评分是本项目V1规则，不是公开模型。",
            },
        )
