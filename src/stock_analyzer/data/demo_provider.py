from __future__ import annotations
from datetime import date
import numpy as np
import pandas as pd
from .base import MarketDataProvider


class DemoProvider(MarketDataProvider):
    def index_daily(
        self, symbol: str, end_date: date, lookback_days: int = 700
    ) -> pd.DataFrame:
        rng = np.random.default_rng(abs(hash(symbol)) % (2**32))
        dates = pd.bdate_range(
            end=pd.Timestamp(end_date), periods=max(430, lookback_days // 2)
        )
        drift = 0.00035
        returns = rng.normal(drift, 0.011, len(dates))
        close = 3200 * np.exp(np.cumsum(returns))
        open_ = close * (1 + rng.normal(0, 0.003, len(dates)))
        high = np.maximum(open_, close) * (1 + rng.uniform(0.001, 0.012, len(dates)))
        low = np.minimum(open_, close) * (1 - rng.uniform(0.001, 0.012, len(dates)))
        volume = rng.lognormal(mean=18.0, sigma=0.28, size=len(dates))
        amount = volume * close
        return pd.DataFrame(
            {
                "date": dates,
                "open": open_,
                "high": high,
                "low": low,
                "close": close,
                "volume": volume,
                "amount": amount,
            }
        )

    def global_returns(self, symbols: list[str]) -> dict[str, float]:
        vals = [0.8, 0.3, -0.4, -0.7]
        return {s: vals[i % len(vals)] for i, s in enumerate(symbols)}

    def cffex_position_summary(self, target_date: date, varieties: list[str]) -> dict:
        by_variety = {
            v: {"long_chg": 1500 - i * 800, "short_chg": 600 + i * 500}
            for i, v in enumerate(varieties)
        }
        net = sum(x["long_chg"] - x["short_chg"] for x in by_variety.values())
        return {
            "available": True,
            "net_change": net,
            "citic_net_change": 1300,
            "by_variety": by_variety,
            "source": "demo",
        }

    def etf_share_change(self, target_date: date, watchlist: dict[str, str]) -> dict:
        changes = {
            code: {"name": name, "share_change": (i + 1) * 1.2e8}
            for i, (code, name) in enumerate(watchlist.items())
        }
        return {
            "available": True,
            "total_share_change": sum(x["share_change"] for x in changes.values()),
            "items": changes,
            "source": "demo",
        }
