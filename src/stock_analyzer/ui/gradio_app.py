from __future__ import annotations
from datetime import date
import pandas as pd
import gradio as gr
from stock_analyzer.config import load_config
from stock_analyzer.data.demo_provider import DemoProvider
from stock_analyzer.data.akshare_provider import AkshareProvider
from stock_analyzer.analysis.engine import AnalysisEngine


def _provider(mode: str):
    return DemoProvider() if mode == "演示数据" else AkshareProvider()


def _summary(result) -> str:
    s = result.snapshot
    risk = f"\n\n**风险覆盖：{result.risk_override}**" if result.risk_override else ""
    scenarios = "\n".join(
        f"- **{x.name}**：{x.condition} → {x.action}；目标：{x.target}"
        for x in result.scenarios
    )
    return f"""## 结果：{result.state}（{result.score:+d}分）

| 项目 | 数值 |
|---|---:|
| 收盘 | {s['close']} |
| 支撑 | {s['support']} |
| 压力 | {s['resistance']} |
| 强支撑 | {s['strong_support']} |
| 量比(对20日均量) | {s['volume_ratio']} |
| RSI14 | {s['rsi14']} |
| MA60 | {s['ma60']} |
| MA360 | {s['ma360']} |
{risk}

### 情景树
{scenarios}
"""


def run_analysis(
    mode, index_name, date_text, bottom, wave, sentiment, support, resistance
):
    try:
        cfg = load_config()
        target = date.fromisoformat(date_text.strip())
        result = AnalysisEngine(_provider(mode), cfg).run(
            index_name, target, bottom, wave, sentiment, support, resistance
        )
        rows = [
            {
                "题号": q.id,
                "问题": q.title,
                "答案": q.answer_label,
                "分数": q.score,
                "模式": q.mode,
                "备注": q.note,
            }
            for q in result.questions
        ]
        return _summary(result), pd.DataFrame(rows), result.to_dict()
    except Exception as e:
        return (
            f"## 运行失败\n\n`{type(e).__name__}: {e}`",
            pd.DataFrame(),
            {"error": str(e)},
        )


# 每个「步骤段落」的可复用标题
def _step(num: str, text: str) -> gr.Markdown:
    return gr.Markdown(f"## <span class='rtk-step'>{num}</span> {text}", elem_id=None)


def build_app():
    cfg = load_config()
    with gr.Blocks(title="大盘分析问卷 V1") as app:
        gr.Markdown(
            "# 大盘分析问卷\n"
            "自动数据 + 少量人工选择 → **评分 → 情景树 → JSON**。"
            "<span style='color:var(--body-text-color-subdued)'>不是投资建议。</span>"
        )
        with gr.Row(equal_height=False):
            # ---------- 左侧：输入面板 ----------
            with gr.Column(scale=5, min_width=340, elem_id="panel-input"):
                _step("①", "数据设置")
                with gr.Row():
                    mode = gr.Dropdown(
                        ["演示数据", "AKShare实时/历史数据"],
                        value="演示数据",
                        label="数据模式",
                    )
                    index_name = gr.Dropdown(
                        list(cfg["indices"].keys()),
                        value="上证指数",
                        label="分析指数",
                    )
                date_text = gr.DateTime(
                    value=str(date.today()),
                    label="分析日期",
                    type="string",
                    include_time=False,
                )

                _step("②", "人工 / 半人工题目")
                with gr.Accordion("Q6 底部信号", open=False):
                    bottom = gr.Dropdown(
                        [
                            "自动代理",
                            "日线底部信号",
                            "90/120分钟底部信号",
                            "30/60分钟底部信号",
                            "没有",
                        ],
                        value="自动代理",
                        label="底部信号",
                    )
                with gr.Accordion("Q7 波浪 / 结构", open=False):
                    wave = gr.Dropdown(
                        [
                            "下跌第五浪末端",
                            "A浪末端，等待B浪",
                            "B浪反弹中",
                            "C浪/主跌浪进行中",
                            "上升第五浪末端",
                            "看不出来",
                        ],
                        value="看不出来",
                        label="波浪结构",
                    )
                with gr.Accordion("Q11 情绪指标", open=False):
                    sentiment = gr.Dropdown(
                        [
                            "极端恐慌",
                            "接近极端恐慌",
                            "中间状态",
                            "接近极端亢奋",
                            "极端亢奋",
                            "未知",
                        ],
                        value="未知",
                        label="市场情绪",
                    )

                _step("③", "覆盖关键点（可选）")
                with gr.Row():
                    support = gr.Number(label="关键支撑", info="留空=自动", value=None)
                    resistance = gr.Number(
                        label="关键压力", info="留空=自动", value=None
                    )

                btn = gr.Button("运行分析", variant="primary", elem_id="btn-run")

            # ---------- 右侧：结果面板 ----------
            with gr.Column(scale=7, min_width=420):
                summary = gr.Markdown("## 结果\n\n点击左侧 **运行分析** 开始。")
                table = gr.Dataframe(label="12 道题结果", interactive=False)
                json_out = gr.JSON(label="完整 JSON", visible=False)

        btn.click(
            run_analysis,
            [mode, index_name, date_text, bottom, wave, sentiment, support, resistance],
            [summary, table, json_out],
        )
    return app
