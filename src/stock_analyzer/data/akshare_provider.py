from __future__ import annotations
from datetime import date, timedelta
import pandas as pd
from .base import MarketDataProvider


class AkshareProvider(MarketDataProvider):
    def __init__(self):
        try:
            import akshare as ak
        except ImportError as e:
            raise RuntimeError("未安装 akshare，请执行: pip install -e .") from e
        self.ak = ak

    @staticmethod
    def _num(series: pd.Series) -> pd.Series:
        return pd.to_numeric(
            series.astype(str).str.replace(",", "", regex=False), errors="coerce"
        ).fillna(0.0)

    def index_daily(
        self, symbol: str, end_date: date, lookback_days: int = 700
    ) -> pd.DataFrame:
        start = end_date - timedelta(days=lookback_days)
        df = self.ak.stock_zh_index_daily_em(
            symbol=symbol,
            start_date=start.strftime("%Y%m%d"),
            end_date=end_date.strftime("%Y%m%d"),
        )
        if df.empty:
            raise RuntimeError(f"指数日线为空: {symbol}")
        rename = {
            "日期": "date",
            "开盘": "open",
            "收盘": "close",
            "最高": "high",
            "最低": "low",
            "成交量": "volume",
            "成交额": "amount",
        }
        df = df.rename(columns=rename)
        needed = [
            c
            for c in ["date", "open", "high", "low", "close", "volume", "amount"]
            if c in df.columns
        ]
        df = df[needed].copy()
        df["date"] = pd.to_datetime(df["date"])
        for c in ["open", "high", "low", "close", "volume", "amount"]:
            if c in df:
                df[c] = pd.to_numeric(df[c], errors="coerce")
        return df.dropna(subset=["close"]).sort_values("date").reset_index(drop=True)

    def index_minute(
        self, symbol: str, end_date: date, period: str = "60"
    ) -> pd.DataFrame:
        try:
            start = end_date - timedelta(days=14)
            df = self.ak.index_zh_a_hist_min_em(
                symbol=symbol,
                period=period,
                start_date=f"{start} 09:30:00",
                end_date=f"{end_date} 15:01:00",
            )
            if df.empty:
                return df
            df = df.rename(
                columns={
                    "时间": "date",
                    "开盘": "open",
                    "收盘": "close",
                    "最高": "high",
                    "最低": "low",
                    "成交量": "volume",
                    "成交额": "amount",
                }
            )
            df["date"] = pd.to_datetime(df["date"])
            for c in ["open", "high", "low", "close", "volume", "amount"]:
                if c in df:
                    df[c] = pd.to_numeric(df[c], errors="coerce")
            return df.sort_values("date").reset_index(drop=True)
        except Exception:
            return pd.DataFrame()

    def global_returns(self, symbols: list[str]) -> dict[str, float]:
        out = {}
        for symbol in symbols:
            try:
                df = self.ak.index_global_hist_em(symbol=symbol)
                price_col = "最新价" if "最新价" in df.columns else "close"
                px = pd.to_numeric(df[price_col], errors="coerce").dropna().tail(2)
                if len(px) == 2:
                    out[symbol] = float((px.iloc[-1] / px.iloc[-2] - 1) * 100)
            except Exception:
                continue
        return out

    def _cffex_table(self, target_date: date):
        fn = self.ak.get_cffex_rank_table
        try:
            return fn(date=target_date.strftime("%Y%m%d"))
        except TypeError:
            return fn(target_date.strftime("%Y%m%d"))

    def cffex_position_summary(self, target_date: date, varieties: list[str]) -> dict:
        try:
            tables = self._cffex_table(target_date)
            if not isinstance(tables, dict) or not tables:
                return {"available": False, "reason": "CFFEX持仓数据为空"}
            total_long = total_short = citic_long = citic_short = 0.0
            by_variety = {v: {"long_chg": 0.0, "short_chg": 0.0} for v in varieties}
            for contract, df in tables.items():
                if not isinstance(df, pd.DataFrame) or df.empty:
                    continue
                variety = str(contract)[:2].upper()
                if variety not in varieties:
                    continue
                lchg = self._num(
                    df.get("long_open_interest_chg", pd.Series(dtype=float))
                )
                schg = self._num(
                    df.get("short_open_interest_chg", pd.Series(dtype=float))
                )
                total_long += float(lchg.sum())
                total_short += float(schg.sum())
                by_variety[variety]["long_chg"] += float(lchg.sum())
                by_variety[variety]["short_chg"] += float(schg.sum())
                if "long_party_name" in df:
                    citic_long += float(
                        lchg[
                            df["long_party_name"]
                            .astype(str)
                            .str.contains("中信", na=False)
                        ].sum()
                    )
                if "short_party_name" in df:
                    citic_short += float(
                        schg[
                            df["short_party_name"]
                            .astype(str)
                            .str.contains("中信", na=False)
                        ].sum()
                    )
            return {
                "available": True,
                "net_change": total_long - total_short,
                "citic_net_change": citic_long - citic_short,
                "long_change": total_long,
                "short_change": total_short,
                "by_variety": by_variety,
                "source": "AKShare/get_cffex_rank_table",
                "note": "前20会员、跨合约聚合",
            }
        except Exception as e:
            return {"available": False, "reason": str(e)}

    def _sse_scale_on_or_before(
        self, d: date
    ) -> tuple[date, pd.DataFrame] | tuple[None, pd.DataFrame]:
        for back in range(0, 10):
            x = d - timedelta(days=back)
            try:
                df = self.ak.fund_etf_scale_sse(date=x.strftime("%Y%m%d"))
                if isinstance(df, pd.DataFrame) and not df.empty:
                    return x, df
            except Exception:
                pass
        return None, pd.DataFrame()

    def etf_share_change(self, target_date: date, watchlist: dict[str, str]) -> dict:
        try:
            d1, now = self._sse_scale_on_or_before(target_date)
            if d1 is None:
                return {"available": False, "reason": "SSE ETF份额数据为空"}
            d0, prev = self._sse_scale_on_or_before(d1 - timedelta(days=1))
            if d0 is None:
                return {"available": False, "reason": "前一交易日ETF份额数据为空"}

            def map_df(df):
                return dict(
                    zip(
                        df["基金代码"].astype(str).str.zfill(6),
                        pd.to_numeric(df["基金份额"], errors="coerce"),
                    )
                )

            a, b = map_df(now), map_df(prev)
            items = {}
            for code, name in watchlist.items():
                if code in a and code in b:
                    items[code] = {
                        "name": name,
                        "share_change": float(a[code] - b[code]),
                        "shares": float(a[code]),
                    }
            return {
                "available": bool(items),
                "date": str(d1),
                "previous_date": str(d0),
                "total_share_change": sum(x["share_change"] for x in items.values()),
                "items": items,
                "source": "AKShare/fund_etf_scale_sse",
                "note": "仅代表份额变化，不能确认买方是否为国家队。",
            }
        except Exception as e:
            return {"available": False, "reason": str(e)}
