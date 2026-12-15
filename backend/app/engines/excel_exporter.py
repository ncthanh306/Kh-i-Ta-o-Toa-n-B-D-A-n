import pandas as pd
from datetime import datetime, timezone
from app.core.database import get_db_connection
from app.engines.analysis_engine import AnalysisEngine
from app.engines.signal_engine import SignalEngine

class ExcelReportExporter:
    @staticmethod
    def generate_workbook(symbol: str, timeframe: str, output_path: str = "PHAN_TICH_THI_TRUONG.xlsx") -> str:
        conn = get_db_connection()
        sources = [dict(r) for r in conn.execute("SELECT * FROM sources").fetchall()]
        candles = [dict(r) for r in conn.execute("SELECT * FROM candles WHERE symbol=? AND timeframe=? ORDER BY timestamp ASC", (symbol.upper(), timeframe.upper())).fetchall()]
        conn.close()
        analysis = AnalysisEngine.run_full_analysis(candles) if candles else {}
        signal = SignalEngine.generate_signal(symbol.upper(), timeframe.upper(), "SQLITE", analysis) if candles else {}
        sheets = ["Dashboard", "Market Data", "Price Action", "BUY_SELL Signals", "TP_SL", "Backtest", "AI Research", "Hidden Patterns", "Risk Management", "Strategy History", "Source Registry"]
        with pd.ExcelWriter(output_path, engine="openpyxl") as writer:
            for s in sheets:
                if s == "Market Data" and candles:
                    pd.DataFrame(candles).to_excel(writer, sheet_name=s, index=False)
                elif s == "Source Registry" and sources:
                    pd.DataFrame(sources).to_excel(writer, sheet_name=s, index=False)
                elif s == "BUY_SELL Signals" and signal:
                    pd.DataFrame([signal]).to_excel(writer, sheet_name=s, index=False)
                else:
                    pd.DataFrame([{"System": "PHAN TICH THI TRUONG AI", "Exported_UTC": datetime.now(timezone.utc).isoformat()}]).to_excel(writer, sheet_name=s, index=False)
        return output_path
