from __future__ import annotations
from abc import ABC, abstractmethod
from datetime import date
import pandas as pd


class MarketDataProvider(ABC):
    @abstractmethod
    def index_daily(
        self, symbol: str, end_date: date, lookback_days: int = 700
    ) -> pd.DataFrame: ...

    def index_minute(
        self, symbol: str, end_date: date, period: str = "60"
    ) -> pd.DataFrame:
        return pd.DataFrame()

    def global_returns(self, symbols: list[str]) -> dict[str, float]:
        return {}

    def cffex_position_summary(self, target_date: date, varieties: list[str]) -> dict:
        return {}

    def etf_share_change(self, target_date: date, watchlist: dict[str, str]) -> dict:
        return {}
