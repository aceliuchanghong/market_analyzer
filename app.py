from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))
from stock_analyzer.ui.gradio_app import build_app

if __name__ == "__main__":
    build_app().launch()
