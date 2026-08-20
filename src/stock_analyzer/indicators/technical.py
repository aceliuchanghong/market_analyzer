from __future__ import annotations
import numpy as np
import pandas as pd


def add_indicators(
    df: pd.DataFrame, ma_periods: list[int], volume_ma: int
) -> pd.DataFrame:
    x = df.copy()
    for n in ma_periods:
        x[f"ma{n}"] = x["close"].rolling(n).mean()
    x[f"vol_ma{volume_ma}"] = x["volume"].rolling(volume_ma).mean()
    x["volume_ratio"] = x["volume"] / x[f"vol_ma{volume_ma}"]
    x["rsi14"] = rsi(x["close"], 14)
    ema12 = x["close"].ewm(span=12, adjust=False).mean()
    ema26 = x["close"].ewm(span=26, adjust=False).mean()
    x["macd"] = ema12 - ema26
    x["macd_signal"] = x["macd"].ewm(span=9, adjust=False).mean()
    x["macd_hist"] = x["macd"] - x["macd_signal"]
    return x


def rsi(close: pd.Series, n: int = 14) -> pd.Series:
    delta = close.diff()
    gain = delta.clip(lower=0).rolling(n).mean()
    loss = (-delta.clip(upper=0)).rolling(n).mean()
    rs = gain / loss.replace(0, np.nan)
    return 100 - 100 / (1 + rs)


def key_levels(df: pd.DataFrame, cfg: dict) -> dict:
    hist = df.iloc[:-1].copy()
    row = df.iloc[-1]
    candidates = {
        "prev_low": float(hist.iloc[-1]["low"]),
        "low20": float(hist["low"].tail(cfg["support_lookback"]).min()),
        "low60": float(hist["low"].tail(cfg["strong_support_lookback"]).min()),
        "high20": float(hist["high"].tail(cfg["support_lookback"]).max()),
        "high60": float(hist["high"].tail(cfg["strong_support_lookback"]).max()),
    }
    for n in [20, 60, 250, 360]:
        col = f"ma{n}"
        if col in row and pd.notna(row[col]):
            candidates[col] = float(row[col])
    close = float(row["close"])
    below = {k: v for k, v in candidates.items() if v <= close * 1.03}
    above = {k: v for k, v in candidates.items() if v >= close * 0.97}
    support_name, support = (
        min(below.items(), key=lambda kv: abs(close - kv[1]))
        if below
        else ("none", close)
    )
    resistance_name, resistance = (
        min(above.items(), key=lambda kv: abs(close - kv[1]))
        if above
        else ("none", close)
    )
    return {
        "support": support,
        "support_source": support_name,
        "resistance": resistance,
        "resistance_source": resistance_name,
        "candidates": candidates,
    }


def retracement(df: pd.DataFrame, lookback: int) -> dict:
    x = df.tail(lookback).copy()
    high_idx = x["high"].idxmax()
    high = float(x.loc[high_idx, "high"])
    before = x.loc[:high_idx]
    low = float(before["low"].min()) if not before.empty else float(x["low"].min())
    close = float(x.iloc[-1]["close"])
    denom = high - low
    ratio = (high - close) / denom if denom > 0 else 0.0
    return {"swing_low": low, "swing_high": high, "ratio": float(ratio)}


def bottom_proxy(df: pd.DataFrame, support: float) -> dict:
    row, prev = df.iloc[-1], df.iloc[-2]
    near_support = abs(float(row["close"]) - support) / float(row["close"]) <= 0.02
    rsi_low = pd.notna(row["rsi14"]) and float(row["rsi14"]) < 35
    hist_turn = (
        pd.notna(row["macd_hist"])
        and pd.notna(prev["macd_hist"])
        and float(row["macd_hist"]) > float(prev["macd_hist"])
    )
    points = int(near_support) + int(rsi_low) + int(hist_turn)
    return {
        "points": points,
        "near_support": near_support,
        "rsi_low": bool(rsi_low),
        "macd_hist_turn_up": bool(hist_turn),
        "rsi14": None if pd.isna(row["rsi14"]) else float(row["rsi14"]),
    }
