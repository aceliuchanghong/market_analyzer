from datetime import date
from stock_analyzer.config import load_config
from stock_analyzer.data.demo_provider import DemoProvider
from stock_analyzer.analysis.engine import AnalysisEngine

def test_demo_engine_runs():
    r=AnalysisEngine(DemoProvider(),load_config()).run("上证指数",date(2026,8,20),wave="看不出来",sentiment="未知")
    assert len(r.questions)==12
    assert isinstance(r.score,int)
    assert len(r.scenarios)==3
    assert "support" in r.snapshot

def test_q2_risk_override_possible():
    cfg=load_config(); engine=AnalysisEngine(DemoProvider(),cfg)
    r=engine.run("上证指数",date(2026,8,20),support_override=10_000_000)
    assert r.risk_override is not None
    assert r.state=="风险优先"
