from __future__ import annotations
from stock_analyzer.schemas import Scenario


def build_scenarios(
    support: float, resistance: float, strong_support: float, close: float
) -> list[Scenario]:
    fmt = lambda x: f"{x:.2f}"
    return [
        Scenario(
            "A 偏多剧本",
            f"守住 {fmt(support)} 且有效突破 {fmt(resistance)}",
            "维持/逐步增加风险敞口，不追单根急涨",
            f"先看前高或压力上方约1%~2%；当前参考 {fmt(resistance*1.015)}",
        ),
        Scenario(
            "B 破位剧本",
            f"跌破 {fmt(support)} 且无法快速收回",
            "暂停做多或减仓，等待下一支撑重新评估",
            f"下一参考支撑 {fmt(strong_support)}",
        ),
        Scenario(
            "C 大级别失效",
            f"有效跌破强支撑 {fmt(strong_support)}",
            "将原偏多假设判定失效，重新识别市场状态",
            "不预设抄底点，等待新结构",
        ),
    ]
