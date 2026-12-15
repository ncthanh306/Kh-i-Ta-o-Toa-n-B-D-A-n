import pandas as pd
import numpy as np

class AnalysisEngine:
    @classmethod
    def run_full_analysis(cls, candles: list[dict]) -> dict:
        if len(candles) < 50:
            return {"error": "Can toi thieu 50 nen lich su de phan tich."}
        df = pd.DataFrame(candles)
        close, high, low = df["close"], df["high"], df["low"]
        ema20 = close.ewm(span=20, adjust=False).mean()
        ema50 = close.ewm(span=50, adjust=False).mean()
        delta = close.diff()
        rs = delta.clip(lower=0).rolling(14).mean() / (-delta.clip(upper=0)).rolling(14).mean().replace(0, np.nan)
        rsi = 100 - (100 / (1 + rs))
        tr = pd.concat([high - low, (high - close.shift()).abs(), (low - close.shift()).abs()], axis=1).max(axis=1)
        atr = tr.rolling(14).mean()

        price = float(close.iloc[-1])
        if price > float(ema20.iloc[-1]) > float(ema50.iloc[-1]):
            trend = "UPTREND"
        elif price < float(ema20.iloc[-1]) < float(ema50.iloc[-1]):
            trend = "DOWNTREND"
        else:
            trend = "SIDEWAYS"

        res_lvl = float(high.iloc[-20:].max())
        sup_lvl = float(low.iloc[-20:].min())
        eq = (res_lvl + sup_lvl) / 2

        return {
            "current_price": price,
            "price_action": {
                "trend": trend,
                "nearest_resistance": round(res_lvl, 4),
                "nearest_support": round(sup_lvl, 4)
            },
            "smc_ict": {
                "zone": "PREMIUM" if price > eq else "DISCOUNT",
                "equilibrium": round(eq, 4)
            },
            "indicators": {
                "ema20": round(float(ema20.iloc[-1]), 4),
                "ema50": round(float(ema50.iloc[-1]), 4),
                "rsi14": round(float(rsi.iloc[-1]), 2) if not pd.isna(rsi.iloc[-1]) else 50.0,
                "atr14": round(float(atr.iloc[-1]), 4) if not pd.isna(atr.iloc[-1]) else 0.0
            }
        }
