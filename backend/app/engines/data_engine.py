import pandas as pd
from app.core.database import get_db_connection

class DataEngine:
    @staticmethod
    def normalize_and_save(raw_records: list[dict], source_id: str, symbol: str, timeframe: str, source_tz: str = "UTC"):
        if not raw_records:
            return [], ["Du lieu rong."]
        df = pd.DataFrame(raw_records)
        df["dt"] = pd.to_datetime(df["timestamp"], unit="s", errors="coerce")
        if df["dt"].isna().all():
            df["dt"] = pd.to_datetime(df["timestamp"], errors="coerce")
        df["dt"] = df["dt"].dt.tz_localize(source_tz).dt.tz_convert("UTC") if df["dt"].dt.tz is None else df["dt"].dt.tz_convert("UTC")
        df = df.dropna(subset=["dt"]).sort_values("dt").drop_duplicates(subset=["dt"], keep="last")
        df[["open", "high", "low", "close", "volume"]] = df[["open", "high", "low", "close", "volume"]].astype(float)
        df = df[(df["high"] >= df["low"]) & (df["close"] > 0)]

        conn = get_db_connection()
        cur = conn.cursor()
        for _, row in df.iterrows():
            cur.execute("INSERT OR REPLACE INTO candles VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (source_id, symbol.upper(), timeframe.upper(), int(row["dt"].timestamp()), row["dt"].isoformat(),
                 round(row["open"], 6), round(row["high"], 6), round(row["low"], 6), round(row["close"], 6), round(row["volume"], 4)))
        conn.commit()
        conn.close()
        return df.to_dict(orient="records"), []
