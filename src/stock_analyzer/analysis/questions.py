from __future__ import annotations
from typing import Any
from stock_analyzer.schemas import QuestionResult

UNKNOWN = QuestionResult


def q1_regime(row) -> QuestionResult:
    close, ma60, ma360 = float(row["close"]), row.get("ma60"), row.get("ma360")
    if ma60 is not None and ma360 is not None and close > ma60 > ma360:
        ans = ("A", "收盘 > MA60 > MA360，明显偏强", 2)
    elif (
        ma360 is not None and close >= ma360 and (ma60 is None or close >= ma60 * 0.98)
    ):
        ans = ("B", "仍在MA360上方，处于中间/偏强状态", 1)
    elif ma360 is not None and close >= ma360:
        ans = ("C", "跌破MA60但仍在MA360上方", -1)
    else:
        ans = ("D", "有效跌破MA360", -3)
    return QuestionResult(
        "Q1", "大级别状态", *ans, "auto", {"close": close, "ma60": ma60, "ma360": ma360}
    )


def q2_support(row, support: float, confirm_pct: float) -> QuestionResult:
    close, low = float(row["close"]), float(row["low"])
    if close < support * (1 - confirm_pct):
        ans = ("D", "收盘明确跌破关键支撑", -3)
    elif low < support <= close:
        ans = ("B", "盘中跌破但收盘收回", 0)
    elif low >= support:
        ans = ("A", "没有跌破关键支撑", 1)
    else:
        ans = ("C", "跌破后尚未明确收回", -2)
    return QuestionResult(
        "Q2",
        "关键支撑是否失守",
        *ans,
        "auto",
        {"support": support, "low": low, "close": close},
    )


def q3_location(
    row, support: float, resistance: float, near_pct: float, confirm_pct: float
) -> QuestionResult:
    close = float(row["close"])
    if close < support * (1 - confirm_pct):
        ans = ("E", "有效跌破重要支撑", -2)
    elif close > resistance * (1 + confirm_pct):
        ans = ("A", "突破重要压力", 2)
    elif abs(close - support) / close <= near_pct:
        ans = ("B", "靠近支撑且暂时有效", 1)
    elif abs(resistance - close) / close <= near_pct:
        ans = ("D", "靠近压力但未突破", -1)
    else:
        ans = ("C", "位于支撑压力之间", 0)
    return QuestionResult(
        "Q3",
        "价格处于支撑/压力什么位置",
        *ans,
        "auto",
        {"close": close, "support": support, "resistance": resistance},
    )


def q4_retracement(ret: dict) -> QuestionResult:
    r = ret["ratio"]
    if r < 0.382:
        ans = ("A", "回撤不足38.2%", 0)
    elif r < 0.50:
        ans = ("B", "回撤38.2%~50%", 1)
    elif r <= 0.618:
        ans = ("C", "回撤50%~61.8%", 2)
    elif r <= 1.0:
        ans = ("D", "回撤超过61.8%但未破起点", 0)
    else:
        ans = ("E", "跌破上涨起点", -2)
    return QuestionResult(
        "Q4",
        "上一波上涨回撤比例",
        *ans,
        "auto",
        ret,
        "波段起止为程序代理识别",
    )


def q5_volume(row, support: float, resistance: float, cfg: dict) -> QuestionResult:
    vr = float(row.get("volume_ratio", 1.0))
    close = float(row["close"])
    if vr >= cfg["volume_high_ratio"] and close > resistance:
        ans = ("A", "突破压力并明显放量", 2)
    elif (
        vr <= cfg["volume_low_ratio"]
        and abs(close - support) / close <= cfg["near_level_pct"]
    ):
        ans = ("B", "支撑附近极度缩量", 1)
    elif vr >= cfg["volume_high_ratio"] and close < support:
        ans = ("D", "破位同时明显放量", -2)
    else:
        ans = ("C", "成交量普通/无明确共振", 0)
    return QuestionResult("Q5", "成交量状态", *ans, "auto", {"volume_ratio": vr})


def q6_bottom(proxy: dict, manual: str) -> QuestionResult:
    mapping = {
        "日线底部信号": ("A", "人工确认：日线底部信号", 3),
        "90/120分钟底部信号": ("B", "人工确认：90/120分钟底部信号", 2),
        "30/60分钟底部信号": ("C", "人工确认：30/60分钟底部信号", 1),
        "没有": ("D", "人工确认：没有底部信号", 0),
    }
    if manual in mapping:
        code, label, score = mapping[manual]
        return QuestionResult(
            "Q6",
            "多周期底部确认",
            code,
            label,
            score,
            "manual",
            proxy,
            "底部信号公式未知",
        )
    score = (
        2 if proxy.get("points", 0) == 3 else 1 if proxy.get("points", 0) == 2 else 0
    )
    label = (
        "自定义代理底部信号较强"
        if score == 2
        else "自定义代理底部信号偏弱" if score == 1 else "自定义代理未确认"
    )
    return QuestionResult(
        "Q6",
        "多周期底部确认",
        "P",
        label,
        score,
        "proxy",
        proxy,
        "代理=支撑附近+RSI<35+MACD柱改善",
    )


