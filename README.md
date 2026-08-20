# 大盘分析问卷 V1

把“结构 → 点位 → 资金 → 技术确认 → 情绪 → 情景树 → 执行”做成可运行的 12 道题系统。

## 1. 项目结构

| 路径 | 作用 |
|---|---|
| `app.py` | Gradio 启动入口 |
| `config/defaults.yaml` | 阈值、指数、ETF、期货品种配置 |
| `src/stock_analyzer/data/` | 数据源；AKShare 与离线 Demo 分开 |
| `src/stock_analyzer/indicators/` | MA、RSI、MACD、支撑压力、回撤 |
| `src/stock_analyzer/analysis/questions.py` | 12道题及评分 |
| `src/stock_analyzer/analysis/engine.py` | 总流程编排 |
| `src/stock_analyzer/analysis/scenarios.py` | A/B/C 情景树 |
| `src/stock_analyzer/ui/` | Gradio UI |
| `docs/QUESTION_DESIGN.md` | 每道题字段、公式、数据源、评分表 |
| `tests/` | 离线测试 |

## 2. 数据能力

| 数据 | 状态 | 当前实现 |
|---|---|---|
| 指数OHLCV/均线/成交量 | ✅ | AKShare `stock_zh_index_daily_em` |
| 全球指数 | ✅ | AKShare `index_global_hist_em` |
| CFFEX前20会员持仓 | 🟡 | `get_cffex_rank_table`，跨IF/IH/IC/IM聚合 |
| 中信持仓变化 | 🟡 | 按会员名包含“中信”聚合；不是原作者公式 |
| ETF份额变化 | ✅/🟡 | 上交所 `fund_etf_scale_sse`；只能识别份额变化 |
| “国家队买入”身份 | ❌ | 公开份额变化不能证明买方身份 |
| 原作者底部信号 | ❌ | 公式未知；提供明确标注的代理指标 |
| 原作者情绪0~100 | ❌ | 公式未知；UI人工录入/未知 |
| 自动波浪识别 | 暂不做 | V1人工选择，避免强行数浪 |

## 3. 安装与运行

推荐 `uv`：

```bash
uv venv
uv lock
uv sync

uv run app.py
```

## 4. 使用流程

1. 先用 **演示数据** 验证界面和逻辑。
2. 切换到 **AKShare实时/历史数据**。
3. 选择指数与日期。
4. Q6/Q7/Q11 按你的判断选择；不知道就保留“自动代理/看不出来/未知”。
5. 点击“运行分析”。
6. 查看：总分、风险覆盖、12题明细、A/B/C剧本、JSON。

## 5. JSON 核心结构

```json
{
  "metadata": {"index": "上证指数", "requested_date": "2026-08-20", "method": "questionnaire_v1"},
  "snapshot": {"close": 0, "support": 0, "resistance": 0, "strong_support": 0},
  "questions": [
    {"id": "Q1", "answer_code": "A", "score": 2, "mode": "auto", "metrics": {}}
  ],
  "score": 6,
  "state": "偏多",
  "risk_override": null,
  "scenarios": [
    {"name": "A 偏多剧本", "condition": "...", "action": "...", "target": "..."}
  ],
  "data_quality": {
    "unknown_questions": ["Q11"],
    "proxy_questions": ["Q6", "Q8", "Q9", "Q10"],
    "warning": "评分是本项目V1规则，不是原作者公开模型。"
  }
}
```

## 6. V1 设计原则

| 原则 | 说明 |
|---|---|
| 价格优先 | 关键支撑确认破位触发 `风险优先` |
| 数据和解释分离 | Provider 只取数据，Questions 才做判断 |
| 支持替换数据源 | 后续可加 Wind / 本地数据库 |
| 先规则化再回测 | 当前分数是工程初版，需历史回测后再调权重 |
