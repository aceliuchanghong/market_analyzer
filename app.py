from pathlib import Path
import sys
import gradio as gr

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from stock_analyzer.ui.gradio_app import build_app

_CSS = """
:root {
    --rtk-accent: #2563eb;
}
.gradio-container {
    font-family: "PingFang SC", "Microsoft YaHei", -apple-system, sans-serif;
    max-width: 1280px !important;
    margin: 0 auto !important;
}
/* 区块标题的小徽标样式 */
.rtk-step {
    font-weight: 700;
    letter-spacing: .02em;
}
/* 输入面板卡片化 */
#panel-input {
    background: var(--body-background-fill);
    border: 1px solid var(--border-color-primary);
    border-radius: 12px;
    padding: 18px;
}
#btn-run { margin-top: 6px; }
footer {
    display: none !important;
}
"""


if __name__ == "__main__":
    build_app().launch(theme=gr.themes.Ocean(), css=_CSS)