def q7_wave(manual: str) -> QuestionResult:
    mapping = {
        "下跌第五浪末端": ("A", 2),
        "A浪末端，等待B浪": ("B", 2),
        "B浪反弹中": ("C", 0),
        "C浪/主跌浪进行中": ("D", -2),
        "上升第五浪末端": ("E", -1),
        "看不出来": ("F", 0),
    }
    code, score = mapping.get(manual, ("F", 0))
    return QuestionResult(
        "Q7",
        "波浪/结构位置",
        code,
        manual,
        score,
        "manual",
        {},
        "第一版保留人工判断，避免伪自动数浪。",
    )


def q8_futures(data: dict) -> QuestionResult:
    if not data.get("available"):
        return QuestionResult(
            "Q8",
            "股指期货机构持仓变化",
            "U",
            "暂时无法获取",
            0,
            "unknown",
            {},
            data.get("reason", ""),
        )
    x = float(data.get("net_change", 0))
    if x >= 10000:
        ans = ("A", "明显偏多变化", 2)
    elif x >= 2000:
        ans = ("B", "略偏多", 1)
    elif x > -2000:
        ans = ("C", "变化不明显", 0)
    elif x > -10000:
        ans = ("D", "略偏空", -1)
    else:
        ans = ("E", "明显偏空变化", -2)
    return QuestionResult(
        "Q8",
        "股指期货机构持仓变化",
        *ans,
        "proxy",
        data,
        "前20会员跨合约聚合",
    )


def q9_abnormal(data: dict) -> QuestionResult:
    if not data.get("available"):
        return QuestionResult(
            "Q9",
            "机构是否出现异常大变化",
            "U",
            "暂时无法获取",
            0,
            "unknown",
            {},
            data.get("reason", ""),
        )
    x = float(data.get("net_change", 0))
    if x >= 10000:
        ans = ("A", "出现约1万手级偏多净变化", 2)
    elif x <= -10000:
        ans = ("C", "出现约1万手级偏空净变化", -2)
    else:
        ans = ("B", "未出现1万手级净变化", 0)
    return QuestionResult(
        "Q9",
        "机构是否出现异常大变化",
        *ans,
        "proxy",
        {"net_change": x},
        "V1沿用1万手阈值；后续可改为60日Z-score。",
    )


def q10_etf(data: dict) -> QuestionResult:
    if not data.get("available"):
        return QuestionResult(
            "Q10",
            "宽基ETF份额变化",
            "U",
            "暂时无法获取",
            0,
            "unknown",
            {},
            data.get("reason", ""),
        )
    x = float(data.get("total_share_change", 0))
    if x > 3e8:
        ans = ("A", "多只宽基ETF份额明显增加", 2)
    elif x > 0:
        ans = ("B", "宽基ETF份额小幅增加", 1)
    elif x > -3e8:
        ans = ("C", "变化不明显", 0)
    else:
        ans = ("D", "宽基ETF份额明显减少", -1)
    return QuestionResult(
        "Q10",
        "宽基ETF份额变化",
        *ans,
        "proxy",
        data,
        "只能确认份额变化，不能据此确认“国家队”身份。",
    )


def q11_sentiment(manual: str) -> QuestionResult:
    mapping = {
        "极端恐慌": ("A", 2),
        "接近极端恐慌": ("B", 1),
        "中间状态": ("C", 0),
        "接近极端亢奋": ("D", -1),
        "极端亢奋": ("E", -2),
        "未知": ("U", 0),
    }
    code, score = mapping.get(manual, ("U", 0))
    return QuestionResult(
        "Q11",
        "情绪指标状态",
        code,
        manual,
        score,
        "manual" if manual != "未知" else "unknown",
        {},
        "情绪指标公式暂无",
    )


def q12_global(returns: dict[str, float]) -> QuestionResult:
    if len(returns) < 2:
        return QuestionResult(
            "Q12", "外围市场环境", "U", "数据不足", 0, "unknown", returns
        )
    ups = sum(v > 0.5 for v in returns.values())
    downs = sum(v < -0.5 for v in returns.values())
    if ups >= 3:
        ans = ("A", "外围主要市场普遍偏强", 1)
    elif downs >= 3:
        ans = ("C", "多个主要市场同步偏弱", -1)
    else:
        ans = ("B", "外围涨跌不一", 0)
    return QuestionResult("Q12", "外围市场环境", *ans, "auto", returns)
