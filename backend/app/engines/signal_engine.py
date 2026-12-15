from datetime import datetime, timezone

class SignalEngine:
    @staticmethod
    def generate_signal(symbol: str, timeframe: str, source_id: str, analysis: dict, balance: float = 1000.0, risk_pct: float = 1.0, min_rr: float = 1.5) -> dict:
        if "error" in analysis:
            return {"symbol": symbol, "timeframe": timeframe, "action": "WAIT", "reasons": [analysis["error"]]}
        price = analysis["current_price"]
        pa = analysis["price_action"]
        smc = analysis["smc_ict"]
        ind = analysis["indicators"]
        atr = ind["atr14"]
        action, sl, tp1, tp2, reasons = "WAIT", None, None, None, []
        if pa["trend"] == "UPTREND" and smc["zone"] == "DISCOUNT" and ind["rsi14"] < 68:
            action = "BUY"
            sl = round(min(pa["nearest_support"], price - 1.5 * atr), 4)
            dist = abs(price - sl)
            tp1 = round(price + dist * min_rr, 4)
            tp2 = round(price + dist * (min_rr * 1.6), 4)
            reasons.append("Xu huong tang + Discount + RSI on dinh.")
        elif pa["trend"] == "DOWNTREND" and smc["zone"] == "PREMIUM" and ind["rsi14"] > 32:
            action = "SELL"
            sl = round(max(pa["nearest_resistance"], price + 1.5 * atr), 4)
            dist = abs(sl - price)
            tp1 = round(price - dist * min_rr, 4)
            tp2 = round(price - dist * (min_rr * 1.6), 4)
            reasons.append("Xu huong giam + Premium + RSI on dinh.")
        else:
            reasons.append("Chua dat dieu kien hop luu, uu tien WAIT.")
        return {"symbol": symbol, "timeframe": timeframe, "source_id": source_id, "analyzed_at": datetime.now(timezone.utc).isoformat(), "action": action, "entry": price if action != "WAIT" else None, "sl": sl, "tp1": tp1, "tp2": tp2, "reasons": reasons}
