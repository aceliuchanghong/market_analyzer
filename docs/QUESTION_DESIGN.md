# 12 道题设计

> `auto` = 程序可直接计算；`proxy` = 有公开数据，但规则是本项目近似；`manual` = 需要人工选择；`unknown` = 原公式未知。

| 题 | 核心字段 | V1计算/判断 | 分值 | 数据源 | 模式 |
|---|---|---|---|---|---|
| Q1 大级别 | close, MA60, MA360 | close>MA60>MA360 等四档 | +2/+1/-1/-3 | 指数日线 | auto |
| Q2 支撑破位 | low, close, support | 收盘破位优先；盘中破后收回单列 | +1/0/-2/-3 | 日线+支撑算法 | auto |
| Q3 支撑/压力位置 | close, support, resistance | 突破/临近/区间/破位 | +2/+1/0/-1/-2 | 日线+关键位 | auto |
| Q4 回撤 | swing_low/high, close | (high-close)/(high-low) | 0/+1/+2/0/-2 | 日线 | proxy |
| Q5 成交量 | volume/MA20(volume) | 放量突破、支撑缩量、放量破位 | +2/+1/0/-2 | 日线 | auto |
| Q6 底部确认 | RSI14, MACD hist, support | 自动代理或人工指定周期信号 | 0~+3 | 技术指标/人工 | proxy/manual |
| Q7 波浪位置 | wave_label | 人工选择六档 | +2~ -2 | 人工 | manual |
| Q8 机构持仓 | long_chg, short_chg | Σ(long_chg-short_chg) | +2~ -2 | CFFEX前20会员 | proxy |
| Q9 异常机构变化 | Q8 net_change | ±10000手为V1阈值 | +2/0/-2 | CFFEX前20会员 | proxy |
| Q10 宽基ETF | ETF shares_t-shares_t-1 | 监控ETF份额合计变化 | +2/+1/0/-1 | 上交所ETF份额 | proxy |
| Q11 情绪 | 原作者0~100指标 | 原公式未知，仅人工录入 | +2~ -2 | 暂无 | manual/unknown |
| Q12 外围 | 各指数日收益 | 3个以上同向则±1 | +1/0/-1 | 全球指数 | auto |

## 两条硬规则

| 规则 | 实现 |
|---|---|
| 关键支撑收盘确认破位 | Q2=D 时 `state=风险优先`，不允许总分把它覆盖成“看多” |
| 未知项不伪造 | 取不到或没有公式时记 0 分，并在 `data_quality.unknown_questions` 中列出 |
